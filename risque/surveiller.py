"""Surveillance mois par mois : ce que la banque aurait vu à l'époque, sans connaître la suite."""

import numpy as np
import pandas as pd
from scipy.stats import poisson

from risque.modele import CATEGORIES, HORIZON, NOMBRES, murs, nom, risque

FENETRE = 3  # mois regardés ensemble


def psi(avant, apres, categorie):
    """Écart entre deux répartitions. Usage courant : 0,1 à surveiller, 0,25 fort."""
    if categorie:
        cles = sorted(set(avant) | set(apres))
        a = avant.value_counts(normalize=True).reindex(cles, fill_value=0).to_numpy()
        b = apres.value_counts(normalize=True).reindex(cles, fill_value=0).to_numpy()
    else:
        bornes = np.unique(np.nanquantile(avant, np.linspace(0.1, 0.9, 9)))
        a = np.bincount(np.digitize(avant, bornes), minlength=len(bornes) + 1) / len(avant)
        b = np.bincount(np.digitize(apres, bornes), minlength=len(bornes) + 1) / len(apres)
    a, b = np.clip(a, 1e-3, None), np.clip(b, 1e-3, None)
    return float(((b - a) * np.log(b / a)).sum())


def suivre(prets, modele, g, depart, debut, fin):
    """Une ligne par mois. `depart` est le mois où le modèle a été mis en service.

    Écart des prêts : prêts versés pendant les 3 derniers mois contre ceux de l'apprentissage.
    Pertes : pertes des 3 derniers mois contre celles que le modèle attendait pour les prêts
    qu'il n'a jamais vus, selon leur âge.
    """
    appris = murs(prets, depart)
    appris = appris[appris.versement_m >= depart - HORIZON - 36]
    jamais_vus = prets[(prets.versement_m >= depart - HORIZON) & (prets.versement_m <= fin)]
    jamais_vus = jamais_vus.assign(p=risque(modele, jamais_vus))
    score_avant = pd.Series(risque(modele, appris))
    somme_p = jamais_vus.groupby("versement_m").p.sum()
    pertes = jamais_vus[jamais_vus.mois_avant_perte <= HORIZON].groupby("perte_m").size()
    par_age = np.diff(g, prepend=0)

    def attendues(m):
        ages = m - somme_p.index.to_numpy()
        ok = (ages >= 0) & (ages <= HORIZON)
        return float((somme_p.to_numpy()[ok] * par_age[ages[ok]]).sum())

    # Portefeuille entier, sans modèle : prêts de 36 mois ou moins et pertes du mois.
    verses = prets.groupby("versement_m").size()
    toutes = prets[prets.mois_avant_perte <= HORIZON].groupby("perte_m").size()

    lignes = []
    for m in range(debut, fin + 1):
        r = jamais_vus[(jamais_vus.versement_m > m - FENETRE) & (jamais_vus.versement_m <= m)]
        ecarts = {c: psi(appris[c], r[c], c in CATEGORIES) for c in NOMBRES + CATEGORIES}
        obs = int(sum(pertes.get(k, 0) for k in range(m - FENETRE + 1, m + 1)))
        att = sum(attendues(k) for k in range(m - FENETRE + 1, m + 1))
        en_cours = int(sum(verses.get(k, 0) for k in range(m - HORIZON, m + 1)))
        totales = int(sum(toutes.get(k, 0) for k in range(m - FENETRE + 1, m + 1)))
        lignes.append(
            {
                "mois": nom(m),
                "prets": len(r),
                "ecart_score": psi(score_avant, r.p, False),
                "ecart_max": max(ecarts.values()),
                "colonne": max(ecarts, key=ecarts.get),
                "pertes": obs,
                "attendues": att,
                "rapport": obs / att if att > 0 else float("nan"),
                "portefeuille": en_cours,
                "pertes_totales": totales,
                "taux": totales / en_cours,
                "hasard": float(poisson.sf(obs - 1, att)),
            }
        )
    return pd.DataFrame(lignes)


def deux_de_suite(haut, mois):
    suite = haut & haut.shift(fill_value=False)
    return mois[suite].iloc[0] if suite.any() else None


def habitude(serie):
    """Niveau habituel : la médiane des 12 mois d'avant, sans les 3 derniers."""
    return serie.shift(FENETRE).rolling(12).median()


def alerte_niveau(suivi, seuil=1.25):
    """Les pertes dépassent ce que le modèle attend, et le hasard ne l'explique pas."""
    return deux_de_suite((suivi.rapport >= seuil) & (suivi.hasard < 0.001), suivi.mois)


def monte(suivi, seuil):
    """Mois où le rapport pertes / attendues dépasse nettement son niveau habituel."""
    h = habitude(suivi.rapport)
    sur = poisson.sf(suivi.pertes - 1, suivi.attendues * h) < 0.001
    return (suivi.rapport >= seuil * h) & sur


def alerte_hausse(suivi, seuil):
    """Le rapport pertes / attendues monte vite par rapport à son niveau habituel."""
    return deux_de_suite(monte(suivi, seuil), suivi.mois)


def alerte_simple(suivi, seuil):
    """À battre, sans modèle : le taux de perte du portefeuille monte de la même façon."""
    h = habitude(suivi.taux)
    sur = poisson.sf(suivi.pertes_totales - 1, suivi.portefeuille * h) < 0.001
    return deux_de_suite((suivi.taux >= seuil * h) & sur, suivi.mois)


def alerte_ecart(suivi, seuil=0.25):
    """Les nouveaux prêts ne ressemblent plus à ceux que le modèle connaît."""
    return deux_de_suite(suivi.ecart_score >= seuil, suivi.mois)


def vague(suivi, niveau_normal):
    """Mois où les pertes sont là : taux de perte au moins deux fois plus haut que d'habitude."""
    return deux_de_suite(suivi.taux >= 2 * niveau_normal, suivi.mois)

"""Modèle de risque : probabilité de perte dans les 36 mois après le premier versement."""

import os

import duckdb
import lightgbm as lgb
import numpy as np
import pandas as pd

BASE = "donnees/prets.duckdb"
HORIZON = 36
NOMBRES = ["montant", "part_garantie", "emplois", "renouvelable", "franchise"]
CATEGORIES = ["secteur", "programme", "forme"]
COLONNES = NOMBRES + CATEGORIES
REGLAGES = {
    "learning_rate": 0.05,
    "num_leaves": 31,
    "min_data_in_leaf": 500,
    "feature_fraction": 0.8,
    "cat_smooth": 50,
    "seed": 7,
    "deterministic": True,
    "force_row_wise": True,
    "num_threads": 4,
    "verbose": -1,
}
TOURS = 150


def charger(base=None):
    with duckdb.connect(base or os.environ.get("RISQUE_BASE", BASE), read_only=True) as c:
        p = c.execute("select * from prets order by id").df()
    p["versement_m"] = numero(p.mois_versement)
    p["mois_avant_perte"] = p.mois_avant_perte.astype("float64")
    p["perte_m"] = p.versement_m + p.mois_avant_perte  # vide si aucune perte
    for c in CATEGORIES:
        p[c] = p[c].astype("category")
    p[["renouvelable", "franchise"]] = p[["renouvelable", "franchise"]].astype(int)
    return p


def numero(dates):
    """Mois en nombre entier : janvier 2005 devient 24060."""
    d = pd.DatetimeIndex(dates)
    return (d.year * 12 + d.month - 1).to_numpy()


def mois(texte):
    a, m = texte.split("-")
    return int(a) * 12 + int(m) - 1


def nom(m):
    return f"{m // 12}-{m % 12 + 1:02d}"


def murs(prets, t):
    """Prêts dont le résultat à 36 mois est connu au début du mois t."""
    return prets[prets.versement_m < t - HORIZON]


def resultat(prets, horizon=HORIZON):
    return (prets.mois_avant_perte <= horizon).astype(int)


def courbe(prets):
    """Part des pertes déjà visibles selon l'âge du prêt, de 0 à 36 mois."""
    ages = prets.mois_avant_perte[prets.mois_avant_perte <= HORIZON].astype(int)
    parts = np.bincount(ages, minlength=HORIZON + 1).cumsum()
    return parts / parts[-1]


def entrainer(prets, t):
    """Modèle en service au mois t : il apprend seulement sur des résultats déjà connus."""
    connus = murs(prets, t)
    donnees = lgb.Dataset(connus[COLONNES], resultat(connus))
    return lgb.train({**REGLAGES, "objective": "binary"}, donnees, TOURS), courbe(connus)


def entrainer_remplacant(prets, t):
    """Remplaçant : il apprend aussi des prêts récents, pondérés par le temps où on les a vus.

    Un prêt versé il y a 6 mois sans perte compte peu : la plupart des pertes viennent plus tard.
    Seuls les 60 derniers mois sont gardés, et seules les pertes datées d'avant t sont vues.
    """
    g = courbe(murs(prets, t))
    recents = prets[(prets.versement_m < t) & (prets.versement_m >= t - 60)]
    vus = np.minimum(t - 1 - recents.versement_m.to_numpy(), HORIZON)
    y = ((recents.perte_m < t) & (recents.mois_avant_perte <= HORIZON)).astype(int)
    garder = g[vus] > 0
    donnees = lgb.Dataset(recents[COLONNES][garder], y[garder], init_score=np.log(g[vus][garder]))
    # Poisson : risque prévu = part des pertes déjà visibles x risque à 36 mois.
    return lgb.train(
        {**REGLAGES, "objective": "poisson", "boost_from_average": False},
        donnees,
        TOURS * 2,
    ), g


def regle_simple(prets, t):
    """À battre : le taux de perte passé, par secteur et par taille de prêt."""
    connus = murs(prets, t)
    y, global_ = resultat(connus), resultat(connus).mean()
    bornes = np.quantile(connus.montant, [0.2, 0.4, 0.6, 0.8])
    table = {}
    cles = list(zip(connus.secteur, np.digitize(connus.montant, bornes), strict=True))
    for cle, g in pd.DataFrame({"y": y.to_numpy(), "cle": cles}).groupby("cle").y:
        table[cle] = (g.sum() + 50 * global_) / (len(g) + 50)
    return lambda p: np.array(
        [table.get(c, global_) for c in zip(p.secteur, np.digitize(p.montant, bornes), strict=True)]
    )


def risque(modele, prets):
    return np.clip(modele.predict(prets[COLONNES]), 1e-6, 0.999)

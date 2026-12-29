"""Le test. Les règles sont dans docs/protocole.md, enregistré avant le premier lancement."""

import json
from pathlib import Path

import numpy as np
from sklearn.metrics import log_loss, roc_auc_score

from risque.modele import (
    charger,
    entrainer,
    entrainer_remplacant,
    mois,
    murs,
    nom,
    regle_simple,
    resultat,
    risque,
)
from risque.surveiller import (
    alerte_ecart,
    alerte_hausse,
    alerte_niveau,
    alerte_simple,
    suivre,
    vague,
)

HAUSSE, SIMPLE = 1.4, 1.6
PERIODES = {"2008": ("2005-01", "2009-12"), "2020": ("2015-01", "2023-09")}
SORTIE = Path("resultats")


def comparer(prets, ancien, t):
    """Ancien, remplaçant et règle simple sur les prêts des 12 mois suivants."""
    v = prets[(prets.versement_m >= t) & (prets.versement_m < t + 12)]
    y = resultat(v)
    nouveau, _ = entrainer_remplacant(prets, t)
    sorties = {
        "ancien": risque(ancien, v),
        "remplacant": risque(nouveau, v),
        "regle": regle_simple(prets, t)(v),
    }
    mesures = {
        n: {
            "prevu": float(q.mean()),
            "ecart": float(abs(q.mean() - y.mean())),
            "erreur": float(log_loss(y, q)),
            "tri": float(roc_auc_score(y, q)),
        }
        for n, q in sorties.items()
    }
    a, r = mesures["ancien"], mesures["remplacant"]
    return {
        "prets": len(v),
        "reel": float(y.mean()),
        "mesures": mesures,
        "conseille": r["erreur"] < a["erreur"] and r["ecart"] < a["ecart"],
    }, nouveau


def cohortes(prets, modele, debut, fin):
    """Par année de versement : ce que le modèle prévoyait et ce qui est arrivé, à 36 et 60 mois."""
    lignes, dernier = [], prets.arrete_au.max()
    limite = dernier.year * 12 + dernier.month - 1
    for a in range(int(debut[:4]), int(fin[:4]) + 1):
        v = prets[(prets.versement_m >= a * 12) & (prets.versement_m < a * 12 + 12) & (prets.versement_m <= mois(fin))]
        lignes.append(
            {
                "annee": a,
                "prets": len(v),
                "prevu": float(risque(modele, v).mean()),
                "reel_36": float(resultat(v).mean()),
                "reel_60": float(resultat(v, 60).mean()) if v.versement_m.max() + 60 <= limite else None,
            }
        )
    return lignes


def main():
    prets = charger()
    SORTIE.mkdir(exist_ok=True)
    for cle, (debut, fin) in PERIODES.items():
        t = mois(debut)
        modele, g = entrainer(prets, t)
        # Le suivi commence 48 mois plus tôt pour connaître le niveau normal et le niveau habituel.
        s = suivre(prets, modele, g, t, t - 48, mois(fin))
        normal = float(s.taux[s.mois < debut].mean())
        test = s[s.mois >= debut]
        alertes = {
            "niveau": alerte_niveau(test),
            "hausse": apres(alerte_hausse, s, debut, HAUSSE),
            "simple": apres(alerte_simple, s, debut, SIMPLE),
            "ecart": alerte_ecart(test),
        }
        principale = min([x for x in (alertes["niveau"], alertes["hausse"]) if x], default=None)
        pertes = vague(test, normal)
        rapport = {
            "debut": debut,
            "fin": fin,
            "appris_sur": len(murs(prets, t)),
            "normal": normal,
            "alertes": alertes,
            "principale": principale,
            "pertes_la": pertes,
            "avance": mois(pertes) - mois(principale) if principale and pertes else None,
            "avance_simple": mois(pertes) - mois(alertes["simple"]) if alertes["simple"] and pertes else None,
            "cohortes": cohortes(prets, modele, debut, fin),
        }
        if principale:
            # L'alerte est connue à la fin du mois : le remplaçant apprend au début du suivant.
            rapport["remplacant"], _ = comparer(prets, modele, mois(principale) + 1)
            rapport["remplacant"]["depuis"] = nom(mois(principale) + 1)
        rapport["suivi"] = json.loads(test.to_json(orient="records", double_precision=6))
        (SORTIE / f"{cle}.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
        print(
            json.dumps(
                {k: v for k, v in rapport.items() if k != "suivi"},
                ensure_ascii=False,
                indent=1,
            )
        )


def apres(regle, suivi, debut, seuil):
    """Applique une règle qui a besoin des mois d'avant, mais ne garde que les alertes du test."""
    visible = suivi.copy()
    for fin in range(1, len(visible) + 1):
        if visible.mois.iloc[fin - 1] < debut:
            continue
        trouve = regle(visible.iloc[:fin].tail(17), seuil)
        if trouve and trouve >= debut:
            return trouve
    return None


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()

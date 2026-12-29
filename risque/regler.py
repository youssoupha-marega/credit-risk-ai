"""Réglage : seulement des mois de 1996 à 2004. Aucune année de test n'est lue."""

import numpy as np
from sklearn.metrics import roc_auc_score

from risque.modele import (
    charger,
    entrainer,
    entrainer_remplacant,
    mois,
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
)

LIMITE = mois("2005-01")


def masquer(prets, limite=LIMITE):
    """Efface tout ce qui arrive après la limite : prêts et pertes."""
    p = prets[prets.versement_m < limite].copy()
    futur = p.perte_m >= limite
    p.loc[futur, ["perte_m", "mois_avant_perte"]] = np.nan
    return p


def main():
    p = masquer(charger())
    t = mois("2001-01")
    m, g = entrainer(p, t)
    s = suivre(p, m, g, t, t, LIMITE - 1)
    # De 1996 à 2000 : un second modèle, pour régler sur plus de mois.
    t0 = mois("1996-01")
    m0, g0 = entrainer(masquer(p, t), t0)
    s0 = suivre(masquer(p, t), m0, g0, t0, t0, t - 1)
    for nom_, x in (("1996-2000", s0), ("2001-2004", s)):
        print(
            nom_,
            "| écart",
            alerte_ecart(x),
            "| niveau",
            alerte_niveau(x),
            "| taux moyen",
            round(x.taux.mean(), 5),
        )
        for seuil in (1.2, 1.25, 1.3, 1.4, 1.5, 1.6, 1.75, 2):
            print(
                "   hausse",
                seuil,
                "avec modèle",
                alerte_hausse(x, seuil),
                "| sans modèle",
                alerte_simple(x, seuil),
            )
        print(x[["mois", "rapport", "taux", "ecart_score"]].iloc[::3].round(4).to_string())
    v = p[(p.versement_m >= t) & (p.versement_m < t + 12)]
    y = resultat(v)
    r, _ = entrainer_remplacant(p, t)
    for n, q in (
        ("modèle", risque(m, v)),
        ("remplaçant", risque(r, v)),
        ("règle", regle_simple(p, t)(v)),
    ):
        print(
            n,
            "AUC",
            round(roc_auc_score(y, q), 3),
            "prévu",
            round(q.mean(), 4),
            "réel",
            round(y.mean(), 4),
        )
    print("courbe", g.round(2))


if __name__ == "__main__":
    main()

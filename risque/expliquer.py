"""Pourquoi le modèle voit un risque : effet moyen de chaque colonne (SHAP), avant et après remplacement."""

import json
from pathlib import Path

import numpy as np
import shap

from risque.modele import COLONNES, charger, entrainer, entrainer_remplacant, mois

NOMS = {
    "montant": "Montant du prêt",
    "part_garantie": "Part garantie par l'État",
    "emplois": "Nombre d'emplois",
    "renouvelable": "Crédit renouvelable",
    "franchise": "Franchise",
    "secteur": "Secteur",
    "programme": "Programme de prêt",
    "forme": "Forme de l'entreprise",
}


def poids(modele, prets):
    v = shap.TreeExplainer(modele).shap_values(prets[COLONNES])
    v = np.abs(v[-1] if isinstance(v, list) else v).mean(0)
    return {NOMS[c]: round(float(x / v.sum()), 4) for c, x in zip(COLONNES, v, strict=True)}


def main():
    prets, sortie = charger(), {}
    for cle in ("2008", "2020"):
        r = json.loads(Path(f"resultats/{cle}.json").read_text(encoding="utf-8"))
        t = mois(r["remplacant"]["depuis"])
        v = prets[(prets.versement_m >= t) & (prets.versement_m < t + 12)].sample(5000, random_state=7)
        ancien, nouveau = entrainer(prets, mois(r["debut"]))[0], entrainer_remplacant(prets, t)[0]
        sortie[cle] = {"ancien": poids(ancien, v), "remplacant": poids(nouveau, v)}
    Path("resultats/explications.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(sortie, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

"""Télécharge les prêts publiés par la SBA (domaine public aux États-Unis)."""

import urllib.request
from pathlib import Path

BASE = "https://data.sba.gov/sites/default/files/uploaded_resources/"
FICHIERS = [
    "FOIA_7a_FY1991_FY1999_asof_260930.csv",
    "FOIA_7a_FY2000_FY2009_asof_260930.csv",
    "FOIA_7a_FY2010_FY2019_asof_260930.csv",
    "FOIA_7a_FY2020_Present_asof_260930.csv",
]
DOSSIER = Path("donnees/brut")


def main():
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for nom in FICHIERS:
        cible = DOSSIER / nom
        if cible.exists():
            continue
        print("Téléchargement :", nom)
        provisoire = cible.with_suffix(".part")
        urllib.request.urlretrieve(BASE + nom, provisoire)
        # Quelques caractères ne sont pas en UTF-8 : on les remplace pour que DuckDB lise tout.
        with (
            provisoire.open(encoding="utf-8", errors="replace") as e,
            cible.open("w", encoding="utf-8", newline="") as s,
        ):
            for ligne in e:
                s.write(ligne)
        provisoire.unlink()


if __name__ == "__main__":
    main()

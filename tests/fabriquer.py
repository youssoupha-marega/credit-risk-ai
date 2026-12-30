"""Faux prêts pour les tests : aucun vrai nom, et une hausse des pertes à une date connue."""

import csv
import datetime as d
import random
import sys
from pathlib import Path

COLONNES = [
    "AsOfDate", "BorrName", "BorrStreet", "BankName", "GrossApproval", "SBAGuaranteedApproval", "ApprovalDate",
    "FirstDisbursementDate", "ProcessingMethod", "TermInMonths", "NaicsCode", "FranchiseCode", "BusinessType",
    "LoanStatus", "ChargeOffDate", "RevolverStatus", "JobsSupported",
]  # fmt: skip
CRISE = d.date(2005, 6, 1)
FIN = d.date(2009, 12, 31)


def main(dossier, par_mois=350):
    h = random.Random(7)
    Path(dossier).mkdir(parents=True, exist_ok=True)
    with open(Path(dossier) / "faux_prets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLONNES)
        w.writeheader()
        for a in range(1998, 2010):
            for m in range(1, 13):
                for i in range(par_mois):
                    accord = d.date(a, m, h.randint(1, 28))
                    verse = accord + d.timedelta(h.randint(5, 40))
                    secteur = h.choice(["722511", "541611", "236115"])
                    base = {"722511": 0.16, "541611": 0.05, "236115": 0.09}[secteur]
                    perte = verse + d.timedelta(h.randint(200, 1080)) if h.random() < base else None
                    # Après la crise, un prêt sain peut aussi être perdu.
                    if perte is None and h.random() < 0.14:
                        tard = verse + d.timedelta(h.randint(200, 1080))
                        perte = tard if tard >= CRISE else None
                    perte = perte if perte and perte <= FIN else None
                    montant = h.choice([25000, 50000, 100000, 350000])
                    w.writerow(
                        {
                            "AsOfDate": FIN,
                            "BorrName": f"ENTREPRISE INVENTEE {i}",
                            "BorrStreet": "1 rue Inventée",
                            "BankName": "BANQUE INVENTEE",
                            "GrossApproval": montant,
                            "SBAGuaranteedApproval": montant * h.choice([0.5, 0.75]),
                            "ApprovalDate": accord,
                            "FirstDisbursementDate": min(verse, FIN),
                            "ProcessingMethod": h.choice(["SBA Express Program", "7a General", "Programme rare"]),
                            "TermInMonths": 84,
                            "NaicsCode": secteur,
                            "FranchiseCode": "",
                            "BusinessType": "CORPORATION",
                            "LoanStatus": "CANCLD" if i == 0 else "CHGOFF" if perte else "EXEMPT",
                            "ChargeOffDate": perte or "",
                            "RevolverStatus": h.choice("YN"),
                            "JobsSupported": h.randint(0, 30),
                        }
                    )


if __name__ == "__main__":
    main(sys.argv[1])

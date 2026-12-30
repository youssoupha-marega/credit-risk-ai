"""Le cycle de vie du modèle : mettre en service, contrôler chaque mois, proposer un remplaçant, décider.

python -m risque.cycle demarrer 2005-01
python -m risque.cycle controler 2005-10
python -m risque.cycle remplacer 2005-10
python -m risque.cycle decider garder --par "Awa" --raison "Les pertes reviennent à la normale"
"""

import argparse
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import mlflow
import numpy as np
from mlflow.exceptions import MlflowException

from risque.modele import COLONNES, REGLAGES, charger, entrainer, entrainer_remplacant, mois, murs, resultat, risque
from risque.surveiller import FENETRE, alerte_ecart, alerte_niveau, monte, suivre

NOM = "risque-de-perte"
HAUSSE = 1.4
RAPPORTS = "donnees/rapports"


def preparer():
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
    mlflow.set_experiment("Avant la perte")
    return mlflow.MlflowClient()


def enregistrer(modele, g, t, alias, mesures):
    """Garde le modèle, ce qu'il a vu et ses mesures. Le mois de départ suit la version."""
    client = preparer()
    with mlflow.start_run(run_name=f"{alias} {t}"):
        mlflow.log_params({**REGLAGES, "mois": t, "colonnes": ",".join(COLONNES)})
        mlflow.log_metrics(mesures)
        mlflow.log_dict({"courbe": list(map(float, g))}, "courbe.json")
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "modele.txt"
            modele.save_model(chemin)
            mlflow.log_artifact(str(chemin))
        info = mlflow.lightgbm.log_model(modele, name="modele", registered_model_name=NOM)
    version = info.registered_model_version
    client.set_model_version_tag(NOM, version, "mois", t)
    client.set_registered_model_alias(NOM, alias, version)
    return int(version)


def lire(alias):
    client = preparer()
    v = client.get_model_version_by_alias(NOM, alias)
    g = mlflow.artifacts.load_dict(f"runs:/{v.run_id}/courbe.json")["courbe"]
    return mlflow.lightgbm.load_model(f"models:/{NOM}/{v.version}"), np.array(g), v.tags["mois"], int(v.version)


def demarrer(t):
    """Met en service un premier modèle, qui apprend seulement sur des résultats connus au mois t."""
    client = preparer()
    try:
        v = client.get_model_version_by_alias(NOM, "en_service")
        return {"version": int(v.version), "mois": v.tags["mois"], "deja_en_service": True}
    except MlflowException:
        pass  # aucun modèle en service : on entraîne le premier
    prets = charger()
    modele, g = entrainer(prets, mois(t))
    connus = murs(prets, mois(t))
    v = enregistrer(modele, g, t, "en_service", {"prets": len(connus), "taux_reel": float(resultat(connus).mean())})
    return {"version": v, "mois": t, "prets": len(connus)}


def controler(t):
    """Les alertes allumées à la fin du mois t. Rien d'après t n'est lu."""
    modele, g, depart, version = lire("en_service")
    prets = charger()
    m = mois(t)
    prets = prets[prets.versement_m <= m]
    s = suivre(prets, modele, g, mois(depart), m - 16, m)
    fin = s.tail(2)
    allumees = {
        "niveau": alerte_niveau(fin) == t,
        "hausse": bool(monte(s, HAUSSE).tail(2).all()),
        "ecart": alerte_ecart(fin) == t,
    }
    return {
        "mois": t,
        "version": version,
        "alertes": [n for n, a in allumees.items() if a],
        "alarme": allumees["niveau"] or allumees["hausse"],
        "rapport": round(float(s.rapport.iloc[-1]), 3),
        "ecart_score": round(float(s.ecart_score.iloc[-1]), 3),
    }


def rapport_ecart(t):
    """Page Evidently : en quoi les nouveaux prêts diffèrent de ceux que le modèle connaît."""
    from evidently import DataDefinition, Dataset, Report
    from evidently.presets import DataDriftPreset

    modele, _, depart, _ = lire("en_service")
    prets, m = charger(), mois(t)
    connus = murs(prets, mois(depart))
    avant = connus[connus.versement_m >= mois(depart) - 72]
    apres = prets[(prets.versement_m > m - FENETRE) & (prets.versement_m <= m)]
    tables = []
    for x in (avant, apres):
        x = x.sample(min(len(x), 5000), random_state=7)
        x = x[COLONNES].assign(risque_prevu=risque(modele, x)).astype({"secteur": str, "programme": str, "forme": str})
        tables.append(Dataset.from_pandas(x, data_definition=DataDefinition()))
    dossier = Path(os.environ.get("RISQUE_RAPPORTS", RAPPORTS))
    dossier.mkdir(parents=True, exist_ok=True)
    cible = dossier / f"ecart-{t}.html"
    Report([DataDriftPreset(method="psi")]).run(tables[1], tables[0]).save_html(str(cible))
    return str(cible)


def remplacer(t):
    """Entraîne le remplaçant avec ce qui est connu à la fin du mois t, sans le mettre en service."""
    prets, m = charger(), mois(t) + 1
    modele, g = entrainer_remplacant(prets, m)
    ancien = lire("en_service")[0]
    recents = prets[(prets.versement_m >= m - 12) & (prets.versement_m < m)]
    mesures = {
        "prevu_ancien": float(risque(ancien, recents).mean()),
        "prevu_remplacant": float(risque(modele, recents).mean()),
    }
    return {"version": enregistrer(modele, g, t, "remplacant", mesures), **mesures}


def decider(choix, par, raison):
    """Une personne décide. Son nom, sa raison et la date restent attachés à la version."""
    if choix not in ("garder", "remplacer") or not par.strip() or not raison.strip():
        raise ValueError("Il faut un choix (garder ou remplacer), un nom et une raison.")
    client = preparer()
    v = client.get_model_version_by_alias(NOM, "remplacant").version
    for cle, valeur in {
        "decision": choix,
        "par": par,
        "raison": raison,
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
    }.items():
        client.set_model_version_tag(NOM, v, cle, valeur)
    if choix == "remplacer":
        client.set_registered_model_alias(NOM, "en_service", v)
    client.delete_registered_model_alias(NOM, "remplacant")
    return {"version": int(v), "decision": choix}


def main():
    a = argparse.ArgumentParser(description="Cycle de vie du modèle")
    s = a.add_subparsers(dest="action", required=True)
    for n in ("demarrer", "controler", "rapport", "remplacer"):
        s.add_parser(n).add_argument("mois")
    d = s.add_parser("decider")
    d.add_argument("choix", choices=["garder", "remplacer"])
    d.add_argument("--par", required=True)
    d.add_argument("--raison", required=True)
    x = a.parse_args()
    actions = {"demarrer": demarrer, "controler": controler, "rapport": rapport_ecart, "remplacer": remplacer}
    try:
        r = decider(x.choix, x.par, x.raison) if x.action == "decider" else actions[x.action](x.mois)
    except MlflowException as e:
        raise SystemExit(f"Étape précédente manquante : {e.message}") from None
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()

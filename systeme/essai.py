"""Essai du système complet, avec de faux prêts : lance Airflow, répond comme une personne, vérifie MLflow.

python systeme/essai.py MOIS DOSSIER_DES_CAPTURES
"""

import sys
import time

import httpx
from playwright.sync_api import sync_playwright

AIRFLOW, MLFLOW = "http://localhost:8080", "http://localhost:5000"
MOIS, IMAGES = sys.argv[1:3]
DAG = "avant_la_perte"


def attendre(quoi, essai, minutes=6):
    fin, dernier = time.time() + 60 * minutes, None
    while time.time() < fin:
        try:
            dernier = essai()
            if dernier:
                return dernier
        except (httpx.HTTPError, KeyError, ValueError) as e:
            dernier = e
        time.sleep(4)
    raise SystemExit(f"Trop long : {quoi}. Dernier état : {dernier!r}")


def main():
    jeton = attendre(
        "Airflow démarre", lambda: httpx.get(f"{AIRFLOW}/auth/token").raise_for_status().json()["access_token"]
    )
    a = httpx.Client(base_url=f"{AIRFLOW}/api/v2", headers={"Authorization": f"Bearer {jeton}"}, timeout=30)
    attendre("la chaîne est lue", lambda: a.get(f"/dags/{DAG}").status_code == 200)
    r = a.post(f"/dags/{DAG}/dagRuns", json={"logical_date": None, "conf": {"mois": MOIS, "depart": "2005-01"}})
    r.raise_for_status()
    run = r.json()["dag_run_id"]
    base = f"/dags/{DAG}/dagRuns/{run}"

    def etats():
        liste = a.get(f"{base}/taskInstances").raise_for_status().json()["task_instances"]
        e = {t["task_id"]: t["state"] for t in liste}
        if "failed" in e.values():
            rate = next(k for k, v in e.items() if v == "failed")
            print(a.get(f"{base}/taskInstances/{rate}/logs/1").text[-4000:])
            raise SystemExit(f"Étape ratée : {rate}")
        return e

    def attend_une_personne():
        e = etats()
        return (
            e.get("entrainer_le_remplacant") == "success"
            and e["une_personne_decide"] in ("deferred", "awaiting_input")
            and e
        )

    print(attendre("la décision est demandée", attend_une_personne, 10))
    registre = httpx.Client(base_url=f"{MLFLOW}/api/2.0/mlflow", timeout=30)

    def version(alias):
        p = {"name": "risque-de-perte", "alias": alias}
        return registre.get("/registered-models/alias", params=p).raise_for_status().json()["model_version"]

    assert version("en_service")["version"] == "1", "Le remplaçant s'est mis en service sans décision"

    with sync_playwright() as p:
        g = p.chromium.launch().new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1.5)

        def capture(nom, adresse, pause=5000):
            g.goto(adresse)
            g.wait_for_timeout(pause)
            g.screenshot(path=f"{IMAGES}/{nom}.png")

        capture("airflow-attente", f"{AIRFLOW}/dags/{DAG}/runs/{run}", 7000)
        capture("airflow-decision", f"{AIRFLOW}/dags/{DAG}/runs/{run}/tasks/une_personne_decide/required_actions", 6000)
        reponse = {
            "chosen_options": ["remplacer"],
            "params_input": {"nom": "Awa (essai)", "raison": "Les pertes montent, $(rm -rf /) n'est qu'un texte"},
        }
        a.patch(f"{base}/taskInstances/une_personne_decide/-1/hitlDetails", json=reponse).raise_for_status()
        print(attendre("la fin", lambda: (e := etats()).get("appliquer_la_decision") == "success" and e))
        capture("airflow-fin", f"{AIRFLOW}/dags/{DAG}/runs/{run}", 7000)
        capture("mlflow-essai", f"{MLFLOW}/#/models/risque-de-perte", 6000)

    v = version("en_service")
    marques = {t["key"]: t["value"] for t in v["tags"]}
    assert v["version"] == "2" and marques["par"] == "Awa (essai)" and "$(rm -rf /)" in marques["raison"], marques
    print("Décision enregistrée :", marques)


if __name__ == "__main__":
    main()

# Relancer chez soi

Il faut Python 3.12, et Node 22 pour le jeu. Les fichiers bruts prennent environ 900 Mo.

## Refaire le test

```bash
pip install -r requirements-dev.txt
python -m risque.telecharger
cd transformations && dbt build --profiles-dir . && cd ..
python -m risque.regler     # années de réglage seulement
python -m risque.evaluer    # le test
python -m risque.expliquer  # SHAP
```

## Lancer le jeu

```bash
cd interface && npm ci && npm run build && cd ..
uvicorn risque.api:app
```

Ouvrez <http://localhost:8000>.

## Lancer le système complet

Il faut Docker et environ 6 Go de mémoire. Téléchargez d'abord les prêts.

```bash
docker compose up --build
```

Sous Linux, donnez d'abord les droits d'écriture aux dossiers partagés : `chmod -R 777 donnees transformations`.

| Outil | Adresse |
|---|---|
| Airflow | <http://localhost:8080> |
| MLflow | <http://localhost:5000> |
| Le jeu | <http://localhost:8000> |

Dans Airflow, ouvrez `avant_la_perte`, lancez la chaîne et choisissez un mois. Si l'alarme sonne, elle s'arrête à `une_personne_decide` et attend votre nom, votre choix et votre raison.

Les ports sont ouverts seulement sur votre ordinateur, sans mot de passe. Ne les exposez pas sur Internet.

## Sans Docker

```bash
python -m risque.cycle demarrer 2005-01
python -m risque.cycle controler 2005-10
python -m risque.cycle rapport 2005-10
python -m risque.cycle remplacer 2005-10
python -m risque.cycle decider garder --par "Votre nom" --raison "Votre raison"
mlflow server --backend-store-uri sqlite:///mlflow.db
```

# Le système

Le jeu en ligne montre des résultats déjà calculés. Derrière, le système complet tourne sur un ordinateur avec Docker.

| Étape | Outil | Ce qu'il garantit |
|---|---|---|
| Préparer | dbt, DuckDB | 8 tests ; aucun nom ne passe |
| Enchaîner | Airflow | les étapes dans l'ordre, et l'attente d'une décision |
| Garder | MLflow | chaque version, ses mesures, qui a décidé et pourquoi |
| Comparer | Evidently | ce qui a changé dans les prêts |
| Expliquer | SHAP | ce que le modèle regarde |

## Les vrais écrans

### dbt prépare et teste

![Deux tables et leurs tests dans dbt](images/dbt.png)

La table `prets` passe seulement si aucun nom, aucune adresse et aucune banque ne s'y trouve. Les pertes datées d'avant le versement du prêt sont des erreurs de saisie : le test exige qu'elles restent très rares.

### Airflow attend une personne

![Airflow affiche l'alarme et demande un nom, une raison et un choix](images/airflow.png)

La chaîne s'arrête ici. Elle ne repart qu'avec un nom, une raison et un choix. Cette image vient de l'essai automatique, fait avec de faux prêts.

### MLflow garde la décision

![Trois versions du modèle dans MLflow, avec la décision et sa raison](images/mlflow.png)

Vrais prêts. En octobre 2005, le remplaçant est refusé et l'ancien modèle reste en service. La personne et la raison sont des exemples.

### Evidently montre ce qui a changé

![Comparaison des prêts, information par information](images/evidently.png)

Vrais prêts. À gauche, ceux que le modèle connaît. À droite, les plus récents.

## Pourquoi il n'est pas en ligne

Airflow est un outil interne, lourd, qui doit rester allumé. Le mettre en ligne coûterait cher et n'aiderait pas le visiteur. À chaque changement du code, GitHub Actions installe tout le système, lance la chaîne avec de faux prêts, répond à la question d'Airflow et vérifie la décision dans MLflow.

# Le système

Le jeu en ligne montre des résultats déjà calculés. Derrière, le système complet tourne sur un ordinateur avec Docker.

| Étape | Outil | Ce qu'il garantit |
|---|---|---|
| Préparer | dbt, DuckDB | 8 tests ; aucun nom ne passe |
| Enchaîner | Airflow | les étapes dans l'ordre, et l'attente d'une décision |
| Garder | MLflow | chaque version, ses mesures, qui a décidé et pourquoi |
| Comparer | Evidently | ce qui a changé dans les prêts |
| Expliquer | SHAP | ce que le modèle regarde |

## Pourquoi il n'est pas en ligne

Airflow est un outil interne, lourd, qui doit rester allumé. Le mettre en ligne coûterait cher et n'aiderait pas le visiteur. À chaque changement du code, GitHub Actions installe tout le système, lance la chaîne avec de faux prêts, répond à la question d'Airflow et vérifie la décision dans MLflow.

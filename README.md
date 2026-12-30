# Avant la perte

**L'alarme sonne. Que faites-vous ?** Un modèle prévoit les pertes d'une banque. Le monde change, et le modèle vieillit. Ce projet le surveille mois par mois, sur 1,7 million de vrais prêts, puis laisse une personne décider.

**[Jouer](https://avant-la-perte-9937f3917e66.herokuapp.com/)** · [Documentation](https://avant-la-perte-9937f3917e66.herokuapp.com/guide/) · [Essayer l'API](https://avant-la-perte-9937f3917e66.herokuapp.com/api/docs)

[![L'alarme sonne en octobre 2005 : garder le modèle ou prendre le remplaçant ?](docs/images/jeu.png)](https://avant-la-perte-9937f3917e66.herokuapp.com/)

La première ouverture peut prendre quelques secondes : le petit serveur se réveille.

## Le problème et la solution

- **Le problème :** Une banque se fie à un modèle pour prévoir ses pertes. Quand l'économie change, il se trompe, et personne ne le voit tout de suite.
- **La solution :** Le système compare chaque mois les pertes réelles aux pertes attendues. Si l'alarme sonne, il prépare un remplaçant. Une personne choisit, et sa raison est gardée.
- **Le résultat :** L'alarme n'a pas fait mieux qu'une règle simple. Mais en 2016, elle a révélé un modèle qui voyait deux fois trop de pertes.

## La démo en vidéo

<a href="https://avant-la-perte-9937f3917e66.herokuapp.com/guide/videos/demo.mp4"><img src="docs/images/video.png" width="270" alt="Voir la vidéo : le jeu, puis Airflow, MLflow et Evidently"></a>

Vidéo sans son, avec les vrais écrans.

## Le résultat, sans l'embellir

| Période de test | Alarme avec le modèle | Alarme sans modèle | Grosses pertes |
|---|---|---|---|
| 2005 à 2009 | octobre 2005 | octobre 2005 | février 2008 |
| 2015 à 2023 | juillet 2016 | jamais | jamais |

- **28 mois d'avance en 2005, mais surtout par chance.** Les pertes revenaient à la normale après une période très basse. La règle simple a sonné le même mois.
- **Fausse alarme en 2016, mais bon remplaçant.** Sur les prêts de l'année suivante, l'ancien modèle prévoyait 4,5 % de pertes, le remplaçant 1,6 %. La réalité : 2,0 %.
- Les règles étaient [écrites avant le test](docs/protocole.md). [Tous les chiffres et les limites](docs/resultats.md)

## Côté produit

- **Pour qui :** la personne responsable du risque dans une banque ou une assurance.
- **Le choix principal :** l'outil ne change jamais de modèle tout seul. Il attend une décision, un nom et une raison.
- **Écarté :** accepter ou refuser un prêt. Le modèle n'est pas assez précis pour juger une entreprise, et ce n'est pas son rôle.

## Côté technique

| Étape | Outils |
|---|---|
| Préparer et tester 2 millions de prêts | dbt, DuckDB |
| Prévoir le risque, expliquer le modèle | LightGBM, SHAP |
| Enchaîner, puis attendre une personne | Airflow |
| Garder les versions et les décisions | MLflow |
| Montrer ce qui a changé | Evidently |
| Servir le jeu | FastAPI, React, Docker |

![Airflow s'arrête et attend la décision d'une personne](docs/images/airflow.png)

![MLflow garde chaque version, avec la décision et sa raison](docs/images/mlflow.png)

À chaque changement, GitHub Actions installe tout le système, lance la chaîne avec de faux prêts, répond à Airflow et vérifie la décision dans MLflow. Pour l'installer, suivez [Relancer chez soi](docs/relancer.md).

## Données et licences

Prêts 7(a) publiés par la [U.S. Small Business Administration](https://data.sba.gov/dataset/7a-504-foia). Les noms, adresses et banques sont retirés dès la première étape. La licence [MIT](LICENSE) couvre seulement le code. Projet indépendant, sans lien avec cette agence.

Réalisé par [Youssoupha Marega](https://www.youssouphamarega.com).

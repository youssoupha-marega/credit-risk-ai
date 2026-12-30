# Avant la perte

**Un modèle prévoit les pertes d'une banque. Le monde change. Qui s'en rend compte ?**

Ce projet surveille un modèle de risque, mois par mois, sur 1,7 million de vrais prêts américains. Quand l'alarme sonne, il prépare un remplaçant. Puis une personne décide.

[Jouer](/){ .md-button .md-button--primary } [Essayer l'API](/api/docs){ .md-button }

<video controls playsinline preload="metadata" poster="images/video-debut.png" width="270">
  <source src="videos/demo.mp4" type="video/mp4">
</video>

Une minute, sans son : le jeu, puis dbt, Airflow, MLflow, Evidently et SHAP.

## Ce que le test a montré

- **En 2005,** l'alarme a sonné 28 mois avant les grosses pertes, mais surtout par chance. Une règle simple, sans modèle, a sonné le même mois.
- **En 2016,** l'alarme était fausse. Mais elle a révélé un modèle trop pessimiste, et le remplaçant était bien plus juste.
- **La leçon :** une alarme ne dit pas quoi faire. Elle dit qu'une personne doit regarder.

## Lire la suite

| Vous voulez | Page |
|---|---|
| Savoir d'où viennent les prêts | [Les données](donnees.md) |
| Comprendre l'alarme | [La méthode](methode.md) |
| Vérifier que les règles étaient fixées avant | [Le protocole](protocole.md) |
| Voir tous les chiffres et les limites | [Les résultats](resultats.md) |
| Voir Airflow, MLflow et Evidently | [Le système](systeme.md) |
| L'installer | [Relancer chez soi](relancer.md) |

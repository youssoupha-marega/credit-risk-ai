# Les règles du test, écrites avant de l'ouvrir

Ce fichier a été enregistré avant le premier calcul sur les années de test. L'historique Git le montre.

## La question

**L'alerte sonne-t-elle avant que les pertes soient là ?** La réponse sera publiée, même si c'est non.

## Les mots

- **Perte :** le prêt est radié dans les 36 mois après le premier versement.
- **Modèle en service :** au mois T, il apprend seulement sur les prêts versés plus de 36 mois avant T.
- **Pertes attendues :** celles que le modèle prévoit pour les prêts qu'il n'a jamais vus, selon leur âge.
- **Rapport :** pertes réelles divisées par pertes attendues, sur 3 mois.
- **Niveau habituel :** la médiane des 12 mois d'avant, sans compter les 3 derniers.
- **Les pertes sont là :** le taux de perte du portefeuille est au moins deux fois son niveau normal, deux mois de suite. Niveau normal : moyenne des quatre années avant le test.

## Les alertes

Chaque alerte demande deux mois de suite. Les deux premières exigent aussi que le hasard soit peu probable (moins de 1 sur 1 000).

| Alerte | Condition | Rôle |
|---|---|---|
| Niveau | rapport d'au moins 1,25 | alerte principale |
| Hausse | rapport au moins 1,4 fois son niveau habituel | alerte principale |
| Écart | les nouveaux prêts diffèrent de ceux connus (PSI du score d'au moins 0,25) | information |
| **À battre** | sans modèle : taux de perte au moins 1,6 fois son niveau habituel | comparaison |

L'alerte principale est la première des deux. Les seuils 1,4 et 1,6 sont choisis de la même façon : les plus petits, parmi 1,2 à 2, qui ne sonnent jamais de 1996 à 2004.

## Les années

- **Réglage :** 1996 à 2004.
- **Test 1 :** janvier 2005 à décembre 2009, modèle mis en service en janvier 2005.
- **Test 2 :** janvier 2015 à septembre 2023, modèle mis en service en janvier 2015.

Le test 2 s'arrête en septembre 2023 pour que chaque prêt ait eu 36 mois pour montrer son résultat.

## Le remplaçant

Au mois de l'alerte, un remplaçant apprend avec les 60 derniers mois, prêts récents compris. Il est comparé à l'ancien modèle et à la règle simple (taux passé par secteur et par taille de prêt) sur les prêts versés dans les 12 mois suivants.

Il est conseillé seulement s'il est meilleur sur **deux mesures** : l'erreur logarithmique et l'écart entre risque prévu et risque réel.

## Ce qui était déjà connu

- Les taux de perte par année ont été vus pendant la vérification des données : 3,9 % pour 2004, 13,2 % pour 2007, 1,4 % pour 2012. Aucun modèle ni aucune alerte n'avait été essayé sur les années de test.
- La crise de 2008 est connue de tous. Ce test montre ce que l'outil aurait signalé, pas qu'il prévoit une crise.

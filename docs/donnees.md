# Les données

Les prêts viennent de la [U.S. Small Business Administration](https://data.sba.gov/dataset/7-a-504-foia) (SBA). Cette agence garantit une partie des prêts faits par les banques aux petites entreprises. Les fichiers sont publics.

| | |
|---|---|
| Prêts publiés, de 1991 à septembre 2026 | 1 976 761 |
| Prêts gardés : versés et non annulés | 1 707 533 |
| Prêts perdus dans les 36 mois | 68 245 |

## Ce qui est retiré

Les noms, les adresses et les banques sont retirés dès la première étape. Ils ne sont ni dans la base finale, ni dans le dépôt, ni sur le site. Un test bloque la chaîne si une de ces colonnes réapparaît.

## Les pièges trouvés

**La durée du prêt est réécrite après une perte.** Un modèle qui l'utilise paraît excellent, mais il lit la réponse. Cette colonne est interdite.

**Le secteur est vide pour environ la moitié des prêts avant 2001.** Il est rempli ensuite. Une alarme sur chaque colonne sonnerait donc sans arrêt pour un changement de formulaire. C'est pourquoi l'écart est mesuré sur le risque prévu.

**Les pertes sont notées par vagues.** Fin 2004, très peu de pertes sont enregistrées, puis le niveau remonte. Cette remontée a déclenché l'alarme de 2005.

**36 mois ne suffisent pas à tout voir.** Pour les prêts de 2007, 16 % étaient perdus après 36 mois, et 28 % après 60 mois. L'alarme utilise 36 mois pour réagir plus vite.

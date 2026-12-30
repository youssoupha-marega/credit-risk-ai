# La méthode

```mermaid
flowchart LR
  A[Prêts publics] --> B[Nettoyer et tester]
  B --> C[Comparer les pertes<br>réelles et attendues]
  C -->|calme| D[Rien à faire]
  C -->|alarme| E[Entraîner<br>un remplaçant]
  E --> F{Une personne décide}
  F -->|garder| G[Ancien modèle]
  F -->|remplacer| H[Nouveau modèle]
```

## Le modèle

LightGBM prévoit la chance qu'un prêt soit perdu dans les 36 mois. Il connaît huit informations : le montant, la part garantie, le nombre d'emplois, le secteur, le programme, la forme de l'entreprise, le crédit renouvelable et la franchise.

En janvier 2005, il apprend seulement sur les prêts versés avant janvier 2002. Les prêts plus récents n'ont pas encore montré leur résultat.

## Les pertes attendues

Un prêt de 6 mois est rarement perdu. Un prêt de 30 mois l'est plus souvent. Le système multiplie donc le risque de chaque prêt par la part des pertes qui arrive à son âge. Il obtient le nombre de pertes à attendre ce mois-ci, puis le compare à la réalité.

## L'alarme

Elle sonne si les pertes dépassent nettement les pertes attendues, ou si elles montent vite par rapport aux 12 mois d'avant. Il faut deux mois de suite. Les seuils exacts sont dans [le protocole](protocole.md).

## Le remplaçant

Il apprend sur les 60 derniers mois, prêts récents compris. Un prêt récent sans perte compte peu, car il a encore le temps d'être perdu. Techniquement, c'est un modèle de Poisson avec un décalage selon l'âge du prêt.

Il ne se met jamais en service tout seul.

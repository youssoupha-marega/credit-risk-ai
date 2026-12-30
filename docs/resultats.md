# Les résultats

Le test a été ouvert une seule fois, avec [des règles écrites avant](protocole.md).

## Quand l'alarme a sonné

| Période | Avec le modèle | Règle simple, sans modèle | Grosses pertes |
|---|---|---|---|
| 2005 à 2009 | octobre 2005 | octobre 2005 | février 2008 |
| 2015 à 2023 | juillet 2016 | jamais | jamais |

Selon les règles fixées, l'alarme de 2005 a 28 mois d'avance. **Je ne m'y fie pas,** pour trois raisons :

1. La règle simple sonne le même mois. Le modèle n'apporte rien à cette alarme.
2. En octobre 2005, il y avait 733 pertes pour 766 attendues. Les pertes revenaient au niveau attendu, elles ne le dépassaient pas.
3. En décembre 2005, elles étaient déjà redescendues à 485.

L'alarme qui compare au niveau attendu a sonné en mars 2008, un mois **après** l'arrivée des grosses pertes.

L'alerte d'écart, qui signale des prêts différents de ceux connus, s'est allumée dès février 2005, puis en octobre 2018. Elle était seulement informative.

## L'ancien modèle ou le remplaçant ?

Sur les prêts versés dans les 12 mois après l'alarme.

| Depuis novembre 2005 : 88 167 prêts, 9,0 % perdus | Risque prévu | Erreur logarithmique | Tri (AUC) |
|---|---|---|---|
| Ancien modèle | 6,3 % | 0,338 | 0,54 |
| Remplaçant | 4,5 % | 0,322 | 0,62 |
| Règle simple | 3,9 % | **0,319** | **0,63** |

Le remplaçant trie mieux, mais il annonce encore moins de pertes. Selon les règles, il n'était **pas conseillé**. La règle simple fait mieux que lui sur l'erreur et le tri.

| Depuis août 2016 : 57 085 prêts, 2,0 % perdus | Risque prévu | Erreur logarithmique | Tri (AUC) |
|---|---|---|---|
| Ancien modèle | 4,5 % | 0,103 | 0,66 |
| Remplaçant | **1,6 %** | **0,093** | **0,69** |
| Règle simple | 4,8 % | 0,106 | 0,65 |

Ici le remplaçant gagne partout. Il était conseillé.

## Les limites

- **Deux alarmes seulement.** C'est trop peu pour dire si l'alarme est fiable en général.
- **La crise est connue.** Le test rejoue le passé. Il ne prouve pas que l'outil verrait la prochaine crise.
- **Les programmes changent.** La SBA a modifié ses règles et ses garanties plusieurs fois. Une partie des écarts vient de là.
- **Une date de perte est une date de dossier.** L'entreprise a souvent cessé de payer des mois plus tôt.
- **Le modèle trie faiblement.** Un tri entre 0,54 et 0,69 ne permet pas de juger un prêt. L'outil ne le fait pas.

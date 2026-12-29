-- depends_on: {{ ref('prets') }}
-- Échoue si une colonne personnelle ou réécrite après la perte arrive jusqu'à la table finale.
select column_name
from information_schema.columns
where table_name = 'prets'
  and regexp_matches(lower(column_name), 'borr|bank|street|zip|city|term|statut|status|charge')

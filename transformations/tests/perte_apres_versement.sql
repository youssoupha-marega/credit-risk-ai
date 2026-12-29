-- Les pertes datées d'avant le versement sont des erreurs de saisie : elles doivent rester très rares.
select count(*) as n
from {{ ref('prets') }}
where perte < versement
having count(*) > 100

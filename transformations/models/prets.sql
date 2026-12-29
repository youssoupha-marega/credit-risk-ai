{{ config(materialized='table') }}
-- Un prêt versé par ligne. Les mois comptent depuis le premier versement.
select
    row_number() over (order by versement, accord, montant, secteur, emplois, perte) as id,
    date_trunc('month', versement)::date as mois_versement,
    versement,
    perte,
    arrete_au,
    montant,
    garanti / nullif(montant, 0) as part_garantie,
    least(emplois, 500) as emplois,
    case
        when secteur in ('31', '32', '33') then '31-33'
        when secteur in ('44', '45') then '44-45'
        when secteur in ('48', '49') then '48-49'
        else coalesce(secteur, 'inconnu')
    end as secteur,
    case
        when programme in (
            'SBA Express Program', 'Preferred Lenders Program', '7a General',
            'Low Documentation Program', 'Certified Lenders Program', 'Community Express'
        ) then programme
        else 'Autre'
    end as programme,
    coalesce(forme, 'inconnu') as forme,
    renouvelable,
    franchise,
    case when perte is not null then greatest(datediff('month', versement, perte), 0) end as mois_avant_perte
from {{ ref('prets_lus') }}
where versement is not null
  and statut not in ('CANCLD', 'COMMIT')
  and montant > 0
  and versement between date '1991-01-01' and arrete_au

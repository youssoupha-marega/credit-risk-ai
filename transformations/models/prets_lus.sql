-- Lecture des fichiers bruts. Les noms, adresses et banques s'arrêtent ici.
select
    cast(ApprovalDate as date) as accord,
    cast(FirstDisbursementDate as date) as versement,
    cast(ChargeOffDate as date) as perte,
    cast(AsOfDate as date) as arrete_au,
    cast(GrossApproval as double) as montant,
    cast(SBAGuaranteedApproval as double) as garanti,
    cast(JobsSupported as double) as emplois,
    left(NaicsCode, 2) as secteur,
    ProcessingMethod as programme,
    BusinessType as forme,
    RevolverStatus = 'Y' as renouvelable,
    coalesce(FranchiseCode, '') <> '' as franchise,
    LoanStatus as statut
from read_csv('{{ env_var("RISQUE_BRUT", "../donnees/brut") }}/*.csv', all_varchar = true, header = true, union_by_name = true)

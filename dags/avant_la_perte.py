"""Rejoue un mois : préparer, contrôler, proposer un remplaçant, attendre la décision d'une personne."""

import json

from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.hitl import HITLOperator
from airflow.sdk import Param, dag, task

CYCLE = "cd /projet && /opt/risque/bin/python -m risque.cycle"


def etape(nom, commande, **options):
    return BashOperator(task_id=nom, bash_command=commande, append_env=True, **options)


@dag(
    dag_id="avant_la_perte",
    schedule=None,
    catchup=False,
    params={
        "mois": Param("2005-10", type="string", pattern=r"^\d{4}-(0[1-9]|1[0-2])$", title="Mois à contrôler"),
        "depart": Param("2005-01", type="string", pattern=r"^\d{4}-(0[1-9]|1[0-2])$", title="Mise en service"),
    },
    doc_md="L'outil surveille un modèle. Il ne refuse et n'accepte jamais un prêt.",
    tags=["risque"],
)
def avant_la_perte():
    preparer = etape(
        "preparer_les_prets",
        "cd /projet/transformations && /opt/risque/bin/dbt build --profiles-dir . --target-path /tmp/dbt",
    )
    service = etape("modele_en_service", CYCLE + " demarrer {{ params.depart }}")
    controler = etape(
        "controler_le_mois", CYCLE + " controler {{ params.mois }}", output_processor=lambda sortie: json.loads(sortie)
    )

    @task.branch(task_id="alarme")
    def alarme(resultat):
        return ["rapport_des_ecarts", "entrainer_le_remplacant"] if resultat["alarme"] else "rien_a_signaler"

    rien = etape("rien_a_signaler", "echo 'Pas d alarme ce mois-ci.'")
    rapport = etape("rapport_des_ecarts", CYCLE + " rapport {{ params.mois }}")
    remplacant = etape(
        "entrainer_le_remplacant",
        CYCLE + " remplacer {{ params.mois }}",
        output_processor=lambda sortie: json.loads(sortie),
    )
    decision = HITLOperator(
        task_id="une_personne_decide",
        subject="L'alarme a sonné en {{ params.mois }}. Que faites-vous ?",
        body=(
            "Risque prévu sur les prêts des 12 derniers mois :\n\n"
            "- ancien modèle : {{ '%.1f' | format(100 * ti.xcom_pull('entrainer_le_remplacant')['prevu_ancien']) }} %\n"
            "- remplaçant : {{ '%.1f' | format(100 * ti.xcom_pull('entrainer_le_remplacant')['prevu_remplacant']) }} %\n"
        ),
        options=["garder", "remplacer"],
        # Un nom ou une raison vide est refusé plus loin, par risque.cycle.
        params={
            "nom": Param("", type="string", title="Votre nom"),
            "raison": Param("", type="string", title="Votre raison"),
        },
    )
    # Les réponses passent par des variables d'environnement : un texte tapé ne devient jamais une commande.
    appliquer = etape(
        "appliquer_la_decision",
        CYCLE + ' decider "$CHOIX" --par "$NOM" --raison "$RAISON"',
        env={
            "CHOIX": "{{ ti.xcom_pull('une_personne_decide')['chosen_options'][0] }}",
            "NOM": "{{ ti.xcom_pull('une_personne_decide')['params_input']['nom'] }}",
            "RAISON": "{{ ti.xcom_pull('une_personne_decide')['params_input']['raison'] }}",
        },
    )

    preparer >> service >> controler
    alarme(controler.output) >> [rien, rapport, remplacant]
    [rapport, remplacant] >> decision >> appliquer


avant_la_perte()

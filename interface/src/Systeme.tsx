const ETAPES = [
  ["Préparer", "dbt et DuckDB nettoient les prêts et retirent les noms et adresses. Des tests bloquent la suite si une donnée est mauvaise."],
  ["Contrôler", "Les pertes réelles du mois sont comparées aux pertes attendues. Evidently montre ce qui a changé dans les prêts."],
  ["Proposer", "Si l'alarme sonne, un remplaçant apprend avec les prêts récents. MLflow garde chaque version et ses mesures."],
  ["Décider", "Airflow s'arrête et attend une personne. Son nom et sa raison restent attachés au modèle."],
] as const;

export function Systeme() {
  return (
    <>
      <header className="entete">
        <h1>Une machine surveille. Une personne décide.</h1>
        <p>Derrière le jeu, un vrai système rejoue ces quatre étapes pour le mois choisi.</p>
      </header>
      <ol className="etapes">{ETAPES.map(([n, t]) => <li key={n}><h2>{n}</h2><p>{t}</p></li>)}</ol>
      <section>
        <h2>Ce que l'outil ne fait pas</h2>
        <p>Il ne refuse et n'accepte jamais un prêt. Il ne donne pas la note d'une entreprise. Il dit seulement si le modèle est encore fiable.</p>
        <p>Le système complet tourne sur un ordinateur, avec Docker. Ce site montre ses résultats.</p>
        <p className="liens"><a href="/guide/">Lire la documentation</a><a href="/api/docs">Essayer l'API</a><a href="https://github.com/youssoupha-marega/credit-risk-ai">Voir le code</a></p>
      </section>
    </>
  );
}

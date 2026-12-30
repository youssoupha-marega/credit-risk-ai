import { enMots, nombre, pourcent, useLecture, type Preuves as Donnees, type Scene } from "./api";

export function Preuves() {
  const { valeur: d, erreur } = useLecture<Donnees>("/api/preuves");
  if (erreur) return <p className="avis">Les données ne répondent pas. Rechargez la page dans quelques secondes.</p>;
  if (!d) return <p className="avis">Chargement…</p>;
  const mois = (m: string | null) => (m ? enMots(m) : "jamais");
  return (
    <>
      <header className="entete">
        <h1>Le modèle n'a pas battu une règle simple.</h1>
        <p>Les règles du test étaient écrites avant de l'ouvrir. Voici ce qui est arrivé, même quand ça ne m'arrange pas.</p>
      </header>

      <section>
        <h2>Quand l'alarme a sonné</h2>
        <div className="defile"><table>
          <thead><tr><th scope="col">Période</th><th scope="col">Avec le modèle</th><th scope="col">Sans modèle</th><th scope="col">Grosses pertes</th></tr></thead>
          <tbody>
            <tr><th scope="row">2005 à 2009</th><td>{mois(d["2008"].principale)}</td><td>{mois(d["2008"].alertes.simple)}</td><td>{mois(d["2008"].pertes_la)}</td></tr>
            <tr><th scope="row">2015 à 2023</th><td>{mois(d["2020"].principale)}</td><td>{mois(d["2020"].alertes.simple)}</td><td>{mois(d["2020"].pertes_la)}</td></tr>
          </tbody>
        </table></div>
        <p>« Sans modèle » suit seulement le taux de perte. En 2005, les deux alarmes sonnent ensemble. En 2016, le modèle donne une fausse alarme que la règle simple évite.</p>
        <p><b>Et les 28 mois d'avance de 2005&nbsp;?</b> Il ne faut pas s'y fier. À ce moment, les pertes revenaient à leur niveau attendu après une période très basse. En décembre 2005, elles étaient déjà redescendues. L'alarme qui compare au niveau attendu, elle, a sonné en {mois(d["2008"].alertes.niveau)}&nbsp;: un mois trop tard.</p>
      </section>

      <section>
        <h2>Ce que le modèle prévoyait, et la réalité</h2>
        <p>Part des prêts perdus dans les 36 mois, par année de versement.</p>
        <div className="deux">{(["2008", "2020"] as Scene[]).map((s) => <Cohortes key={s} d={d[s]} />)}</div>
        <p className="note">36 mois ne montrent qu'une partie des pertes. Pour les prêts de 2007, {pourcent(d["2008"].cohortes[2].reel_36, 0)} étaient perdus après 36 mois, et {pourcent(d["2008"].cohortes[2].reel_60 ?? 0, 0)} après 60 mois.</p>
      </section>

      <section>
        <h2>L'ancien, le remplaçant et la règle simple</h2>
        <p>Sur les prêts versés dans les 12 mois après l'alarme. Le risque prévu doit être proche du risque réel. Le tri dit si les prêts perdus étaient classés plus risqués&nbsp;: 0,5 équivaut au hasard.</p>
        {(["2008", "2020"] as Scene[]).map((s) => (
          <div className="defile" key={s}><table>
            <caption>Depuis {enMots(d[s].remplacant.depuis)}, {nombre(d[s].remplacant.prets)} prêts. Perte réelle&nbsp;: {pourcent(d[s].remplacant.reel)}</caption>
            <thead><tr><th scope="col">Méthode</th><th scope="col">Risque prévu</th><th scope="col">Erreur</th><th scope="col">Tri</th></tr></thead>
            <tbody>{([["ancien", "Ancien modèle"], ["remplacant", "Remplaçant"], ["regle", "Règle simple"]] as const).map(([k, n]) => {
              const m = d[s].remplacant.mesures[k];
              return <tr key={k}><th scope="row">{n}</th><td>{pourcent(m.prevu)}</td><td>{m.erreur.toFixed(3).replace(".", ",")}</td><td>{m.tri.toFixed(2).replace(".", ",")}</td></tr>;
            })}</tbody>
          </table></div>
        ))}
        <p>En 2005, la règle simple a la plus petite erreur et le meilleur tri. En 2016, c'est le remplaçant.</p>
      </section>

      <section>
        <h2>Ce qui compte pour le modèle</h2>
        <p>Part de chaque information dans le calcul du risque, en 2016 (méthode SHAP). C'est ce que le modèle regarde, pas la cause des pertes.</p>
        <Poids ancien={d.explications["2020"].ancien} nouveau={d.explications["2020"].remplacant} />
      </section>
    </>
  );
}

function Cohortes({ d }: { d: Donnees[Scene] }) {
  const max = Math.max(...d.cohortes.flatMap((c) => [c.prevu, c.reel_36]));
  return (
    <figure className="cohortes">
      <figcaption><span><i className="b-reel" />Réalité</span><span><i className="b-autre" />Prévu</span></figcaption>
      {d.cohortes.map((c) => (
        <div key={c.annee}>
          <span>{c.annee}</span>
          <div>
            <p><i className="b-reel" style={{ width: `${(76 * c.reel_36) / max}%` }} />{pourcent(c.reel_36)}</p>
            <p><i className="b-autre" style={{ width: `${(76 * c.prevu) / max}%` }} />{pourcent(c.prevu)}</p>
          </div>
        </div>
      ))}
    </figure>
  );
}

function Poids({ ancien, nouveau }: { ancien: Record<string, number>; nouveau: Record<string, number> }) {
  const noms = Object.keys(nouveau).sort((a, b) => nouveau[b] - nouveau[a]);
  const max = Math.max(...Object.values(ancien), ...Object.values(nouveau));
  return (
    <figure className="cohortes poids">
      <figcaption><span><i className="b-choix" />Remplaçant</span><span><i className="b-autre" />Ancien</span></figcaption>
      {noms.map((n) => (
        <div key={n}>
          <span>{n}</span>
          <div>
            <p><i className="b-choix" style={{ width: `${(76 * nouveau[n]) / max}%` }} />{pourcent(nouveau[n], 0)}</p>
            <p><i className="b-autre" style={{ width: `${(76 * ancien[n]) / max}%` }} />{pourcent(ancien[n], 0)}</p>
          </div>
        </div>
      ))}
    </figure>
  );
}

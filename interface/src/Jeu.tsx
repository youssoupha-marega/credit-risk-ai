import { useEffect, useState } from "react";
import { enMots, lire, nombre, surMille, useLecture, type Choix, type Mois, type Scene, type Suite } from "./api";
import { Courbe } from "./Courbe";

type Alertes = { principale: string; pertes_la: string | null };

const TEXTES: Record<Scene, { contexte: string; suite: string; lecon: string }> = {
  "2008": {
    contexte: "Les pertes montent vite depuis quelques mois. Un remplaçant est prêt : il a appris avec les prêts les plus récents.",
    suite: "Le remplaçant avait surtout vu de bonnes années : il annonçait encore moins de pertes que l'ancien. Il classait pourtant mieux les prêts risqués. Aucun des deux n'a vu la crise venir.",
    lecon: "L'alarme a sonné 28 mois avant les grosses pertes, mais surtout par chance : les pertes revenaient à la normale après une période très basse. Une règle simple, sans modèle, a sonné le même mois.",
  },
  "2020": {
    contexte: "Ce modèle a appris pendant la crise de 2008. Les pertes montent un peu, et un remplaçant est prêt.",
    suite: "L'ancien modèle se croyait encore en pleine crise : il voyait plus de deux fois trop de pertes. Le remplaçant était bien plus juste.",
    lecon: "C'était une fausse alarme : les grosses pertes ne sont jamais venues. Mais elle a fait regarder un modèle devenu trop pessimiste.",
  },
};

const douceur = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

export function Jeu() {
  const [scene, setScene] = useState<Scene>("2008");
  const [reussis, setReussis] = useState(0);
  const suivante = (gagne: boolean) => { setReussis((n) => n + Number(gagne)); setScene("2020"); window.scrollTo(0, 0); };
  const rejouer = () => { setReussis(0); setScene("2008"); window.scrollTo(0, 0); };
  return <Manche key={scene} scene={scene} reussis={reussis} suivante={suivante} rejouer={rejouer} />;
}

function Manche({ scene, reussis, suivante, rejouer }: { scene: Scene; reussis: number; suivante: (g: boolean) => void; rejouer: () => void }) {
  const { valeur: mois, erreur } = useLecture<Mois[]>(`/api/suivi/${scene}`);
  const { valeur: alertes, erreur: erreur2 } = useLecture<Alertes>(`/api/alertes/${scene}`);
  const [visibles, setVisibles] = useState(1);
  const [suite, setSuite] = useState<Suite | null>(null);
  const [panne, setPanne] = useState(false);
  const arret = mois && alertes ? mois.findIndex((m) => m.mois === alertes.principale) + 1 : 0;
  const but = suite && mois ? mois.length : arret;

  useEffect(() => {
    if (!but || visibles >= but) return;
    if (douceur()) { setVisibles(but); return; }
    const m = setTimeout(() => setVisibles((v) => v + 1), suite ? 45 : 190);
    return () => clearTimeout(m);
  }, [visibles, but, suite]);

  if (erreur || erreur2) return <p className="avis">Les données ne répondent pas. Rechargez la page dans quelques secondes.</p>;
  const sonne = arret > 0 && visibles >= arret;
  const fini = suite !== null && visibles >= but;
  const choisir = (c: Choix) => {
    setPanne(false);
    lire<Suite>(`/api/decision/${scene}/${c}`).then(setSuite, () => setPanne(true));
  };
  const date = mois ? enMots(mois[Math.min(visibles, mois.length) - 1].mois) : "";
  const t = TEXTES[scene];

  return (
    <div className={`salle${sonne ? " sonne" : ""}`}>
      <header>
        <div className="lampe-boite" aria-hidden="true"><i /></div>
        <div>
          <p className="date" aria-live="off">{date}&nbsp;</p>
          <h1>{suite ? (suite.choix === "garder" ? "Vous gardez le modèle." : "Vous prenez le remplaçant.") : sonne ? "L'alarme sonne. Que faites-vous\u00a0?" : scene === "2008" ? "Vous surveillez les pertes d'une banque." : "Dix ans plus tard, vous êtes de retour."}</h1>
        </div>
      </header>
      {mois && alertes ? <Courbe mois={mois} visibles={visibles} alarme={alertes.principale} vague={alertes.pertes_la} /> : <div className="courbe attente">Chargement des prêts…</div>}

      {!suite && (
        <div className="decision" aria-live="polite">
          <p>{sonne ? t.contexte : "Un modèle annonce les pertes à venir. Vous regardez s'il dit vrai."}</p>
          <div className="boutons">
            <button type="button" disabled={!sonne} onClick={() => choisir("garder")}>Garder le modèle</button>
            <button type="button" disabled={!sonne} onClick={() => choisir("remplacer")}>Prendre le remplaçant</button>
          </div>
          {panne && <p role="alert">Votre choix n'est pas passé. Réessayez.</p>}
        </div>
      )}

      {suite && (
        <div className="bilan" aria-live="polite">
          <h2>{suite.plus_proche ? "Vous avez choisi le modèle le plus proche de la réalité." : "L'autre modèle était plus proche de la réalité."}</h2>
          <p>Sur 1&nbsp;000 prêts versés l'année suivante&nbsp;:</p>
          <Barres suite={suite} />
          <p>{t.suite}</p>
          {fini && <>
            <p className="lecon">{t.lecon}</p>
            {scene === "2008"
              ? <button className="principal" type="button" onClick={() => suivante(suite.plus_proche)}>Passer à la deuxième alarme</button>
              : <div className="fin">
                  <p><b>Le modèle le plus proche, {reussis + Number(suite.plus_proche)} fois sur 2.</b> Une alarme ne dit pas quoi faire. Elle dit qu'une personne doit regarder.</p>
                  <a className="principal" href="#/preuves">Voir les preuves</a>
                  <button type="button" onClick={rejouer}>Rejouer</button>
                </div>}
          </>}
        </div>
      )}
      <p className="note">Prêts réels de la SBA, l'agence américaine qui garantit des prêts aux petites entreprises{mois && alertes ? `. Chaque point compte les pertes des 3 derniers mois, sur les prêts que le modèle n'avait jamais vus` : ""}. Votre choix n'est pas enregistré.</p>
    </div>
  );
}

function Barres({ suite }: { suite: Suite }) {
  const garde = suite.choix === "garder";
  const lignes = [
    { nom: "Perdus en réalité", v: suite.reel, c: "b-reel" },
    { nom: garde ? "Prévus par votre choix, l'ancien" : "Prévus par votre choix, le remplaçant", v: suite.prevu, c: "b-choix" },
    { nom: garde ? "Prévus par le remplaçant" : "Prévus par l'ancien", v: suite.prevu_autre, c: "b-autre" },
  ];
  const max = Math.max(...lignes.map((l) => l.v));
  return (
    <dl className="barres">
      {lignes.map((l) => (
        <div key={l.nom}><dt>{l.nom}</dt><dd><i className={l.c} style={{ width: `${(82 * l.v) / max}%` }} /><b>{nombre(surMille(l.v))}</b></dd></div>
      ))}
    </dl>
  );
}

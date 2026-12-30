import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Jeu } from "./Jeu";
import { Preuves } from "./Preuves";
import { Systeme } from "./Systeme";
import "./style.css";

const PAGES = { "#/": ["Le jeu", Jeu], "#/preuves": ["Les preuves", Preuves], "#/systeme": ["Le système", Systeme] } as const;

function Application() {
  const [adresse, setAdresse] = useState(window.location.hash);
  useEffect(() => {
    const changer = () => { setAdresse(window.location.hash); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", changer);
    return () => window.removeEventListener("hashchange", changer);
  }, []);
  const active = adresse in PAGES ? (adresse as keyof typeof PAGES) : "#/";
  const Page = PAGES[active][1];
  return (
    <>
      <nav>
        <a className="marque" href="#/">Avant la perte</a>
        <div>{Object.entries(PAGES).map(([lien, [nom]]) => <a key={lien} href={lien} aria-current={lien === active ? "page" : undefined}>{nom}</a>)}</div>
      </nav>
      <main><Page /></main>
      <footer><p>Prêts publiés par la <a href="https://data.sba.gov/dataset/7-a-504-foia">U.S. Small Business Administration</a>. Projet indépendant, sans lien avec cette agence. Réalisé par <a href="https://www.youssouphamarega.com">Youssoupha Marega</a>.</p></footer>
    </>
  );
}

createRoot(document.getElementById("racine")!).render(<StrictMode><Application /></StrictMode>);

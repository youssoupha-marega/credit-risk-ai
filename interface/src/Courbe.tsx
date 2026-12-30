import { useEffect, useState } from "react";
import { enMots, nombre, type Mois } from "./api";

const D = 14, HAUT = 18, BAS = 34, G = 50, H = 270;

function useEtroit() {
  const [etroit, setEtroit] = useState(() => window.innerWidth < 700);
  useEffect(() => {
    const changer = () => setEtroit(window.innerWidth < 700);
    window.addEventListener("resize", changer);
    return () => window.removeEventListener("resize", changer);
  }, []);
  return etroit;
}

export function Courbe({ mois, visibles, alarme, vague }: { mois: Mois[]; visibles: number; alarme: string; vague: string | null }) {
  const [vise, setVise] = useState<number | null>(null);
  const L = useEtroit() ? 390 : 760;
  const vus = mois.slice(0, visibles);
  const max = Math.max(...mois.slice(0, Math.max(visibles, 12)).flatMap((m) => [m.pertes, m.attendues])) * 1.12;
  const x = (i: number) => G + (i / (mois.length - 1)) * (L - G - D);
  const y = (v: number) => HAUT + (1 - v / max) * (H - HAUT - BAS);
  const trace = (cle: "pertes" | "attendues") => vus.map((m, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(m[cle]).toFixed(1)}`).join("");
  const pas = [1, 2, 5].flatMap((k) => [10, 100, 1000].map((p) => k * p)).sort((a, b) => a - b).find((p) => max / p <= 4.5) ?? 1000;
  const iAlarme = mois.findIndex((m) => m.mois === alarme);
  const iVague = vague ? mois.findIndex((m) => m.mois === vague) : -1;
  const lu = vise !== null && vise < visibles ? vise : visibles - 1;

  const viser = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    const i = Math.round((((e.clientX - r.left) / r.width) * L - G) / ((L - G - D) / (mois.length - 1)));
    setVise(Math.max(0, Math.min(visibles - 1, i)));
  };

  return (
    <figure className="courbe">
      <figcaption>
        <span><i className="t-reel" />Pertes réelles</span>
        <span><i className="t-attendu" />Pertes attendues par le modèle</span>
      </figcaption>
      <svg viewBox={`0 0 ${L} ${H}`} role="img" aria-label="Pertes réelles et pertes attendues, sur trois mois" onPointerMove={viser} onPointerLeave={() => setVise(null)}>
        {Array.from({ length: Math.floor(max / pas) + 1 }, (_, k) => k * pas).map((v) => (
          <g key={v}><line className="grille" x1={G} x2={L - D} y1={y(v)} y2={y(v)} /><text x={G - 8} y={y(v) + 5} textAnchor="end">{nombre(v)}</text></g>
        ))}
        {mois.map((m, i) => m.mois.endsWith("-01") && (mois.length < 70 || Number(m.mois.slice(0, 4)) % (L < 500 ? 4 : 2) === (L < 500 ? 3 : 1)) && (
          <text key={m.mois} x={x(i)} y={H - 10} textAnchor="start">{m.mois.slice(0, 4)}</text>
        ))}
        {visibles > iAlarme && <><line className="repere" x1={x(iAlarme)} x2={x(iAlarme)} y1={HAUT} y2={H - BAS} /><circle className="lampe" cx={x(iAlarme)} cy={y(mois[iAlarme].pertes)} r="8" /></>}
        {iVague >= 0 && visibles > iVague && <><line className="repere" x1={x(iVague)} x2={x(iVague)} y1={HAUT} y2={H - BAS} /><text className="fort" x={x(iVague) - 8} y={HAUT + 12} textAnchor="end">Les pertes sont là</text></>}
        <path className="attendu" d={trace("attendues")} />
        <path className="reel" d={trace("pertes")} />
        {lu >= 0 && <><circle className="point" cx={x(lu)} cy={y(mois[lu].pertes)} r="5" /><circle className="point p-attendu" cx={x(lu)} cy={y(mois[lu].attendues)} r="5" /></>}
      </svg>
      {lu >= 0 && <p className="lu"><b>{enMots(mois[lu].mois)}</b> {nombre(mois[lu].pertes)} pertes en 3 mois, {nombre(mois[lu].attendues)} attendues</p>}
    </figure>
  );
}

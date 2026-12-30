import { useEffect, useState } from "react";

export type Scene = "2008" | "2020";
export type Choix = "garder" | "remplacer";
export type Mois = { mois: string; pertes: number; attendues: number; rapport: number; taux: number; ecart_score: number };
export type Suite = { choix: Choix; reel: number; prevu: number; prevu_autre: number; prets: number; plus_proche: boolean };
export type Mesure = { prevu: number; ecart: number; erreur: number; tri: number };
export type Periode = {
  debut: string;
  fin: string;
  alertes: Record<"niveau" | "hausse" | "simple" | "ecart", string | null>;
  principale: string;
  pertes_la: string | null;
  cohortes: { annee: number; prets: number; prevu: number; reel_36: number; reel_60: number | null }[];
  remplacant: { reel: number; prets: number; depuis: string; mesures: Record<"ancien" | "remplacant" | "regle", Mesure> };
};
export type Preuves = Record<Scene, Periode> & { explications: Record<Scene, Record<"ancien" | "remplacant", Record<string, number>>> };

export async function lire<T>(adresse: string): Promise<T> {
  const r = await fetch(adresse);
  if (!r.ok) throw new Error(String(r.status));
  return r.json();
}

export function useLecture<T>(adresse: string) {
  const [etat, setEtat] = useState<{ adresse?: string; valeur?: T; erreur?: boolean }>({});
  useEffect(() => {
    let actif = true;
    lire<T>(adresse).then((valeur) => actif && setEtat({ adresse, valeur }), () => actif && setEtat({ adresse, erreur: true }));
    return () => { actif = false; };
  }, [adresse]);
  return etat.adresse === adresse ? etat : {};
}

const MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];
export const enMots = (m: string) => `${MOIS[Number(m.slice(5)) - 1]} ${m.slice(0, 4)}`;
export const nombre = (n: number) => Math.round(n).toLocaleString("fr-CA");
export const pourcent = (n: number, d = 1) => `${(100 * n).toLocaleString("fr-CA", { minimumFractionDigits: d, maximumFractionDigits: d })}\u00a0%`;
export const surMille = (n: number) => Math.round(1000 * n);

import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { surMille } from "./api";
import { Jeu } from "./Jeu";

const ligne = (mois: string, pertes: number) => ({ mois, pertes, attendues: 100, rapport: pertes / 100, taux: 0.01, ecart_score: 0.1 });

beforeEach(() => {
  window.matchMedia = vi.fn().mockReturnValue({ matches: true });
  window.scrollTo = vi.fn();
  vi.stubGlobal("fetch", vi.fn(async (adresse: string) => ({
    ok: true,
    json: async () => {
      if (adresse.includes("suivi")) return [ligne("2005-01", 50), ligne("2005-02", 150), ligne("2005-03", 300)];
      if (adresse.includes("alertes")) return { principale: "2005-02", pertes_la: "2005-03" };
      const garder = adresse.endsWith("garder");
      return { choix: garder ? "garder" : "remplacer", reel: 0.09, prevu: garder ? 0.063 : 0.045, prevu_autre: garder ? 0.045 : 0.063, prets: 10, plus_proche: garder };
    },
  })));
});

test("l'alarme sonne, on choisit, puis on voit la suite", async () => {
  render(<Jeu />);
  await screen.findByText(/L'alarme sonne/);
  expect(screen.queryByText("Les pertes sont là")).toBeNull();
  fireEvent.click(screen.getByText("Garder le modèle"));
  await screen.findByText("Vous avez choisi le modèle le plus proche de la réalité.");
  expect(await screen.findByText("Les pertes sont là")).toBeTruthy();
  expect(screen.getByText("90")).toBeTruthy();
  fireEvent.click(await screen.findByText("Passer à la deuxième alarme"));
  await screen.findByText(/appris pendant la crise/);
});

test("un mauvais choix est dit clairement", async () => {
  render(<Jeu />);
  await screen.findByText(/L'alarme sonne/);
  fireEvent.click(screen.getByText("Prendre le remplaçant"));
  await screen.findByText("L'autre modèle était plus proche de la réalité.");
});

test("les parts sont dites sur 1 000 prêts", () => expect(surMille(0.0898)).toBe(90));

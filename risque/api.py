"""API et page web d'« Avant la perte ». Elle lit des résultats déjà calculés : aucun prêt n'est servi."""

import json
from functools import cache
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from risque.protection import proteger

RACINE = Path(__file__).parent.parent
Scene = Literal["2008", "2020"]
Choix = Literal["garder", "remplacer"]


class Mois(BaseModel):
    mois: str
    pertes: int = Field(description="Pertes des 3 derniers mois, pour les prêts que le modèle n'a jamais vus")
    attendues: float = Field(description="Pertes que le modèle attendait sur ces 3 mois")
    rapport: float = Field(description="Pertes divisées par pertes attendues")
    taux: float = Field(description="Pertes des 3 derniers mois divisées par les prêts de 36 mois ou moins")
    ecart_score: float = Field(description="Écart (PSI) entre les nouveaux prêts et ceux que le modèle connaît")


class Suite(BaseModel):
    choix: Choix
    reel: float = Field(description="Part des prêts perdus dans les 36 mois, pour les 12 mois suivants")
    prevu: float = Field(description="Ce que le modèle choisi prévoyait")
    prevu_autre: float = Field(description="Ce que l'autre modèle prévoyait")
    prets: int
    plus_proche: bool = Field(description="Le modèle choisi est-il le plus proche de la réalité ?")


@cache
def lire(nom: str) -> dict:
    return json.loads((RACINE / "resultats" / f"{nom}.json").read_text(encoding="utf-8"))


app = FastAPI(
    title="Avant la perte",
    version="1.0.0",
    description=(
        "Un modèle de risque surveillé mois par mois, sur 1,7 million de prêts publics américains. "
        "L'outil ne refuse et n'accepte jamais un prêt."
    ),
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
proteger(app)


@app.get("/api/suivi/{scene}", tags=["Surveillance"], summary="Le suivi, mois par mois")
def suivi(scene: Scene) -> list[Mois]:
    return lire(scene)["suivi"]


@app.get("/api/alertes/{scene}", tags=["Surveillance"], summary="Quand chaque alerte a sonné")
def alertes(scene: Scene) -> dict:
    r = lire(scene)
    return {
        k: r[k] for k in ("debut", "fin", "alertes", "principale", "pertes_la", "avance", "avance_simple", "normal")
    }


@app.get("/api/decision/{scene}/{choix}", tags=["Décision"], summary="Ce qui arrive après votre choix")
def decision(scene: Scene, choix: Choix) -> Suite:
    """Rien n'est enregistré."""
    r = lire(scene)["remplacant"]
    a, b = r["mesures"]["ancien"]["prevu"], r["mesures"]["remplacant"]["prevu"]
    prevu, autre = (a, b) if choix == "garder" else (b, a)
    return Suite(
        choix=choix,
        reel=r["reel"],
        prevu=prevu,
        prevu_autre=autre,
        prets=r["prets"],
        plus_proche=abs(prevu - r["reel"]) < abs(autre - r["reel"]),
    )


@app.get("/api/preuves", tags=["Preuves"], summary="Tous les chiffres du test")
def preuves() -> dict:
    r = {s: {k: v for k, v in lire(s).items() if k != "suivi"} for s in ("2008", "2020")}
    return {**r, "explications": lire("explications")}


@app.get("/api/sante", tags=["Service"], summary="État du service")
def sante() -> dict[str, str]:
    return {"statut": "ok"}


for chemin, dossier in (("/guide", RACINE / "site"), ("/", RACINE / "interface" / "dist")):
    if dossier.exists():
        app.mount(chemin, StaticFiles(directory=dossier, html=True), name=dossier.name)

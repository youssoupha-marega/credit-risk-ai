import pytest
from fastapi.testclient import TestClient

from risque.api import app

client = TestClient(app)


@pytest.mark.parametrize("scene,debut,fin", [("2008", "2005-01", "2009-12"), ("2020", "2015-01", "2023-09")])
def test_le_suivi_couvre_tout_le_test(scene, debut, fin):
    s = client.get(f"/api/suivi/{scene}").json()
    assert (s[0]["mois"], s[-1]["mois"]) == (debut, fin)


def test_les_deux_choix_se_repondent():
    for scene in ("2008", "2020"):
        g, r = (client.get(f"/api/decision/{scene}/{c}").json() for c in ("garder", "remplacer"))
        assert g["prevu"] == r["prevu_autre"] and g["plus_proche"] != r["plus_proche"]


def test_les_chiffres_publies():
    """Si un calcul change ces chiffres, les textes du site doivent changer aussi."""
    a = client.get("/api/alertes/2008").json()
    assert (a["principale"], a["alertes"]["simple"], a["pertes_la"], a["avance"]) == (
        "2005-10",
        "2005-10",
        "2008-02",
        28,
    )
    b = client.get("/api/alertes/2020").json()
    assert (b["principale"], b["alertes"]["simple"], b["pertes_la"]) == ("2016-07", None, None)


def test_une_scene_inconnue_est_refusee():
    assert client.get("/api/suivi/1929").status_code == 422
    assert client.get("/api/sante").json() == {"statut": "ok"}

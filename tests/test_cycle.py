import pytest

from risque import cycle
from risque.modele import charger, entrainer, mois
from risque.surveiller import alerte_hausse, psi, suivre


def test_l_ecart_est_nul_entre_deux_groupes_pareils():
    p = charger()
    assert psi(p.montant, p.montant, False) == pytest.approx(0)
    assert psi(p.secteur, p.secteur, True) == pytest.approx(0)
    assert psi(p.montant, p.montant * 3, False) > 0.25


def test_le_suivi_ne_lit_pas_le_futur():
    p, t = charger(), mois("2005-01")
    m, g = entrainer(p, t)
    tout = suivre(p, m, g, t, t, t + 5)
    passe = p[p.versement_m <= t + 5].copy()
    passe.loc[passe.perte_m > t + 5, ["perte_m", "mois_avant_perte"]] = float("nan")
    assert suivre(passe, m, g, t, t, t + 5).equals(tout)


def test_cycle_complet(faux):
    assert cycle.demarrer("2005-01")["version"] == 1
    calme = cycle.controler("2005-04")
    assert not calme["alarme"], calme
    sonne = [m for m in ("2005-08", "2005-09", "2005-10", "2005-11", "2005-12") if cycle.controler(m)["alarme"]]
    assert sonne[0] == "2005-08" and len(sonne) == 5, f"L'alarme doit sonner puis continuer : {sonne}"

    r = cycle.remplacer(sonne[0])
    assert r["version"] == 2 and r["prevu_remplacant"] > r["prevu_ancien"]
    assert cycle.lire("en_service")[3] == 1, "Le remplaçant ne se met jamais en service tout seul"
    with pytest.raises(ValueError):
        cycle.decider("remplacer", "Awa", " ")
    cycle.decider("remplacer", "Awa", "Les pertes montent pour de vrai")
    assert cycle.lire("en_service")[3] == 2
    v = cycle.preparer().get_model_version(cycle.NOM, "2")
    assert (v.tags["decision"], v.tags["par"]) == ("remplacer", "Awa")

    page = cycle.rapport_ecart(sonne[0])
    assert (faux / "rapports").exists() and open(page, encoding="utf-8").read(200)


def test_la_hausse_demande_deux_mois():
    p, t = charger(), mois("2005-01")
    m, g = entrainer(p, t)
    s = suivre(p, m, g, t, t - 20, t + 3)
    s.loc[s.index[-1], ["rapport", "pertes"]] = [9.0, 9999]
    assert alerte_hausse(s.tail(17), 1.4) is None

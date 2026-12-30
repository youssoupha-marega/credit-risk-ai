import duckdb

from risque.modele import charger, courbe, mois, murs, nom, regle_simple, resultat


def test_aucun_nom_ni_adresse_ne_passe(faux):
    with duckdb.connect(str(faux / "prets.duckdb"), read_only=True) as c:
        texte = str(c.execute("select * from prets").fetchmany(2000))
        assert "INVENTEE" not in texte and "Inventée" not in texte
        colonnes = {x[0].lower() for x in c.execute("describe prets").fetchall()}
        assert not colonnes & {"terminmonths", "loanstatus", "borrname", "statut", "duree"}


def test_les_prets_annules_sont_exclus():
    p = charger()
    assert len(p) == 12 * 12 * 349


def test_le_modele_n_apprend_que_du_passe():
    p, t = charger(), mois("2005-01")
    assert nom(t) == "2005-01"
    assert murs(p, t).versement_m.max() < t - 36
    g = courbe(murs(p, t))
    assert g[-1] == 1 and (g[1:] >= g[:-1]).all()


def test_la_regle_simple_connait_les_secteurs():
    p, t = charger(), mois("2005-01")
    v = p[p.versement_m == t]
    q = regle_simple(p, t)(v)
    assert q[v.secteur == "72"].mean() > q[v.secteur == "54"].mean()
    assert 0 < q.min() and q.max() < 1 and resultat(v).isin([0, 1]).all()

from regles import *

CMD = pd.DataFrame(dict(promise=[10., 10, 10, 10], confirmee=[10., 20, 10, 10], premier=[9., 15, 12, 5],
                        dernier=[9., 15, 12, 40], pieces=[1., 3, 4, 2], annulee=[False] * 4, sav=[False, False, True, False]))
R0 = REGLES[0]


def t(**k): return round(100 * taux(CMD, {**R0, **k}, 1)[0], 1)


def test_chaque_choix_a_la_main():
    assert t() == 66.7 and t(date=1) == 100.0 and t(unite=1) == 50.0 and t(sav=1) == 50.0 and t(livraison=1) == 33.3


def test_annulee():
    c = CMD.copy(); c.loc[0, "annulee"] = True
    assert taux(c, R0, 1)[0] == 0.5 and round(taux(c, {**R0, "annulees": 1}, 1)[0], 3) == 0.333


def test_parts_font_l_ecart():
    c = atelier(5); a, b = REGLES[0], REGLES[45]
    assert abs(sum(explique(c, a, b, 3).values()) - 100 * (taux(c, b)[3] - taux(c, a)[3])) < 1e-9


def test_regle_inconnue_dit_non():
    assert retrouve(atelier(1), [1.0] * 12) == ([], 12)


def test_retrouve():
    c = atelier(2); a = np.round(100 * taux(c, REGLES[37])); a[4] += 3
    assert retrouve(c, a)[0] == [REGLES[37]]

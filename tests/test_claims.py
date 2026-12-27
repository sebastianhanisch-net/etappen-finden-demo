"""Die Zahlen der README gegen etf_daten.json; ein Teil der Fahrten wird neu gerechnet."""

import numpy as np

import etf_evaluation as ev
import etf_kern as k
import etf_messung as M

STELLEN = (2000, 5000, 10000, 40000)


def test_readme_table(daten):
    wege = [ev.an_stelle(daten, "wege", t) for t in STELLEN]
    besuche = [ev.an_stelle(daten, "besuche", t) for t in STELLEN]
    assert [round(100 * w["quote"]) for w in wege] == [45, 86, 98, 100]
    assert [(round(w["gewaehlt"], 1), round(w["abseits"], 1)) for w in wege] == [(6.4, 1.2), (7.6, 0.4), (8.0, 0.1), (8.0, 0.0)]
    assert [round(100 * b["quote"]) for b in besuche] == [1, 0, 0, 0]
    assert [(round(b["gewaehlt"], 1), round(b["abseits"], 1)) for b in besuche] == [(15.5, 14.3), (14.8, 13.9), (13.2, 12.6), (8.9, 8.8)]
    assert all(q == 0 for q in daten["kurve"]["besuche8"]["quote"])
    assert all(q == 0 for q in daten["kurve"]["wege"]["torfeld"])


def test_readme_layouts(daten):
    v = daten["voll"]
    assert len(v["felder"]) == 8 and v["je_tor"] == [2, 2, 2, 2] and v["torfeld_gewaehlt"] is False
    fest = daten["grundrisse"]["fest"]
    assert len(fest) == 7 and all(r["gefunden"] == 4 for r in fest.values())
    assert sorted(r["abseits"] for r in fest.values()) == [0, 0, 0, 0, 0, 4, 4]
    z = daten["grundrisse"]["zufall"]
    assert (z["anzahl"], z["alle_vier"], round(z["gewaehlt"], 1), round(z["abseits"], 1)) == (30, 29, 7.3, 0.6)
    gross = daten["grundrisse"]["zufall_gross"]
    assert (gross["anzahl"], gross["alle_vier"]) == (1000, 890)


def test_readme_learning_with_the_found_cells(daten):
    assert round(100 * ev.lern_mittel(daten, "gefunden", 2000)) == 50 and round(100 * ev.lern_mittel(daten, "einzel", 2000)) == 1
    assert round(100 * ev.lern_mittel(daten, "gefunden", 20000)) == 52 and round(100 * ev.lern_mittel(daten, "einzel", 20000)) == 82


def test_readme_spread_over_the_goals(daten):
    werte = [daten["lernen"]["gefunden|%s" % z]["bei20000"] for z in ev.ZIELE]
    assert round(100 * min(werte)) == 9 and round(100 * max(werte)) == 88


def test_readme_share_without_any_learning(welt):
    nb = [welt.nachbarn(s) for s in range(welt.S)]
    felder, _ = M.auswahl(welt, "wege", np.ones(welt.S), nb)
    A = k.aktionen(welt)
    opt = A + k.teilziel_optionen(welt, [int(s) for s in felder])
    anteile = []
    for ziel in ((7, 9), (9, 9), (2, 9), (9, 3)):
        z = welt.s(ziel)
        R, F = k.modell(welt, A, z)
        vopt = float(k.wert_iteration(R, F, A.init, z)[0][welt.s(k.START)])
        R, F = k.modell(welt, opt, z)
        gew = opt.init.T.astype(float)
        gew /= gew.sum(1, keepdims=True)
        anteile.append(float(k.wert_gemischt(R, F, gew, z)[welt.s(k.START)]) / vopt)
    assert round(100 * min(anteile)) == 3 and round(100 * max(anteile)) == 34


def test_stored_shares_can_be_recomputed(daten, welt):
    """Alle 100 Fahrten bei 2 000 Schritten neu."""
    davor, danach = M.schritte_folgen(welt, np.arange(M.LAEUFE), 2000)
    treffer, zahl = [], []
    for i in range(M.LAEUFE):
        besuche, nb = M.netz(welt, davor[i], danach[i])
        gewaehlt, _ = M.auswahl(welt, "wege", besuche, nb)
        treffer.append(M.bilanz(welt, gewaehlt)[0] == 4)
        zahl.append(len(gewaehlt))
    w = ev.an_stelle(daten, "wege", 2000)
    assert abs(np.mean(treffer) - w["quote"]) < 1e-3 and abs(np.mean(zahl) - w["gewaehlt"]) < 1e-2


def test_readme_open_hall_picks_the_middle():
    n = 11
    layout = tuple("".join(" " if 1 <= r <= n and 1 <= c <= n else "w" for c in range(n + 2)) for r in range(n + 2))
    w = k.Welt(layout)
    gewaehlt, _ = M.auswahl(w, "wege", np.ones(w.S), [w.nachbarn(s) for s in range(w.S)])
    assert [w.zellen[s] for s in gewaehlt] == [(6, 6)]

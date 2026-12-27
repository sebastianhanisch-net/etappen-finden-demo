"""Randfälle: kurze Fahrt, Formatierung, Permalink."""

import etf_evaluation as ev
import etf_kern as k
import etf_messung as M
import etf_presets as P


def test_very_short_walk_still_selects_from_visited_cells_only(welt):
    davor, danach = M.schritte_folgen(welt, 0, 3)
    besuche, nb = M.netz(welt, davor[0], danach[0])
    for kennzahl in M.KENNZAHLEN:
        gewaehlt, werte = M.auswahl(welt, kennzahl, besuche, nb)
        assert all(besuche[s] > 0 for s in gewaehlt)


def test_every_seed_of_the_slider_runs(welt):
    for seed in (0, 99):
        davor, danach = M.schritte_folgen(welt, seed, 500)
        assert davor.shape == (1, 500)


def test_number_formats():
    assert ev.zahl(40000) == "40\u00a0000" and ev.prozent(0.0) == "0\u00a0%" and ev.komma(6.4) == "6,4"


def test_settings_accept_only_listed_values():
    for spec in P.SETTING_SPECS.values():
        assert spec.default in spec.wahl and spec.lo == spec.wahl[0] and spec.hi == spec.wahl[-1]
    assert P.SETTING_SPECS["seed_wahl"].lo == 0 and P.SETTING_SPECS["seed_wahl"].hi == 99

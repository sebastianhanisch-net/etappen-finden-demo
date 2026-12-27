"""Presets: vollständig, gültig, Standard = erstes Preset, und jedes zeigt an der gezeigten Fahrt, was sein Name verspricht."""

import etf_constants as C
import etf_evaluation as ev
import etf_messung as M
import etf_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        for key, state_key in P.PRESET_KEYS.items():
            assert preset[key] in P.SETTING_SPECS[state_key].wahl, (name, key)


def test_first_preset_is_the_default():
    erstes = next(iter(C.PRESETS.values()))
    assert (erstes["kennzahl"], erstes["schritte"], erstes["seed"]) == (C.DEFAULT_KENNZAHL, C.DEFAULT_SCHRITTE, C.DEFAULT_SEED)


def _lauf(welt, preset):
    davor, danach = M.schritte_folgen(welt, preset["seed"], preset["schritte"])
    besuche, nb = M.netz(welt, davor[0], danach[0])
    gewaehlt, _ = M.auswahl(welt, preset["kennzahl"], besuche, nb)
    gefunden, abseits = M.bilanz(welt, gewaehlt)
    return gefunden, len(gewaehlt), abseits


def test_long_walk_finds_all_doors_and_visits_mislead(welt, daten):
    lang = _lauf(welt, C.PRESETS["Lang erkundet"])
    assert ev.verdict_lauf(*lang, 10000)[0] == "success", lang
    irre = _lauf(welt, C.PRESETS["Besuche führen in die Irre"])
    assert ev.verdict_lauf(*irre, 10000)[0] == "warning", irre


def test_short_walk_preset_is_not_yet_clean(welt):
    """Kurz erkundet soll noch nicht so gut sein wie lang erkundet."""
    kurz = _lauf(welt, C.PRESETS["Kurz erkundet"])
    assert ev.verdict_lauf(*kurz, 2000)[0] != "success", kurz

"""Verdikte an von Hand gesetzten Werten."""

import etf_evaluation as ev

NB = "\u00a0"


def test_verdict_of_one_walk():
    art, text = ev.verdict_lauf(4, 8, 0, 10000)
    assert art == "success" and "4 von 4" in text and "kein gewähltes Feld" in text and f"10{NB}000" in text
    art, text = ev.verdict_lauf(4, 9, 1, 5000)
    assert art == "info" and "eines der 9" in text
    art, text = ev.verdict_lauf(3, 7, 2, 2000)
    assert art == "warning" and "3 von 4" in text and "2 der 7" in text


def test_verdict_over_hundred_walks():
    daten = {"meta": {"stellen": [500, 2000], "laeufe": 100},
             "kurve": {"wege": {"quote": [0.2, 0.96], "gewaehlt": [5.0, 7.5], "abseits": [1.0, 0.2]},
                       "besuche": {"quote": [0.01, 0.6], "gewaehlt": [20.0, 13.2], "abseits": [9.0, 8.0]}}}
    art, text = ev.verdict_hundert(daten, "wege", 2000)
    assert art == "success" and "Weg-Zählung" in text and f"96{NB}%" in text and "7,5" in text and "0,2" in text
    assert ev.verdict_hundert(daten, "wege", 500)[0] == "warning"
    art, text = ev.verdict_hundert(daten, "besuche", 2000)
    assert art == "info" and "Besuchszählung" in text

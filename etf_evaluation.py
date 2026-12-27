"""Gespeicherte Messwerte lesen, Verdikte als reine Funktionen (Art, Text)."""

import json
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "etf_daten.json"
ZIELE = ("7,9", "9,9", "2,9", "9,3")


def lade_daten():
    return json.loads(DATEI.read_text(encoding="utf-8"))


def prozent(x):
    return "%d\u00a0%%" % round(100 * x)


def zahl(t):
    return f"{int(round(t)):,}".replace(",", "\u00a0")


def komma(x, stellen=1):
    return f"{x:.{stellen}f}".replace(".", ",")


def an_stelle(daten, variante, t):
    """Werte der 100 Läufe nach t Schritten."""
    i = daten["meta"]["stellen"].index(t)
    return {name: werte[i] for name, werte in daten["kurve"][variante].items()}


def verdict_lauf(gefunden, gewaehlt, abseits, t):
    """Verdikt für die gezeigte Fahrt."""
    rest = "kein gewähltes Feld liegt abseits" if abseits == 0 else (f"{abseits} der {gewaehlt} gewählten Felder liegen abseits" if abseits > 1
                                                                      else f"eines der {gewaehlt} gewählten Felder liegt abseits")
    text = f"In dieser Fahrt von {zahl(t)} Schritten: an **{gefunden} von 4 Toren** ein gewähltes Feld, {rest}."
    if gefunden == 4 and abseits == 0:
        return "success", text
    if gefunden == 4:
        return "info", text
    return "warning", text


def verdict_hundert(daten, variante, t):
    w = an_stelle(daten, variante, t)
    name = "die Weg-Zählung" if variante == "wege" else "die Besuchszählung"
    art = "success" if w["quote"] >= 0.95 else "warning" if w["quote"] < 0.5 else "info"
    return art, (f"Über {daten['meta']['laeufe']} Fahrten von {zahl(t)} Schritten findet {name} **alle vier Tore in {prozent(w['quote'])}** der Fälle "
                 f"und wählt im Mittel {komma(w['gewaehlt'])} Felder, davon {komma(w['abseits'])} abseits der Tore.")


def lern_mittel(daten, name, schritte):
    return sum(daten["lernen"]["%s|%s" % (name, z)]["bei%d" % schritte] for z in ZIELE) / len(ZIELE)

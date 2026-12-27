"""Ziellose Fahrten, die Kennzahlen je Feld und die Auswahl der Teilziele.

Genutzt von der App (eine Fahrt, live), von tools/etf_erzeugen.py (100 Läufe, schreibt etf_daten.json) und von den Tests.
Regel nach Şimşek und Barto (2008): Teilziele sind alle Felder, deren Zwischenzentralität keiner ihrer Nachbarn übertrifft. Die Zwischenzentralität
wird auf dem Netz der selbst befahrenen Verbindungen gerechnet. Gegenprobe: dieselbe Regel mit der Zahl der Besuche je Feld."""

import numpy as np

import etf_kern as k
import etf_rng as rng

FAHRT = 200                 # Schritte je Fahrt, dann zurück zum Start
FAHRT_SEED = 5
LAEUFE = 100
STELLEN = (500, 1000, 2000, 5000, 10000, 20000, 40000)
KENNZAHLEN = ("wege", "besuche")


def schritte_folgen(w, laeufe, schritte, seed=FAHRT_SEED):
    """Fahrten je Lauf: Feld nach jedem Schritt, Form (Läufe, Schritte), und das Feld davor. Lauf = Zufalls-Seed der App."""
    lauf = np.atleast_1d(np.asarray(laeufe))
    N = len(lauf)
    t = np.arange(schritte)
    a = rng.ganzzahl(seed, k.ST_WALK, lauf[:, None], 2 * t[None, :], 4)
    u = rng.uniform(seed, k.ST_WALK, lauf[:, None], 2 * t[None, :] + 1)
    d = np.where(u < w.p, (a + 1 + np.minimum(2, (3 * u / w.p).astype(int))) % 4, a)
    davor, danach = np.zeros((N, schritte), np.int16), np.zeros((N, schritte), np.int16)
    s0 = w.s(k.START)
    s = np.full(N, s0)
    for i in range(schritte):
        if i % FAHRT == 0:
            s = np.full(N, s0)
        davor[:, i] = s
        s = w.nach[s, d[:, i]]
        danach[:, i] = s
    return davor, danach


def netz(w, davor, danach):
    """Aus den Schritten eines Laufs: Besuche je Feld und die befahrenen Verbindungen (Nachbarliste)."""
    besuche = np.bincount(danach, minlength=w.S).astype(float)
    kanten = np.zeros((w.S, w.S), bool)
    kanten[davor, danach] = True
    kanten |= kanten.T
    np.fill_diagonal(kanten, False)
    return besuche, [[int(y) for y in np.flatnonzero(kanten[x])] for x in range(w.S)]


def auswahl(w, kennzahl, besuche, nachbarn, anzahl=None):
    """(gewählte Felder, Werte je Feld). Nur befahrene Felder zählen."""
    gesehen = [int(x) for x in np.flatnonzero(besuche > 0)]
    if kennzahl == "wege":
        werte = k.zwischenzentralitaet(w.S, nachbarn)
        gewaehlt = k.lokale_maxima(werte, nachbarn, anzahl, gesehen)
    elif kennzahl == "besuche":
        werte = besuche
        gewaehlt = k.lokale_maxima(werte, [w.nachbarn(s) for s in range(w.S)], anzahl, gesehen)
    else:
        raise ValueError(kennzahl)
    return [int(x) for x in gewaehlt], werte


def naehe(w, tuer):
    """Torfeld und seine Nachbarfelder."""
    s = w.s(tuer)
    return {s} | set(w.nachbarn(s))


def bilanz(w, gewaehlt, tueren=None):
    """(Zahl der Tore mit gewähltem Feld auf sich oder direkt daneben, gewählte Felder abseits aller Tore)."""
    zonen = [naehe(w, t) for t in (tueren or k.TUEREN)]
    gefunden = sum(bool(z & set(gewaehlt)) for z in zonen)
    abseits = sum(not any(s in z for z in zonen) for s in gewaehlt)
    return gefunden, abseits


def vier_hallen(spalte, zl, zr, t_oben, t_unten, t_links, t_rechts, n=11):
    """Grundriss aus vier Hallen: eine senkrechte Wand in `spalte`, links eine waagrechte in Zeile zl, rechts in Zeile zr, je ein Tor. Liefert (Layout, Tore)."""
    frei = {(r, c) for r in range(1, n + 1) for c in range(1, n + 1)}
    frei -= {(r, spalte) for r in range(1, n + 1) if r not in (t_oben, t_unten)}
    frei -= {(zl, c) for c in range(1, spalte) if c != t_links}
    frei -= {(zr, c) for c in range(spalte + 1, n + 1) if c != t_rechts}
    layout = tuple("".join(" " if (r, c) in frei else "w" for c in range(n + 2)) for r in range(n + 2))
    return layout, ((t_oben, spalte), (zl, t_links), (zr, t_rechts), (t_unten, spalte))

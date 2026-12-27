"""Erzeugt etf_daten.json. Aufruf im Ordner der Demo: python tools/etf_erzeugen.py (wenige Minuten)."""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import etf_kern as k  # noqa: E402
import etf_messung as M  # noqa: E402
import etf_rng as rng  # noqa: E402

ZIEL_DATEI = Path(__file__).resolve().parent.parent / "etf_daten.json"
VARIANTEN = (("wege", "wege", None), ("besuche", "besuche", None), ("besuche8", "besuche", 8))
ZIELE = ((7, 9), (9, 9), (2, 9), (9, 3))
ALPHAS = (0.0625, 0.125, 0.25, 0.5, 1.0)
FESTE_GRUNDRISSE = {"original": (6, 6, 7, 3, 10, 2, 9), "tore_mittig": (6, 6, 6, 3, 9, 3, 9), "tore_am_rand": (6, 6, 6, 1, 11, 1, 11),
                    "tore_nah_der_mitte": (6, 6, 6, 5, 7, 5, 7), "hallen_17": (9, 9, 9, 4, 14, 4, 14, 17), "ungleiche_hallen": (4, 4, 8, 2, 9, 2, 9),
                    "hallen_21": (11, 11, 11, 5, 17, 5, 17, 21)}
ZUFALL = 30
ZUFALL_GROSS = 1000         # dieselbe Art, um die 30 einzuordnen


def ein_lauf(lauf):
    """Für einen Lauf an jeder Stelle und je Variante: (Tore gefunden, Felder abseits, Zahl gewählter Felder, Torfeld selbst gewählt)."""
    w = k.Welt()
    davor, danach = M.schritte_folgen(w, lauf, M.STELLEN[-1])
    tore = {w.s(t) for t in k.TUEREN}
    zeilen = []
    for T in M.STELLEN:
        besuche, nb = M.netz(w, davor[0, :T], danach[0, :T])
        je = []
        for _, kennzahl, anzahl in VARIANTEN:
            gewaehlt, _ = M.auswahl(w, kennzahl, besuche, nb, anzahl)
            gefunden, abseits = M.bilanz(w, gewaehlt)
            je.append((gefunden, abseits, len(gewaehlt), bool(tore & set(gewaehlt))))
        zeilen.append(je)
    return zeilen


def zufallsgrundriss(j):
    z = lambda i, lo, hi: lo + int(rng.ganzzahl(M.FAHRT_SEED, 40, j, i, hi - lo + 1))
    spalte, zl, zr = z(0, 4, 8), z(1, 4, 8), z(2, 4, 8)
    return (spalte, zl, zr, z(3, 1, min(zl, zr) - 1), z(4, max(zl, zr) + 1, 11), z(5, 1, spalte - 1), z(6, spalte + 1, 11))


def voller_graph(masse):
    layout, tore = M.vier_hallen(*masse[:7], n=masse[7] if len(masse) > 7 else 11)
    w = k.Welt(layout)
    nb = [w.nachbarn(s) for s in range(w.S)]
    gewaehlt, _ = M.auswahl(w, "wege", np.ones(w.S), nb)
    gefunden, abseits = M.bilanz(w, gewaehlt, tore)
    return {"felder": w.S, "gefunden": gefunden, "gewaehlt": len(gewaehlt), "abseits": abseits}


def lernen(auftrag):
    name, felder, ziel, alpha, laeufe, seed = auftrag
    w = k.Welt()
    opt = k.aktionen(w)
    if name == "gefunden":
        opt = opt + k.teilziel_optionen(w, felder)
    A = k.aktionen(w)
    R, F = k.modell(w, A, w.s(ziel))
    vopt = float(k.wert_iteration(R, F, A.init, w.s(ziel))[0][w.s(k.START)])
    e = k.lerne(w, opt, w.s(ziel), laeufe=laeufe, schritte=20000, alpha=alpha, seed=seed)
    punkte = [int(x) for x in e["punkte"]]
    med = np.median(e["wert"] / vopt, 0)
    return {"name": name, "ziel": list(ziel), "alpha": alpha, "flaeche": float(k.flaeche(e, vopt)),
            "bei2000": round(float(med[punkte.index(2000)]), 6), "bei20000": round(float(med[punkte.index(20000)]), 6)}


def main():
    w = k.Welt()
    nb = [w.nachbarn(s) for s in range(w.S)]
    voll, _ = M.auswahl(w, "wege", np.ones(w.S), nb)
    daten = {"meta": {"laeufe": M.LAEUFE, "fahrt": M.FAHRT, "seed": M.FAHRT_SEED, "stellen": list(M.STELLEN)},
             "voll": {"felder": [list(w.zellen[s]) for s in voll], "je_tor": [len(M.naehe(w, t) & set(voll)) for t in k.TUEREN],
                      "torfeld_gewaehlt": bool({w.s(t) for t in k.TUEREN} & set(voll))}}
    with ProcessPoolExecutor(max_workers=10) as ex:
        laeufe = list(ex.map(ein_lauf, range(M.LAEUFE), chunksize=2))
        a = np.array(laeufe, float)                                    # (Läufe, Stellen, Varianten, 4)
        daten["kurve"] = {name: {"quote": [round(float(x), 4) for x in np.mean(a[:, :, v, 0] == 4, 0)],
                                 "gewaehlt": [round(float(x), 3) for x in a[:, :, v, 2].mean(0)],
                                 "abseits": [round(float(x), 3) for x in a[:, :, v, 1].mean(0)],
                                 "torfeld": [round(float(x), 4) for x in a[:, :, v, 3].mean(0)]}
                          for v, (name, _, _) in enumerate(VARIANTEN)}
        print("Fahrten fertig", flush=True)
        namen = list(FESTE_GRUNDRISSE)
        fest = list(ex.map(voller_graph, [FESTE_GRUNDRISSE[n] for n in namen]))
        zuf = list(ex.map(voller_graph, [zufallsgrundriss(j) for j in range(ZUFALL)]))
        daten["grundrisse"] = {"fest": dict(zip(namen, fest)),
                               "zufall": {"anzahl": ZUFALL, "alle_vier": sum(r["gefunden"] == 4 for r in zuf),
                                          "gewaehlt": round(float(np.mean([r["gewaehlt"] for r in zuf])), 3),
                                          "abseits": round(float(np.mean([r["abseits"] for r in zuf])), 3)}}
        gross = list(ex.map(voller_graph, [zufallsgrundriss(j) for j in range(ZUFALL_GROSS)], chunksize=10))
        daten["grundrisse"]["zufall_gross"] = {"anzahl": ZUFALL_GROSS, "alle_vier": sum(r["gefunden"] == 4 for r in gross)}
        felder = [int(s) for s in voll]
        faelle = [(n, z) for n in ("einzel", "gefunden") for z in ZIELE]
        abst = list(ex.map(lernen, [(n, felder, z, al, 30, 1) for n, z in faelle for al in ALPHAS]))
        m = len(ALPHAS)
        beste = [(n, felder, z, max(abst[i * m:(i + 1) * m], key=lambda r: r["flaeche"])["alpha"], 100, 2026) for i, (n, z) in enumerate(faelle)]
        daten["lernen"] = {}
        for r in ex.map(lernen, beste):
            daten["lernen"]["%s|%d,%d" % (r["name"], *r["ziel"])] = {"alpha": r["alpha"], "bei2000": r["bei2000"], "bei20000": r["bei20000"]}
    ZIEL_DATEI.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print("geschrieben:", ZIEL_DATEI.name)


if __name__ == "__main__":
    main()

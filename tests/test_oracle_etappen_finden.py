"""Orakel: Zwischenzentralität (Brandes) gegen das Aufzählen aller kürzesten Wege auf kleinen zufälligen Netzen."""

import itertools
import random
from collections import deque

import numpy as np

import etf_kern as k


def _kuerzeste_wege(nb, s, t):
    """Alle kürzesten Wege von s nach t, per Breitensuche und Rückverfolgung."""
    dist = {s: 0}
    schlange = deque([s])
    while schlange:
        v = schlange.popleft()
        for u in nb[v]:
            if u not in dist:
                dist[u] = dist[v] + 1
                schlange.append(u)
    if t not in dist:
        return []
    wege = [[t]]
    for d in range(dist[t] - 1, -1, -1):
        wege = [[u] + w for w in wege for u in nb[w[0]] if dist.get(u) == d]
    return wege


def _brute(nb):
    n = len(nb)
    c = np.zeros(n)
    for s, t in itertools.combinations(range(n), 2):
        wege = _kuerzeste_wege(nb, s, t)
        for v in range(n):
            if wege and v not in (s, t):
                c[v] += sum(v in w for w in wege) / len(wege)
    return c


def test_betweenness_matches_path_enumeration():
    zufall = random.Random(3)
    for _ in range(12):
        n = zufall.randint(5, 10)
        kanten = {(a, b) for a, b in itertools.combinations(range(n), 2) if zufall.random() < 0.35}
        nb = [[b for a, b in kanten if a == x] + [a for a, b in kanten if b == x] for x in range(n)]
        assert np.allclose(k.zwischenzentralitaet(n, nb), _brute(nb))


def test_betweenness_on_a_small_grid_room(welt):
    kette = k.Welt(("wwwwwww", "w  w  w", "w     w", "wwwwwww"))
    nb = [kette.nachbarn(s) for s in range(kette.S)]
    assert np.allclose(k.zwischenzentralitaet(kette.S, nb), _brute(nb))

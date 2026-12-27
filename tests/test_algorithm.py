"""Fahrten, Netz und Auswahl: Handbeispiel und Eigenschaften."""

import numpy as np

import etf_kern as k
import etf_messung as M


def test_hand_example_two_stars_joined_by_a_door():
    """Zwei Sterne mit je drei Blättern, Mitten m1 und m2, verbunden über das Feld t: durch t führen 16 Paare, durch m1 achtzehn."""
    kanten = [(0, 1), (0, 2), (0, 3), (4, 5), (4, 6), (4, 7), (0, 8), (8, 4)]       # 0 = m1, 4 = m2, 8 = t
    nb = [[] for _ in range(9)]
    for a, b in kanten:
        nb[a].append(b)
        nb[b].append(a)
    c = k.zwischenzentralitaet(9, nb)
    assert c[8] == 16 and c[0] == 18 and c[4] == 18
    assert k.lokale_maxima(c, nb) == [0, 4]


def test_walk_is_reproducible_and_restarts_every_200_steps(welt):
    a = M.schritte_folgen(welt, 7, 1000)
    b = M.schritte_folgen(welt, 7, 1000)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
    davor, danach = a
    start = welt.s(k.START)
    assert all(davor[0, i] == start for i in range(0, 1000, M.FAHRT))
    assert all(davor[0, i] == danach[0, i - 1] for i in range(1, 1000) if i % M.FAHRT)


def test_every_step_goes_to_a_neighbour_or_stays(welt):
    davor, danach = M.schritte_folgen(welt, 3, 2000)
    for x, y in zip(davor[0], danach[0]):
        assert int(x) == int(y) or int(y) in welt.nachbarn(int(x))


def test_one_run_is_the_same_alone_and_within_a_batch(welt):
    einzeln = M.schritte_folgen(welt, 5, 500)[1][0]
    stapel = M.schritte_folgen(welt, np.arange(10), 500)[1][5]
    assert np.array_equal(einzeln, stapel)


def test_door_statistics(welt):
    tor_oben = welt.s(k.TUEREN[0])
    daneben = welt.nachbarn(tor_oben)[0]
    assert M.bilanz(welt, [daneben]) == (1, 0)
    assert M.bilanz(welt, [welt.s((1, 1))]) == (0, 1)
    assert M.bilanz(welt, []) == (0, 0)

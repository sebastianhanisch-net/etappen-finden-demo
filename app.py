"""Findet der Roboter die Tore selbst? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Roboter fährt ziellos durch ein Lager mit vier Hallen. Aus den befahrenen Verbindungen wird je Feld gezählt, wie viele kürzeste Wege hindurchführen
(Zwischenzentralität, vereinfacht nach Şimşek und Barto 2008); Gegenprobe ist die Zahl der Besuche. Die gezeigte Fahrt wird live gerechnet, die Anteile über 100 Fahrten
liegen in etf_daten.json (Neuberechnung: tools/etf_erzeugen.py).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: gleiche Rundung auf jedem Rechner
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import etf_constants as C
import etf_evaluation as ev
import etf_kern as k
import etf_messung as M
from etf_layout import dunkles_design, kopf_css
from etf_pdf_export import bericht
from etf_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from etf_visualization import figur_kennzahl, figur_kurve, figur_netz

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Findet der Roboter die Tore selbst? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _daten():
    return ev.lade_daten()


@st.cache_data(show_spinner=False, max_entries=60)
def _fahrt(seed, schritte, kennzahl):
    """Eine Fahrt: (gewählte Felder, Werte je Feld, befahrene Verbindungen als Zellpaare)."""
    w = k.Welt()
    davor, danach = M.schritte_folgen(w, seed, schritte)
    besuche, nachbarn = M.netz(w, davor[0], danach[0])
    gewaehlt, werte = M.auswahl(w, kennzahl, besuche, nachbarn)
    verbindungen = [(w.zellen[x], w.zellen[y]) for x in range(w.S) for y in nachbarn[x] if x < y]
    return gewaehlt, werte, verbindungen


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in etf_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🔎 Findet der Roboter die Tore selbst?")
st.markdown(
    """
Wer fertige **Etappen** „zum Tor“ nutzen will, muss erst wissen, **wo die Tore sind**. Ein Roboter fährt in einem Lager mit **vier Hallen** ziellos herum.
Die Frage: **Verraten sich die Tore** in dem, was er dabei erlebt?

Weiter unten: die Kennzahl je Feld, die **Kernfrage**, die Anteile über 100 Fahrten, **Wo die Annahmen enden** und die **Mathematische Formulierung**. Ohne Formeln erklärt es „💬 In einfachen Worten“.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/engstellen-finden-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Roboter fährt ohne Ziel durch ein Lager mit mehreren Hallen, die durch Tore verbunden sind. Den Grundriss kennt er nicht. Er merkt sich nur, zwischen welchen Feldern er gefahren ist. Daraus entsteht ein Netz. Dann zählt er für jedes Feld, wie viele kürzeste Wege zwischen anderen Feldern hindurchführen. Wo kein Nachbarfeld eine höhere Zahl hat, vermutet er eine **Engstelle**.

Oft besucht zu sein reicht dafür nicht: Wie oft er auf einem Feld war, hängt vor allem davon ab, wie nah es am Start liegt. Bei langen Fahrten trifft die Weg-Zählung in diesem Lager fast immer alle Tore, mit Feldern direkt daneben. Ein gefundenes Feld ist aber nicht automatisch ein nützliches Teilziel.

        """
    )
# erklaerseite:einfach:end

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    kennzahl = st.selectbox("Kennzahl", list(C.KENNZAHL_NAMEN), format_func=C.KENNZAHL_NAMEN.get, key="kennzahl_wahl",
                            help="Weg-Zählung: Wie viele kürzeste Wege zwischen anderen Feldern führen durch dieses Feld? Besuche: Wie oft war der Roboter hier?")
    t = st.select_slider("Schritte ziellos gefahren", options=C.SCHRITTE_WAHL, format_func=ev.zahl, key="schritte_wahl",
                         help="Gefahren wird in Stücken zu 200 Schritten; danach geht es zurück zum Start.")
    seed = st.number_input("Zufalls-Seed", min_value=C.SEED_MIN, max_value=C.SEED_MAX, step=1, key="seed_wahl", help="Bestimmt die Fahrt. 0 bis 99 sind die 100 Fahrten der Kurve.")

t, seed = int(t), int(seed)
sync_query_params({"kennzahl_wahl": kennzahl, "schritte_wahl": t, "seed_wahl": seed})
daten = _daten()
w = k.Welt()
gewaehlt, werte, verbindungen = _fahrt(seed, t, kennzahl)
gefunden, abseits = M.bilanz(w, gewaehlt)

with st.expander("So funktioniert das Zählen der Wege", expanded=True):
    links, rechts = st.columns([2, 3])
    with links:
        st.plotly_chart(figur_netz(verbindungen), width="stretch", key="bild_netz")
        st.caption(f"Alle Verbindungen, die in {ev.zahl(t)} Schritten befahren wurden. S Start, gelb die Tore.")
    with rechts:
        st.markdown(
            """
Aus allen Fahrten merkt sich der Roboter, **zwischen welchen Feldern er gefahren ist**. Das ergibt ein Netz.

Dann zählt er für jedes Feld: Nimmt man je zwei andere Felder und den kürzesten Weg zwischen ihnen im Netz, **wie oft führt er durch dieses Feld?**
(Fachwort: *Zwischenzentralität*; bei mehreren gleich kurzen Wegen zählt jeder anteilig.) Wer von einer Halle in die andere will, muss durch ein Tor, also läuft dort viel zusammen.

Gewählt wird jedes Feld, das **keiner seiner Nachbarn übertrifft**. Die Gegenprobe wählt nach derselben Regel, zählt aber nur, wie oft er auf jedem Feld war.
            """
        )

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
st.markdown(f"**{C.KENNZAHL_NAMEN[kennzahl]}** nach **{ev.zahl(t)} Schritten**, Zufalls-Seed {seed}.")
m1, m2, m3 = st.columns(3)
m1.metric("Tore getroffen", f"{gefunden} von 4", help="Ein Tor gilt als getroffen, wenn ein gewähltes Feld darauf oder direkt daneben liegt.")
m2.metric("Gewählte Felder", len(gewaehlt))
m3.metric("Davon abseits der Tore", abseits)

links, rechts = st.columns([1, 1])
with links:
    st.plotly_chart(figur_kennzahl(w, werte, gewaehlt, C.KENNZAHL_NAMEN[kennzahl]), width="stretch", key="bild_kennzahl")
    st.caption("Je dunkler, desto höher die Kennzahl; rot umrandet die gewählten Felder, gelb darunter die Tore.")
with rechts:
    st.plotly_chart(figur_kurve(daten, t, kennzahl), width="stretch", key="bild_kurve")
    st.caption("Anteil der 100 Fahrten, in denen jedes der vier Tore getroffen wird.")
pdf_bereich = st.container()

st.markdown("---")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Verraten sich die Tore?")
art, text = ev.verdict_lauf(gefunden, len(gewaehlt), abseits, t)
getattr(st, art)(text)
art, text = ev.verdict_hundert(daten, kennzahl, t)
getattr(st, art)(text)

st.markdown("---")

# --- Experiment ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Liegt es an der Zahl der gewählten Felder?")
zeilen = []
for s in daten["meta"]["stellen"]:
    a, b, c = (ev.an_stelle(daten, v, s) for v in ("wege", "besuche", "besuche8"))
    zeilen.append(f"| {ev.zahl(s)} | {ev.prozent(a['quote'])} ({ev.komma(a['gewaehlt'])}) | {ev.prozent(b['quote'])} ({ev.komma(b['gewaehlt'])}) | {ev.prozent(c['quote'])} |")
st.markdown("| Schritte | Weg-Zählung | Besuche | Besuche, nur die 8 höchsten |\n|---|---|---|---|\n" + "\n".join(zeilen))
st.caption("Anteil der Fahrten mit allen vier Toren; in Klammern die mittlere Zahl gewählter Felder. Die letzte Spalte wählt höchstens acht Felder, etwa so viele wie die Weg-Zählung bei langen Fahrten.")

st.subheader("🔬 Andere Grundrisse")
g = daten["grundrisse"]
zuf = g["zufall"]
gross = g["zufall_gross"]
st.markdown(
    f"""
Kennt man **alle** Verbindungen (nicht nur die befahrenen), wählt die Weg-Zählung hier {len(daten['voll']['felder'])} Felder, je {daten['voll']['je_tor'][0]} an jedem Tor. Auf {len(g['fest'])} festen
Vier-Hallen-Grundrissen (dieser eingeschlossen) trifft sie jedes Mal alle vier Tore. Auf {zuf['anzahl']} zufälligen Grundrissen mit 11 × 11 Feldern sind es alle vier in **{zuf['alle_vier']} von {zuf['anzahl']}**,
bei im Mittel {ev.komma(zuf['gewaehlt'])} gewählten Feldern, davon {ev.komma(zuf['abseits'])} abseits der Tore. Auf {ev.zahl(gross['anzahl'])} Grundrissen desselben Typs sind es {ev.prozent(gross['alle_vier'] / gross['anzahl'])}; die {zuf['anzahl']} liegen also eher günstig.
"""
)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
ohne2, mit2 = ev.lern_mittel(daten, "einzel", 2000), ev.lern_mittel(daten, "gefunden", 2000)
ohne20, mit20 = ev.lern_mittel(daten, "einzel", 20000), ev.lern_mittel(daten, "gefunden", 20000)
st.markdown(
    f"""
| Annahme | Was das bedeutet |
|---|---|
| **Gefunden heißt nicht auf Dauer nützlich** | Macht man aus den acht Feldern, die das vollständige Netz liefert, Etappen, die überall wählbar sind, ist der Roboter nach 2 000 Schritten im Mittel über vier Ziele (je Ziel der Median der Läufe) bei {ev.prozent(mit2)} statt {ev.prozent(ohne2)} des Bestmöglichen, nach 20 000 aber bei {ev.prozent(mit20)} statt {ev.prozent(ohne20)}. Die Etappen laufen den kürzesten Weg auf dem wahren Grundriss, und je Ziel ist das Ergebnis sehr verschieden. |
| **Die Quelle misst mehr Varianten** | Şimşek und Barto messen Etappen mit begrenzter Startmenge und auch überall wählbare, mit anderer Halle und Lernregel. Hier ist nur überall wählbar gemessen. |
| **Vier Hallen mit je einem Tor zwischen Nachbarn** | Ohne Engstellen hebt die Zählung trotzdem Felder heraus: In einer offenen Halle ohne Wände wählt sie die Mitte, die kein Durchgang ist. |
| **Ziellose Fahrten ohne Ziel und Lohn** | Ein Roboter, der schon lernt, fährt anders; das ändert die befahrenen Verbindungen. |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/engstellen-finden-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist das Netz der befahrenen Verbindungen. Gesucht sind die Felder, die bei der Zahl der hindurchführenden kürzesten Wege von keinem Nachbarfeld übertroffen werden: die Kandidaten für Engstellen.

| Symbol | Bedeutung |
|---|---|
| $s$, $t$ | zwei Felder, zwischen denen ein Weg gezählt wird |
| $v$ | das bewertete Feld |
| $u$ | ein Nachbarfeld von $v$ im Netz |
| $\sigma_{st}$ | Zahl der kürzesten Wege von $s$ nach $t$ |
| $\sigma_{st}(v)$ | davon die Zahl der Wege durch $v$ |
| $c(v)$ | Zwischenzentralität von $v$ |

        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
$$c(v) = \sum_{s \neq v \neq t,\; s<t} \frac{\sigma_{st}(v)}{\sigma_{st}}$$

Berechnet mit dem Verfahren von Brandes (eine Breitensuche je Feld, dann Aufsummieren von hinten).

**Auswahl:** alle befahrenen Felder $v$ mit $c(v) \ge c(u)$ für jeden Nachbarn $u$ im Netz. Bei den Besuchen: Nachbarn sind die angrenzenden Felder der Halle.

**Fahrt:** in jedem Schritt eine der vier Richtungen gleich wahrscheinlich; in 1 von 3 Fällen rutscht der Roboter in eine andere. Nach 200 Schritten beginnt er wieder am Start.
        """
    )
    st.markdown(
        """
**Literatur.** Ö. Şimşek, A. G. Barto: *Skill Characterization Based on Betweenness*, NIPS 2008 (gelesen: Abschnitte 1 bis 4).
"""
    )

with pdf_bereich:
    zeilen_pdf = [("Kennzahl", C.KENNZAHL_NAMEN[kennzahl]), ("Schritte", ev.zahl(t)), ("Zufalls-Seed", seed), ("Tore getroffen", f"{gefunden} von 4"),
                  ("Gewählte Felder", len(gewaehlt)), ("Davon abseits der Tore", abseits)]
    stand = (kennzahl, t, seed)
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        verdikte = [ev.verdict_lauf(gefunden, len(gewaehlt), abseits, t)[1], ev.verdict_hundert(daten, kennzahl, t)[1]]
        st.session_state["pdf"] = (bericht("Findet der Roboter die Tore selbst?", zeilen_pdf, verdikte), stand)
    if st.session_state.get("pdf", (None, None))[1] == stand:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="etappen-finden.pdf", mime="application/pdf", key="pdf_laden")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)

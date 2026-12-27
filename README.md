# Findet der Roboter die Tore selbst? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-etappen-finden-demo.streamlit.app/)**

Stück 3 von 3 der Reihe „Lernen in Etappen“ in den Konzepte-Demos für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Ein Lager mit vier Hallen (104 Felder, vier Tore), ein
Roboter, der **ziellos** herumfährt. Aus den befahrenen Verbindungen wird je Feld gezählt, wie viele kürzeste Wege hindurchführen. Alles ist **simuliert**.

## Warum dieses Problem

Fertige Etappen „zum Tor“ helfen beim Lernen, aber dafür muss man wissen, wo die Tore sind. Ein Roboter, der die Halle nicht kennt, hat nur das, was er beim Fahren erlebt.

**Kernaussage:** Die Tore verraten sich durch die Wege, die durch sie führen, nicht durch die am häufigsten besuchten Felder. Aus ziellosen Fahrten ab 10 000 Schritten findet die Weg-Zählung fast immer alle vier (98 von 100 Fahrten), meist mit je einem Feld auf beiden Seiten des Tors.

## Modell

- **Halle:** wie in den beiden anderen Stücken, Start oben links, ein Zug rutscht in 1 von 3 Fällen in eine andere Richtung.
- **Fahrt:** jede der vier Richtungen gleich wahrscheinlich, in Stücken zu 200 Schritten, danach zurück zum Start.
- **Netz:** die Verbindungen zwischen Feldern, zwischen denen der Roboter gefahren ist.
- **Weg-Zählung:** Zwischenzentralität nach Brandes. Gewählt wird jedes befahrene Feld, das keiner seiner Nachbarn im Netz übertrifft (vereinfacht nach Şimşek und Barto 2008: ungerichtet, nur befahrene Verbindungen, ohne deren schrittweises Verfahren).
- **Gegenprobe:** dieselbe Regel mit der Zahl der Besuche je Feld.
- **Treffer:** Ein Tor gilt als getroffen, wenn ein gewähltes Feld darauf oder direkt daneben liegt.

## Befunde (gemessen, keine Behauptungen)

100 Fahrten je Zeile:

| Schritte | 2 000 | 5 000 | 10 000 | 40 000 |
|---|---|---|---|---|
| Weg-Zählung: alle vier Tore | 45 % | 86 % | 98 % | 100 % |
| gewählte Felder (davon abseits der Tore) | 6,4 (1,2) | 7,6 (0,4) | 8,0 (0,1) | 8,0 (0,0) |
| Besuche: alle vier Tore | 1 % | 0 % | 0 % | 0 % |
| gewählte Felder (davon abseits der Tore) | 15,5 (14,3) | 14,8 (13,9) | 13,2 (12,6) | 8,9 (8,8) |

- Nimmt man von den Besuchen nur die 8 höchsten Maxima (etwa so viele wie bei der Weg-Zählung bei langen Fahrten), treffen sie in keiner der 100 Fahrten alle vier Tore.
- Die Weg-Zählung wählt in keiner der 100 Fahrten das Torfeld selbst, sondern Felder daneben.
- **Kennt man alle Verbindungen:** 8 Felder, je zwei an jedem Tor. Auf sieben festen Vier-Hallen-Grundrissen (dieser eingeschlossen) werden immer alle vier Tore getroffen, auf zweien davon mit 4 Feldern abseits. Auf 30 zufälligen Grundrissen (11 × 11 Felder) sind es alle vier in 29, im Mittel 7,3 gewählte Felder, 0,6 abseits. Auf 1 000 Grundrissen desselben Typs sind es 89 %; die 30 liegen also eher günstig.
- **Gefunden heißt nicht auf Dauer nützlich:** Macht man aus den 8 Feldern, die das vollständige Netz liefert, Etappen, die überall wählbar sind (Schrittweite abgestimmt, 100 Läufe je Ziel, je Ziel der Median, Mittel über 4 Ziele; die Etappen laufen den kürzesten Weg auf dem wahren Grundriss), steht der Roboter nach 2 000 Schritten bei 50 % statt 1 % des Bestmöglichen, nach 20 000 aber bei 52 % statt 82 %. Je Ziel ist das sehr verschieden: mit den Etappen nach 20 000 Schritten zwischen 9 % und 88 %. Ein Teil des frühen Abstands braucht kein Lernen: Schon die rein zufällige Wahl mit den acht Etappen erreicht je Ziel 3 % bis 34 % des Bestmöglichen. Aufbau dieses Vergleichs: Lohn 1 am Ziel, Abzinsung 0,9, Startwerte 0, Ziele auf dem rechten Tor und in den Hallen unten rechts, oben rechts und unten links.

## Ehrliche Grenzen

- Die Quelle misst Etappen mit begrenzter Startmenge und auch überall wählbare, mit anderer Halle und Lernregel. Hier ist nur überall wählbar gemessen.
- Ohne Engstellen hebt die Zählung trotzdem Felder heraus: In einer offenen Halle ohne Wände wählt sie die Mitte, die kein Durchgang ist.
- Gefahren wird ohne Ziel und Lohn; ein lernender Roboter befährt andere Verbindungen.
- Die 30 Zufallsgrundrisse sind alle vom selben Typ (eine senkrechte Wand mit zwei Toren, zwei waagrechte mit je einem).

## Abgrenzung

- [centrality-demo](https://sebastianhanisch-centrality-demo.streamlit.app/): was die Zwischenzentralität in Netzen allgemein misst.
- Die beiden anderen Stücke der Reihe: [ob Etappen schneller lernen lassen](https://sebastianhanisch-etappen-lernen-demo.streamlit.app/) und [ob eine Etappe auch schaden kann](https://sebastianhanisch-etappen-nutzen-demo.streamlit.app/).

## Literatur

- Ö. Şimşek, A. G. Barto: *Skill Characterization Based on Betweenness*, NIPS 2008. Gelesen: Abschnitte 1 bis 4.
- U. Brandes: *A faster algorithm for betweenness centrality*, Journal of Mathematical Sociology 25, 2001 (Verfahren; hier nur zur Berechnung).

## Tests

`tests/test_claims.py` prüft die Zahlen dieser README gegen `etf_daten.json` und rechnet einen Teil der Fahrten neu. Dazu: Handbeispiel und Eigenschaften (`test_algorithm.py`), ein zweiter Rechenweg für die
Zwischenzentralität durch Aufzählen aller kürzesten Wege (`test_oracle_etappen_finden.py`), Verdikte, Randfälle, Presets mit ihrem Verdikt, AppTest, Layout, Footer, Laufzeit-Importe und `modul_frisch`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `etf_kern.py`, `etf_rng.py` | Halle, Zwischenzentralität, Lerner, Zufall (SplitMix64) |
| `etf_messung.py` | Fahrten, Netz, Auswahl |
| `etf_daten.json` | gemessene Anteile über 100 Fahrten |
| `tools/etf_erzeugen.py` | rechnet `etf_daten.json` neu |
| `etf_evaluation.py` | Verdikte, Zugriff auf die Daten |
| `etf_constants.py`, `etf_presets.py` | Regler-Werte, Presets, Permalink |
| `etf_visualization.py`, `etf_layout.py`, `etf_pdf_export.py` | Abbildungen, fester Kopf, PDF |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit- und Testbibliotheken |
| `.streamlit/config.toml`, `.github/workflows/tests.yml`, `.gitignore` | Einstellungen und CI |

## Bewusst nicht umgesetzt

- Keine Etappen in der App: Das zeigen die beiden anderen Stücke.
- Keine anderen Verfahren zum Finden von Teilzielen.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).

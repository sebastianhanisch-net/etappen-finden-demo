"""Abbildungen: die Halle mit Fahrt oder Kennzahl und die Trefferkurve (alle Achsen fest)."""

import plotly.graph_objects as go

import etf_constants as C
import etf_kern as k

_ACHSE = dict(fixedrange=True, showgrid=False, zeroline=False, showticklabels=False)


def _halle(fig):
    zeilen, spalten = len(k.LAYOUT), len(k.LAYOUT[0])
    formen = []
    for r in range(zeilen):
        for c in range(spalten):
            if k.LAYOUT[r][c] == "w":
                farbe = "rgba(90,90,90,0.75)"
            elif (r, c) in k.TUEREN:
                farbe = "rgba(214,160,40,0.55)"
            else:
                farbe = "rgba(150,150,150,0.10)"
            formen.append(dict(type="rect", x0=c - 0.5, x1=c + 0.5, y0=r - 0.5, y1=r + 0.5, fillcolor=farbe, line=dict(width=0.5, color="rgba(128,128,128,0.35)"), layer="below"))
    fig.update_layout(shapes=formen)
    return zeilen, spalten


def _rahmen(fig, zeilen, spalten, hoehe):
    fig.add_trace(go.Scatter(x=[-0.6, spalten - 0.4], y=[-0.6, zeilen - 0.4], mode="markers", marker=dict(size=1, opacity=0), hoverinfo="skip", showlegend=False))
    fig.update_layout(height=hoehe, margin=dict(l=4, r=4, t=4, b=4), plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                      xaxis=dict(**_ACHSE), yaxis=dict(autorange="reversed", scaleanchor="x", **_ACHSE))
    return fig


def figur_netz(verbindungen, hoehe=360):
    """`verbindungen`: Liste von Zellpaaren, zwischen denen der Roboter gefahren ist."""
    fig = go.Figure()
    zeilen, spalten = _halle(fig)
    x, y = [], []
    for u, v in verbindungen:
        x += [u[1], v[1], None]
        y += [u[0], v[0], None]
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color="rgba(47,107,101,0.9)", width=2), hoverinfo="skip"))
    fig.add_annotation(x=k.START[1], y=k.START[0], text="<b>S</b>", showarrow=False, font=dict(size=15, color="#1f2937"), bgcolor="rgba(255,255,255,0.92)")
    return _rahmen(fig, zeilen, spalten, hoehe)


def figur_kennzahl(w, werte, gewaehlt, name, hoehe=460):
    """Farbe je Feld nach dem Wert der Kennzahl; gewählte Felder umrandet."""
    fig = go.Figure()
    zeilen, spalten = _halle(fig)
    hoechst = max(float(werte.max()), 1.0)
    fig.add_trace(go.Scatter(x=[c for r, c in w.zellen], y=[r for r, c in w.zellen], mode="markers",
                             marker=dict(symbol="square", size=21, color=[float(v) for v in werte], cmin=0, cmax=hoechst,
                                         colorscale=[[0, "rgba(47,107,101,0.05)"], [1, "rgba(47,107,101,0.95)"]]),
                             customdata=[float(v) for v in werte], hovertemplate=name + ": %{customdata:.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[w.zellen[s][1] for s in gewaehlt], y=[w.zellen[s][0] for s in gewaehlt], mode="markers",
                             marker=dict(symbol="circle-open", size=19, line=dict(width=3), color="#c0392b"), hoverinfo="skip"))
    fig.add_annotation(x=k.START[1], y=k.START[0], text="<b>S</b>", showarrow=False, font=dict(size=14, color="#1f2937"), bgcolor="rgba(255,255,255,0.92)")
    return _rahmen(fig, zeilen, spalten, hoehe)


def figur_kurve(daten, t, aktiv):
    stellen = daten["meta"]["stellen"]
    fig = go.Figure()
    for name, anzeige in C.KENNZAHL_NAMEN.items():
        fig.add_trace(go.Scatter(x=stellen, y=daten["kurve"][name]["quote"], mode="lines+markers", name=anzeige,
                                 line=dict(color=C.FARBEN[name], width=3 if name == aktiv else 2), marker=dict(size=6),
                                 hovertemplate="%{x} Schritte: %{y:.0%}<extra>" + anzeige + "</extra>"))
    fig.add_vline(x=t, line=dict(color="rgba(128,128,128,0.8)", width=1.5, dash="dash"))
    fig.update_layout(height=330, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                      xaxis=dict(type="log", title="Schritte ziellos gefahren", fixedrange=True, tickvals=[500, 2000, 10000, 40000], ticktext=["500", "2 000", "10 000", "40 000"]),
                      yaxis=dict(title="Läufe mit allen vier Toren", range=[-0.03, 1.07], tickformat=".0%", fixedrange=True))
    return fig

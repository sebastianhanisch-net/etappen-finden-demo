"""Regler-Werte, Namen, Farben und Presets."""

KENNZAHL_NAMEN = {"wege": "Weg-Zählung", "besuche": "Besuche"}
SCHRITTE_WAHL = (500, 1000, 2000, 5000, 10000, 20000, 40000)
SEED_MIN, SEED_MAX = 0, 99                      # 0 bis 99 sind genau die 100 Läufe der gespeicherten Kurve

FARBEN = {"wege": "#2F6B65", "besuche": "#b4541d"}

DEFAULT_KENNZAHL, DEFAULT_SCHRITTE, DEFAULT_SEED = "wege", 2000, 1

PRESETS = {
    "Kurz erkundet": {"kennzahl": "wege", "schritte": 2000, "seed": 1},
    "Lang erkundet": {"kennzahl": "wege", "schritte": 10000, "seed": 1},
    "Besuche führen in die Irre": {"kennzahl": "besuche", "schritte": 10000, "seed": 1},
}
PRESET_HELP = {
    "Kurz erkundet": "2 000 Schritte ziellos gefahren, ausgewertet mit der Weg-Zählung.",
    "Lang erkundet": "10 000 Schritte: die gewählten Felder sitzen an den Toren.",
    "Besuche führen in die Irre": "Dieselbe Fahrt, aber gezählt wird nur, wie oft er auf jedem Feld war.",
}

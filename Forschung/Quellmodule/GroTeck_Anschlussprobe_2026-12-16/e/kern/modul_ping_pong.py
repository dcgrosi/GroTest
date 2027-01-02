"""Kleines Prüfdemo-Modul für Lunas Modul-Eingang."""

MODUL = {
    "adresse": "LUNA/M9/TEST_PING_PONG",
    "name": "Ping-Pong-Test",
    "zweck": "Prüft, ob Luna ein freigegebenes Eingangsmodul ansprechen kann.",
    "eingang": "Nur der exakte Text 'ping' oder 'testmodul'.",
    "verarbeitung": "Gibt bei Treffer die feste Antwort 'pong' zurück.",
    "ausgang": "Die Textantwort 'pong'.",
    "wichtigkeit": 1,
    "ausfallrisiko": "keins für Speicher und andere Module; keine Seiteneffekte",
    "ersetzbarkeit": "sofort entfernbar, da keine Daten gespeichert werden",
    "braucht": [],
    "nutzt": [],
    "beispiele": ["ping"],
    "liest": [],
}


def verstehe(satz):
    if str(satz).strip().casefold() in {"ping", "testmodul"}:
        return {"aktion": "ping"}
    return None


def verarbeite(eingang):
    if eingang.get("aktion") == "ping":
        return {"antwort": "pong"}
    return {"antwort": ""}


def antwort(ausgang):
    return ausgang["antwort"]

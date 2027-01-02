"""Leitet ausdrücklich markierte UBU-Lernangaben an Lunas TÜR weiter."""

MODUL = {
    "adresse": "LUNA/M9/UBU_LERNVORSCHLAG",
    "name": "UBU-Lernvorschlag",
    "zweck": "Bereitet eine ausdrücklich markierte Beziehung als Speichervorschlag vor.",
    "eingang": "Lerne: Bezugspunkt | Beziehungswort | Wert",
    "verarbeitung": "Liest genau drei wörtliche Felder aus der Eingabe und reicht sie an Lunas TÜR.",
    "ausgang": "Lunas TÜR prüft Mehrdeutigkeit und legt den Speichervorschlag zur Freigabe vor.",
    "wichtigkeit": 2,
    "ausfallrisiko": "niedrig; ohne Modul bleibt Lunas vorhandener Lernweg verfügbar",
    "ersetzbarkeit": "leicht; Modul kann ausgeschaltet oder ersetzt werden",
    "braucht": ["LUNA/M2", "LUNA/M3"],
    "nutzt": [],
    "beispiele": ["Lerne: Dennis | kennt | Kimi"],
    "liest": [],
}


def verstehe(satz):
    text = str(satz).strip()
    if text.casefold().startswith("lerne:"):
        return {"satz": text}
    return None


def verarbeite(eingang):
    text = eingang["satz"]
    teile = text.split(":", 1)[1].split("|")
    if len(teile) != 3:
        return {"luna_lernvorschlag": None}
    von, wort, wert = (teil.strip() for teil in teile)
    return {"luna_lernvorschlag": {"von": von, "wort": wort, "wert": wert}}


def antwort(ausgang):
    return "Ich übergebe die drei Angaben an Lunas Tür zur Prüfung."

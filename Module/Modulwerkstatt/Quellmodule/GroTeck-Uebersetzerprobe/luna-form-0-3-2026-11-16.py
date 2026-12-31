# LUNA FORM 0.3
# Wächter-Bau vom 16.11.2026, gebaut auf FORM 0.2 (dessen Original unangetastet, Regel 5).
# Eigenstaendiger, regelbasierter Prototyp. Python 3.10+, keine Zusatzpakete.
# Start: python luna-form-0-3-2026-11-16.py
# Pruefung: python waechter-pruefung-form-0-3-2026-11-16.py
#
# NEU gegenueber 0.2 (Abnahme-Katalog, 12 Punkte, vorher besiegelt am 16.11.2026):
#   1. Gerichtete Abhaengigkeit ist eine EIGENE Entitaet (Tabelle beziehungen),
#      nicht mehr nur ein Hinweistext auf einer Aussage.
#   2. Jede Beziehung traegt Herkunft: quelle und entstanden_aus mit den IDs
#      BEIDER Originalaussagen (PROV-Muster, Blaupause-Verweis vom 14.09.).
#   3. Append-only gilt jetzt TECHNISCH: UPDATE und DELETE sind auf der
#      Datenbankebene durch Trigger blockiert (Regel 5 wird erzwungen).
#      Ehrliche Grenze: Ein bewusster Abbau der Trigger selbst (DROP TRIGGER)
#      bleibt moeglich; das ist ein gewollter Eingriff, kein Versehen.
# Grenzen wie 0.2: erkennt nur die dokumentierten Satzmuster, keine freie
# Sprachverstaendigung. Speichern (Fakt und Beziehung) nur nach "ja" (TÜR).

from __future__ import annotations
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).with_name("luna_form_03.sqlite3")

ARTICLES = {
    "der", "die", "das", "den", "dem", "des",
    "ein", "eine", "einen", "einem", "einer", "eines",
}

def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

def normalize_term(value: str) -> str:
    words = re.sub(r"\s+", " ", value.strip(" \t\n.,!?;:")).lower().split()
    while words and words[0] in ARTICLES:
        words.pop(0)
    # Einfache Normalisierung, keine Lemmatisierung.
    return " ".join(words)

def connect(path: Optional[Path] = None) -> sqlite3.Connection:
    db = sqlite3.connect(str(path or DB_PATH))
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS facts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            original_text TEXT NOT NULL,
            subject TEXT NOT NULL,
            object TEXT NOT NULL,
            polarity TEXT NOT NULL CHECK(polarity IN ('works_without','cannot_work_without')),
            status TEXT NOT NULL,
            source TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS beziehungen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            von TEXT NOT NULL,
            zu TEXT NOT NULL,
            richtung TEXT NOT NULL,
            quelle TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL,
            status TEXT NOT NULL
        );
        CREATE TRIGGER IF NOT EXISTS facts_kein_update
        BEFORE UPDATE ON facts
        BEGIN
            SELECT RAISE(ABORT, 'Append-only: UPDATE auf facts ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS facts_kein_delete
        BEFORE DELETE ON facts
        BEGIN
            SELECT RAISE(ABORT, 'Append-only: DELETE auf facts ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS beziehungen_kein_update
        BEFORE UPDATE ON beziehungen
        BEGIN
            SELECT RAISE(ABORT, 'Append-only: UPDATE auf beziehungen ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS beziehungen_kein_delete
        BEFORE DELETE ON beziehungen
        BEGIN
            SELECT RAISE(ABORT, 'Append-only: DELETE auf beziehungen ist verboten (Regel 5).');
        END;
    """)
    db.commit()
    return db

def parse_sentence(sentence: str):
    """Erkennt eine einzelne Aussage. Sie beweist niemals allein eine Gesamtrichtung."""
    s = re.sub(r"\s+", " ", sentence.strip().rstrip(".!?"))
    patterns = [
        (r"^(?P<a>.+?)\s+funktioniert\s+nicht\s+ohne\s+(?P<b>.+?)$", "cannot_work_without"),
        (r"^(?P<a>.+?)\s+geht\s+nicht\s+ohne\s+(?P<b>.+?)$", "cannot_work_without"),
        (r"^(?P<a>.+?)\s+funktioniert\s+ohne\s+(?P<b>.+?)$", "works_without"),
        (r"^(?P<a>.+?)\s+geht\s+ohne\s+(?P<b>.+?)$", "works_without"),
    ]
    for pattern, polarity in patterns:
        m = re.match(pattern, s, flags=re.IGNORECASE)
        if m:
            a, b = normalize_term(m.group("a")), normalize_term(m.group("b"))
            if not a or not b or a == b:
                return None
            return {
                "subject": a, "object": b, "polarity": polarity,
                "original_text": s, "status": "vorlaeufig",
                "source": "Nutzereingabe",
            }
    return None

def inspect_fact(db: sqlite3.Connection, proposal: dict) -> dict:
    """Prueft Widerspruch und ermittelt, ob das Gegenstueck bereits vorliegt."""
    rows = db.execute(
        "SELECT * FROM facts WHERE subject=? AND object=? ORDER BY id",
        (proposal["subject"], proposal["object"])
    ).fetchall()
    opposite = [r for r in rows if r["polarity"] != proposal["polarity"]]
    same = [r for r in rows if r["polarity"] == proposal["polarity"]]
    if opposite:
        return {"state": "widerspruch", "message":
                "Widerspruch: Zum selben Bezugspunkt-Paar ist bereits die gegenteilige Aussage gespeichert.",
                "matching": rows}
    # Eine zweite, komplementaere Aussage muss das gleiche Paar in Gegenrichtung
    # beschreiben: A funktioniert ohne B und B funktioniert nicht ohne A.
    reverse_rows = db.execute(
        "SELECT * FROM facts WHERE subject=? AND object=? ORDER BY id",
        (proposal["object"], proposal["subject"])
    ).fetchall()
    complement = any(
        (proposal["polarity"] == "works_without" and r["polarity"] == "cannot_work_without") or
        (proposal["polarity"] == "cannot_work_without" and r["polarity"] == "works_without")
        for r in reverse_rows
    )
    if same:
        return {"state": "bereits_vorhanden", "message": "Diese Aussage ist bereits gespeichert.", "matching": rows}
    return {
        "state": "gerichtete_abhaengigkeit" if complement else "einzelbefund_unsicher",
        "message": ("Beide komplementaeren Aussagen liegen vor. Gerichtete Abhaengigkeit ist ableitbar."
                    if complement else
                    "Einzelbefund: noch keine eindeutige Gesamtrichtung. Gegenbefund fehlt."),
        "matching": reverse_rows,
    }

def save_fact(db: sqlite3.Connection, proposal: dict) -> int:
    """Append-only: ausschliesslich INSERT, keine UPDATE-/DELETE-Funktion."""
    cur = db.execute(
        """INSERT INTO facts
        (created_at, original_text, subject, object, polarity, status, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (now_iso(), proposal["original_text"], proposal["subject"],
         proposal["object"], proposal["polarity"], "freigegeben",
         proposal.get("source", "Nutzereingabe"))
    )
    db.commit()
    return int(cur.lastrowid)

def finde_partner(db: sqlite3.Connection, proposal: dict):
    """Liefert die gespeicherte komplementaere Aussage in Gegenrichtung (oder None)."""
    rows = db.execute(
        "SELECT * FROM facts WHERE subject=? AND object=? ORDER BY id",
        (proposal["object"], proposal["subject"])
    ).fetchall()
    for r in rows:
        if r["polarity"] != proposal["polarity"]:
            return r
    return None

def save_beziehung(db: sqlite3.Connection, proposal: dict, partner, neue_id: int) -> int:
    """Legt die gerichtete Abhaengigkeit als EIGENE Entitaet an (nur INSERT).
    Der Abhaengige ist der Bezugspunkt, den die cannot_work_without-Aussage
    im ersten Feld nennt. Herkunft: IDs BEIDER Originalaussagen."""
    if proposal["polarity"] == "cannot_work_without":
        abhaengiger, andere = proposal["subject"], proposal["object"]
    else:
        abhaengiger, andere = partner["subject"], partner["object"]
    cur = db.execute(
        """INSERT INTO beziehungen
        (created_at, von, zu, richtung, quelle, entstanden_aus, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (now_iso(), abhaengiger, andere, "haengt_ab_von",
         "Nutzereingabe-Paar",
         "fact:{}+fact:{}".format(neue_id, partner["id"]),
         "freigegeben")
    )
    db.commit()
    return int(cur.lastrowid)

def durchlauf(db: sqlite3.Connection, satz: str, antworten: Optional[list] = None) -> dict:
    """Ein Satz durch TÜR und SPEICHER.
    antworten: Liste von 'ja'/'nein'-Antworten (fuer den Prueflauf);
    ohne Liste fragt das Programm im Dialog (TUER, Regel: nie automatisch speichern)."""
    quelle_antworten = list(antworten) if antworten is not None else None
    def frage(text):
        if quelle_antworten is None:
            return input(text).strip().lower()
        if not quelle_antworten:
            raise RuntimeError("Pruefprogramm: erwartete TUER-Antwort fehlt.")
        return quelle_antworten.pop(0).strip().lower()
    protokoll = {"satz": satz, "erkannt": None, "zustand": None,
                 "meldung": None, "fakt_gespeichert": False, "fakt_id": None,
                 "beziehung_gespeichert": False, "beziehung_id": None}
    proposal = parse_sentence(satz)
    if proposal is None:
        protokoll["zustand"] = "nicht_erkannt"
        protokoll["meldung"] = "Nicht sicher erkannt. Rueckfrage noetig; nichts gespeichert."
        return protokoll
    protokoll["erkannt"] = proposal
    check = inspect_fact(db, proposal)
    protokoll["zustand"] = check["state"]
    protokoll["meldung"] = check["message"]
    if check["state"] == "widerspruch":
        return protokoll  # Widerspruch: Meldung, nichts speichern, auch keine Beziehung.
    if frage("Diesen einzelnen Befund dauerhaft anhaengen? (ja/nein): ") != "ja":
        return protokoll
    protokoll["fakt_id"] = save_fact(db, proposal)
    protokoll["fakt_gespeichert"] = True
    if check["state"] == "gerichtete_abhaengigkeit":
        if frage("Beziehung als eigenes Ding mit Herkunft anlegen? (ja/nein): ") == "ja":
            partner = finde_partner(db, proposal)
            if partner is None:
                raise RuntimeError("Beziehung angekuendigt, aber kein Partner gefunden.")
            protokoll["beziehung_id"] = save_beziehung(db, proposal, partner, protokoll["fakt_id"])
            protokoll["beziehung_gespeichert"] = True
    return protokoll

def show_history(db: sqlite3.Connection):
    rows = db.execute("SELECT * FROM facts ORDER BY id").fetchall()
    if not rows:
        print("Historie ist leer.")
    for r in rows:
        print(f'[{r["id"]}] {r["created_at"]} | {r["subject"]} | {r["polarity"]} | '
              f'{r["object"]} | {r["status"]} | Quelle: {r["source"]} | {r["original_text"]}')

def show_beziehungen(db: sqlite3.Connection):
    rows = db.execute("SELECT * FROM beziehungen ORDER BY id").fetchall()
    if not rows:
        print("Noch keine Beziehungen.")
    for r in rows:
        print(f'[{r["id"]}] {r["created_at"]} | {r["von"]} haengt ab von {r["zu"]} | '
              f'Status: {r["status"]} | Quelle: {r["quelle"]} | '
              f'entstanden_aus: {r["entstanden_aus"]}')

def main():
    db = connect()
    print("LUNA FORM 0.3 | regelbasierter Prototyp")
    print("Befehle: bestand, beziehungen, hilfe, ende")
    while True:
        try:
            line = input("\nDu > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        cmd = line.lower()
        if cmd in {"ende", "exit", "quit"}:
            break
        if cmd == "hilfe":
            print("Muster: 'X funktioniert ohne Y' / 'X funktioniert nicht ohne Y'.")
            print("Ein Satz allein bleibt unsicher. Erst das Gegenstueck ergibt eine")
            print("gerichtete Abhaengigkeit. Die Beziehung wird als eigenes Ding mit")
            print("Herkunft zu beiden Aussagen angelegt. Speichern nur nach 'ja'.")
            continue
        if cmd in {"bestand", "historie"}:
            show_history(db)
            continue
        if cmd == "beziehungen":
            show_beziehungen(db)
            continue
        prot = durchlauf(db, line)
        if prot["zustand"] == "nicht_erkannt":
            print("Luna > " + prot["meldung"])
            continue
        p = prot["erkannt"]
        print(f'Luna > {p["subject"]} / {p["polarity"]} / {p["object"]}')
        print(f'Luna > {prot["meldung"]}')
        if prot["zustand"] == "widerspruch":
            print("Luna > Ich melde den Widerspruch und speichere nichts.")
            continue
        if prot["fakt_gespeichert"]:
            print(f"Luna > Angehaengt als Eintrag {prot['fakt_id']}. "
                  f"Vorherige Eintraege bleiben erhalten.")
            if prot["beziehung_gespeichert"]:
                print(f"Luna > Beziehung {prot['beziehung_id']} angelegt: "
                      f"eigene Entitaet mit Herkunft zu beiden Originalaussagen.")
            elif prot["zustand"] == "gerichtete_abhaengigkeit":
                print("Luna > Beziehung nicht angelegt.")
        else:
            print("Luna > Nicht gespeichert.")
    db.close()
    print("Luna beendet.")

if __name__ == "__main__":
    main()

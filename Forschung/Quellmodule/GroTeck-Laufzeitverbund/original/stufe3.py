import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import stufe2

SPEICHER_DATEI = Path(__file__).resolve().parent / "winzling_speicher.sqlite3"

QUELLE_KATALOG = ("Interne Blaupause (Teil K, Punkt 29: "
                  "Spracheingabe, feste Stichwoerter, bei unbekanntem Wort "
                  "nachfragen und Zuordnung merken)")

STICHWOERTER_SEED = [
    ("auftrag", "Auftrag"),
    ("darlehen", "Darlehen"),
    ("beleg", "Beleg"),
    ("anfrage", "Anfrage"),
]


def jetzt():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def db_oeffnen():
    db = sqlite3.connect(str(SPEICHER_DATEI))
    db.executescript("""
        CREATE TABLE IF NOT EXISTS stichwoerter (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            stichwort TEXT NOT NULL,
            vorgangsart TEXT NOT NULL,
            status TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS spracheingaben (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            rohtext TEXT NOT NULL,
            vorgangsart TEXT NOT NULL,
            status TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL
        );
        CREATE TRIGGER IF NOT EXISTS stichwoerter_kein_update
        BEFORE UPDATE ON stichwoerter
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf stichwoerter ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS stichwoerter_kein_delete
        BEFORE DELETE ON stichwoerter
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf stichwoerter ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS spracheingaben_kein_update
        BEFORE UPDATE ON spracheingaben
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf spracheingaben ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS spracheingaben_kein_delete
        BEFORE DELETE ON spracheingaben
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf spracheingaben ist verboten (Regel 5).');
        END;
    """)
    db.commit()
    return db


def init(db):
    vorhanden = db.execute("SELECT COUNT(*) FROM stichwoerter").fetchone()[0]
    if vorhanden:
        print(f"Stichwoerter schon vorhanden ({vorhanden}) - nichts doppelt angehaengt.")
        return
    for wort, art in STICHWOERTER_SEED:
        db.execute(
            "INSERT INTO stichwoerter (erstellt_am, stichwort, vorgangsart, status, entstanden_aus) "
            "VALUES (?, ?, ?, 'bestätigt', ?)",
            (jetzt(), wort, art, QUELLE_KATALOG))
    db.commit()
    print(f"{len(STICHWOERTER_SEED)} Stichwoerter angehaengt (Quelle: Blaupause Teil K, Punkt 29).")


def stichwort_hinzufuegen(db, wort, art):
    db.execute(
        "INSERT INTO stichwoerter (erstellt_am, stichwort, vorgangsart, status, entstanden_aus) "
        "VALUES (?, ?, ?, 'beobachtet', 'gelernt aus Rueckfrage')",
        (jetzt(), wort.lower(), art))
    db.commit()
    print(f"Zuordnung gemerkt (Mitlernen): '{wort.lower()}' -> {art} (Status beobachtet)")


def erkenne(db, rohtext):
    roh = rohtext.lower()
    reihen = db.execute(
        "SELECT stichwort, vorgangsart FROM stichwoerter ORDER BY id").fetchall()
    for wort, art in reihen:
        if wort in roh:
            return art, wort
    return None, None


def eingabe(db, rohtext, antwort_ja=False):
    art, wort = erkenne(db, rohtext)
    if art is None:
        print(f"Unbekanntes Wort in: \"{rohtext}\"")
        print("Die Tuer fragt nach: Fuer welche Vorgangsart ist das? "
              "(--neu STICHWORT=VORGANGSART merkt sich die Zuordnung)")
        return
    print(f"Erkannt: Stichwort '{wort}' -> Vorgangsart '{art}'")
    soll = [r[0] for r in db.execute(
        "SELECT feld FROM pflichtfelder WHERE vorgangsart = ? ORDER BY position, id",
        (art,)).fetchall()]
    if soll:
        print("Stufe 2 greift - die Tuer fragt nach fehlenden Pflichtfeldern:")
        for f in soll:
            print(f"  - {f}?")
    else:
        print("Fuer diese Vorgangsart ist noch keine Pflichtfeldliste angehaengt - stufe2.py --add ...")
    if antwort_ja:
        db.execute(
            "INSERT INTO spracheingaben (erstellt_am, rohtext, vorgangsart, status, entstanden_aus) "
            "VALUES (?, ?, ?, 'beobachtet', 'Spracheingabe (Whisper lokal) -> Text -> Stichwort-Match')",
            (jetzt(), rohtext, art))
        db.commit()
        print("Nach Dennis' 'ja' angehaengt als Spracheingabe (append-only).")
    else:
        print("Nicht angehaengt (kein 'ja').")


def liste(db):
    print("Stichwoerter:")
    for r in db.execute("SELECT id, stichwort, vorgangsart, status FROM stichwoerter ORDER BY id"):
        print(f"  [{r[0]}] '{r[1]}' -> {r[2]} ({r[3]})")
    print("Spracheingaben:")
    for r in db.execute("SELECT id, erstellt_am, vorgangsart, substr(rohtext,1,60), status FROM spracheingaben ORDER BY id"):
        print(f"  [{r[0]}] {r[1]} | {r[2]} | \"{r[3]}...\" ({r[4]})")


def test(db):
    print("TEST: simulierte Whisper-Ausgabe (im Sandbox ohne Mikrofon direkt als Text):")
    eingabe(db, "Neuer Auftrag Kunde Mueller, Moebelmontage, Iserlohn, Freitag", antwort_ja=True)
    print()
    eingabe(db, "Ich habe eine Frage zum Darlehen", antwort_ja=False)
    print()
    eingabe(db, "bla bla tankstelle", antwort_ja=False)
    print()
    print("Trigger-Check (Regel 5):")
    for op in ("UPDATE stichwoerter SET stichwort='x' WHERE id=1",
               "DELETE FROM spracheingaben WHERE id=1"):
        try:
            db.execute(op)
            print(f"  FEHLER: {op.split()[0]} wurde NICHT blockiert!")
        except sqlite3.IntegrityError as e:
            print(f"  blockiert: {op.split()[0]} -> {e}")


def main():
    p = argparse.ArgumentParser(description="Stufe 3: Spracheingabe (Whisper lokal -> Text -> Stichwort -> Stufe 2)")
    p.add_argument("--init", action="store_true", help="Stichwortliste aus der Blaupause anhaengen")
    p.add_argument("--neu", metavar="STICHWORT=VORGANGSART", help="Zuordnung nach Rueckfrage merken (Mitlernen)")
    p.add_argument("--eingabe", metavar="TEXT", help="transkribierte Spracheingabe (Whisper-Ausgabe) verarbeiten")
    p.add_argument("--ja", action="store_true", help="mit --eingabe: Eintrag nach TUER-'ja' anhaengen")
    p.add_argument("--liste", action="store_true")
    p.add_argument("--test", action="store_true")
    args = p.parse_args()
    db = db_oeffnen()
    stufe2.speicher_oeffnen().close()
    if args.init:
        init(db)
    if args.neu:
        wort, _, art = args.neu.partition("=")
        stichwort_hinzufuegen(db, wort.strip(), art.strip())
    if args.eingabe is not None:
        eingabe(db, args.eingabe, antwort_ja=args.ja)
    if args.liste:
        liste(db)
    if args.test:
        test(db)
    if not any([args.init, args.neu, args.eingabe is not None, args.liste, args.test]):
        p.print_help()
    db.close()


if __name__ == "__main__":
    main()

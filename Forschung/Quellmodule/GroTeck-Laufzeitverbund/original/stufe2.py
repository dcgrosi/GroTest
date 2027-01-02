import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SPEICHER_DATEI = Path(__file__).resolve().parent / "winzling_speicher.sqlite3"

QUELLE_KATALOG = ("Interne Blaupause (Teil K, Baureihenfolge "
                  "Punkt 28 + Abschnitt 6: Auftragstabelle)")

PFLICHTFELDER_AUFTRAG = [
    "Datum", "Kunde", "Leistung", "Moebeltyp", "Wandbefestigung ja/nein",
    "Ort", "Termin", "geplante Zeit", "tatsaechliche Zeit", "Probleme",
    "Material", "Status", "entstanden_aus",
]


def jetzt():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def speicher_oeffnen():
    db = sqlite3.connect(str(SPEICHER_DATEI))
    db.executescript("""
        CREATE TABLE IF NOT EXISTS pflichtfelder (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            vorgangsart TEXT NOT NULL,
            feld TEXT NOT NULL,
            position INTEGER NOT NULL,
            status TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL
        );
        CREATE TRIGGER IF NOT EXISTS pflichtfelder_kein_update
        BEFORE UPDATE ON pflichtfelder
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf pflichtfelder ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS pflichtfelder_kein_delete
        BEFORE DELETE ON pflichtfelder
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf pflichtfelder ist verboten (Regel 5).');
        END;
    """)
    db.commit()
    return db


def init(db):
    vorhanden = db.execute(
        "SELECT COUNT(*) FROM pflichtfelder WHERE vorgangsart = 'Auftrag'").fetchone()[0]
    if vorhanden:
        print(f"Auftrag-Pflichtfelder schon vorhanden ({vorhanden} Felder) - nichts doppelt angehaengt.")
        return
    for i, feld in enumerate(PFLICHTFELDER_AUFTRAG, start=1):
        db.execute(
            "INSERT INTO pflichtfelder (erstellt_am, vorgangsart, feld, position, status, entstanden_aus) "
            "VALUES (?, 'Auftrag', ?, ?, 'bestätigt', ?)",
            (jetzt(), feld, i, QUELLE_KATALOG))
    db.commit()
    print(f"{len(PFLICHTFELDER_AUFTRAG)} Pflichtfelder fuer Vorgangsart 'Auftrag' angehaengt "
          f"(Quelle: Blaupause Teil K).")


def add(db, vorgangsart, feld):
    pos = db.execute(
        "SELECT COALESCE(MAX(position), 0) + 1 FROM pflichtfelder WHERE vorgangsart = ?",
        (vorgangsart,)).fetchone()[0]
    db.execute(
        "INSERT INTO pflichtfelder (erstellt_am, vorgangsart, feld, position, status, entstanden_aus) "
        "VALUES (?, ?, ?, ?, 'beobachtet', 'Session-Chat: Dennis gibt das Feld vor')",
        (jetzt(), vorgangsart, feld, pos))
    db.commit()
    print(f"Angehaengt: [{vorgangsart}] {feld} (Position {pos}, Status beobachtet)")


def liste(db):
    reihen = db.execute(
        "SELECT vorgangsart, position, feld, status, id FROM pflichtfelder "
        "ORDER BY vorgangsart, position, id").fetchall()
    if not reihen:
        print("Keine Pflichtfelder gespeichert.")
        return
    art = None
    for v, pos, feld, status, fid in reihen:
        if v != art:
            art = v
            print(f"\n{art}:")
        print(f"  [{fid}] {pos}. {feld} ({status})")


def pruefe(db, vorgangsart, gegeben):
    soll = [r[0] for r in db.execute(
        "SELECT feld FROM pflichtfelder WHERE vorgangsart = ? ORDER BY position, id",
        (vorgangsart,)).fetchall()]
    if not soll:
        print(f"Fuer Vorgangsart '{vorgangsart}' ist noch keine Pflichtfeldliste angehaengt.")
        return
    fehlt = [f for f in soll if f not in gegeben]
    print(f"Vorgangsart: {vorgangsart}")
    print(f"Gegeben: {', '.join(gegeben) if gegeben else '(nichts)'}")
    if fehlt:
        print("Die Tuer fragt nach (Regel 19: nachfragen, nicht raten):")
        for f in fehlt:
            print(f"  - {f}?")
    else:
        print("Alle Pflichtfelder liegen vor. Die Tuer laesst den Vorgang durch.")


def test(db):
    print("TESTFRAGE (aus dem Katalog, W-141/BG-P-198):")
    print('  "Was muesste ich fuer diese konkrete Moebelmontage wissen?"')
    print()
    print("Beispiel-Vorgang: Kunde und Leistung sind eingetragen, der Rest fehlt.")
    pruefe(db, "Auftrag", ["Kunde", "Leistung"])
    print()
    print("Trigger-Check (Regel 5): UPDATE und DELETE auf pflichtfelder muessen scheitern.")
    for op in ("UPDATE pflichtfelder SET feld='x' WHERE id=1",
               "DELETE FROM pflichtfelder WHERE id=1"):
        try:
            db.execute(op)
            print(f"  FEHLER: {op.split()[0]} wurde NICHT blockiert!")
        except sqlite3.IntegrityError as e:
            print(f"  blockiert: {op.split()[0]} -> {e}")


def main():
    p = argparse.ArgumentParser(description="Stufe 2: Pflichtfeldlisten (die halbe Tuer)")
    p.add_argument("--init", action="store_true", help="Auftrag-Pflichtfelder aus der Blaupause anhaengen")
    p.add_argument("--add", nargs=2, metavar=("VORGANGSART", "FELD"), help="Pflichtfeld anhaengen")
    p.add_argument("--liste", action="store_true", help="alle Pflichtfeldlisten zeigen")
    p.add_argument("--pruefe", nargs="+", metavar="VORGANGSART", help="VORGANGSART [FELD ...] - fehlende Felder nachfragen")
    p.add_argument("--test", action="store_true", help="Moebelmontage-Testfrage + Trigger-Check")
    args = p.parse_args()
    db = speicher_oeffnen()
    if args.init:
        init(db)
    if args.add:
        add(db, args.add[0], args.add[1])
    if args.liste:
        liste(db)
    if args.pruefe:
        pruefe(db, args.pruefe[0], args.pruefe[1:])
    if args.test:
        test(db)
    if not any([args.init, args.add, args.liste, args.pruefe, args.test]):
        p.print_help()
    db.close()


if __name__ == "__main__":
    main()
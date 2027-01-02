import argparse
import re
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SPEICHER_DATEI = Path(__file__).resolve().parent / "winzling_speicher.sqlite3"

QUELLE_KATALOG = ("Interne Blaupause (Teil K, Abschnitt 2: "
                  "Datenobjekte EINTRAG/ZIEL/LUeCKE/AKTION/EVIDENZ + Regeln 1,6,7,9,10; "
                  "Hardetest 6 Zustaende: Session-Chat Dennis)")

ZUSTAENDE = ["beobachtet", "vermutet", "unbestätigt", "bestätigt", "unsicher",
             "widersprüchlich", "veraltet", "widerlegt", "verworfen", "abgeleitet",
             "fehlend", "ausreichend", "kontextabhängig"]

WIRKUNGEN = ["bestätigt", "ergänzt", "präzisiert", "widerspricht",
             "macht veraltet", "wird verworfen"]

WIRKUNG_ZUSTAND = {"bestätigt": "bestätigt", "ergänzt": None, "präzisiert": None,
                   "widerspricht": "widersprüchlich", "macht veraltet": "veraltet",
                   "wird verworfen": "verworfen"}

MODUS_AUSREICHEND = {"grob": {"bestätigt", "unsicher", "beobachtet"},
                     "fest": {"bestätigt"},
                     "langfristig": {"bestätigt"}}


def jetzt():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def db_oeffnen(datei=None):
    db = sqlite3.connect(str(datei or SPEICHER_DATEI))
    db.executescript("""
        CREATE TABLE IF NOT EXISTS wissen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            aussage TEXT NOT NULL,
            zustand TEXT NOT NULL,
            quelle TEXT NOT NULL,
            gilt_unter TEXT NOT NULL DEFAULT '',
            entstanden_aus TEXT NOT NULL DEFAULT ''
        );
        CREATE TRIGGER IF NOT EXISTS wissen_kein_update
        BEFORE UPDATE ON wissen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf wissen ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS wissen_kein_delete
        BEFORE DELETE ON wissen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf wissen ist verboten (Regel 5).');
        END;
        CREATE TABLE IF NOT EXISTS ziele (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            beschreibung TEXT NOT NULL,
            braucht TEXT NOT NULL,
            modus TEXT NOT NULL DEFAULT 'grob',
            status TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL DEFAULT ''
        );
        CREATE TRIGGER IF NOT EXISTS ziele_kein_update
        BEFORE UPDATE ON ziele
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf ziele ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS ziele_kein_delete
        BEFORE DELETE ON ziele
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf ziele ist verboten (Regel 5).');
        END;
        CREATE TABLE IF NOT EXISTS luecken (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            gesucht TEXT NOT NULL,
            ziel_id INTEGER NOT NULL,
            wichtigkeit TEXT NOT NULL DEFAULT 'mittel',
            zustand TEXT NOT NULL DEFAULT 'fehlend',
            entstanden_aus TEXT NOT NULL DEFAULT ''
        );
        CREATE TRIGGER IF NOT EXISTS luecken_kein_update
        BEFORE UPDATE ON luecken
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf luecken ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS luecken_kein_delete
        BEFORE DELETE ON luecken
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf luecken ist verboten (Regel 5).');
        END;
        CREATE TABLE IF NOT EXISTS aktionen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            beschreibung TEXT NOT NULL,
            schliesst_luecken TEXT NOT NULL DEFAULT '',
            erwarteter_nutzen TEXT NOT NULL DEFAULT 'mittel',
            aufwand TEXT NOT NULL DEFAULT 'mittel',
            status TEXT NOT NULL DEFAULT 'vorgeschlagen',
            entstanden_aus TEXT NOT NULL DEFAULT ''
        );
        CREATE TRIGGER IF NOT EXISTS aktionen_kein_update
        BEFORE UPDATE ON aktionen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf aktionen ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS aktionen_kein_delete
        BEFORE DELETE ON aktionen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf aktionen ist verboten (Regel 5).');
        END;
        CREATE TABLE IF NOT EXISTS evidenzen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            wissen_id INTEGER NOT NULL,
            quelle TEXT NOT NULL,
            aussage TEXT NOT NULL,
            wirkung TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL DEFAULT ''
        );
        CREATE TRIGGER IF NOT EXISTS evidenzen_kein_update
        BEFORE UPDATE ON evidenzen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf evidenzen ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS evidenzen_kein_delete
        BEFORE DELETE ON evidenzen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf evidenzen ist verboten (Regel 5).');
        END;
    """)
    db.commit()
    return db


def wissen_hinzufuegen(db, aussage, zustand, quelle, gilt_unter="", entstanden_aus="", ja=False):
    if not ja:
        print(f"Nicht angehaengt (kein 'ja'): WISSEN '{aussage[:60]}' (Zustand {zustand}, Quelle {quelle})")
        return None
    cur = db.execute(
        "INSERT INTO wissen (erstellt_am, aussage, zustand, quelle, gilt_unter, entstanden_aus) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (jetzt(), aussage, zustand, quelle, gilt_unter, entstanden_aus or QUELLE_KATALOG))
    db.commit()
    print(f"Angehaengt: WISSEN [{cur.lastrowid}] '{aussage[:60]}' | Zustand {zustand} | Quelle {quelle}"
          + (f" | gilt_unter: {gilt_unter}" if gilt_unter else ""))
    return cur.lastrowid


def evidenz_hinzufuegen(db, wissen_id, wirkung, quelle, aussage, ja=False):
    if not ja:
        print(f"Nicht angehaengt (kein 'ja'): EVIDENZ auf WISSEN {wissen_id} ({wirkung})")
        return None
    cur = db.execute(
        "INSERT INTO evidenzen (erstellt_am, wissen_id, quelle, aussage, wirkung, entstanden_aus) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (jetzt(), wissen_id, quelle, aussage, wirkung, QUELLE_KATALOG))
    db.commit()
    print(f"Angehaengt: EVIDENZ [{cur.lastrowid}] auf WISSEN {wissen_id}: {wirkung} | {aussage[:50]} | Quelle {quelle}")
    return cur.lastrowid


def ziel_anlegen(db, beschreibung, braucht, modus, ja=False):
    if not ja:
        print(f"Nicht angehaengt (kein 'ja'): ZIEL '{beschreibung}'")
        return None
    cur = db.execute(
        "INSERT INTO ziele (erstellt_am, beschreibung, braucht, modus, status, entstanden_aus) "
        "VALUES (?, ?, ?, ?, 'aktiv', ?)",
        (jetzt(), beschreibung, braucht, modus, QUELLE_KATALOG))
    db.commit()
    print(f"Angehaengt: ZIEL [{cur.lastrowid}] '{beschreibung}' | braucht: {braucht} | Modus {modus}")
    return cur.lastrowid


def luecke_anlegen(db, ziel_id, gesucht, wichtigkeit="mittel", zustand="fehlend", ja=False):
    if not ja:
        print(f"Nicht angehaengt (kein 'ja'): LUeCKE '{gesucht}' fuer ZIEL {ziel_id}")
        return None
    cur = db.execute(
        "INSERT INTO luecken (erstellt_am, gesucht, ziel_id, wichtigkeit, zustand, entstanden_aus) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (jetzt(), gesucht, ziel_id, wichtigkeit, zustand, QUELLE_KATALOG))
    db.commit()
    print(f"Angehaengt: LUeCKE [{cur.lastrowid}] '{gesucht}' fuer ZIEL {ziel_id} | Zustand {zustand}")
    return cur.lastrowid


def aktion_anlegen(db, beschreibung, luecke_ids="", nutzen="mittel", aufwand="mittel", ja=False):
    if not ja:
        print(f"Nicht angehaengt (kein 'ja'): AKTION '{beschreibung}'")
        return None
    cur = db.execute(
        "INSERT INTO aktionen (erstellt_am, beschreibung, schliesst_luecken, erwarteter_nutzen, aufwand, status, entstanden_aus) "
        "VALUES (?, ?, ?, ?, ?, 'vorgeschlagen', ?)",
        (jetzt(), beschreibung, luecke_ids, nutzen, aufwand, QUELLE_KATALOG))
    db.commit()
    print(f"Angehaengt: AKTION [{cur.lastrowid}] '{beschreibung}' | Nutzen {nutzen} | Aufwand {aufwand}")
    return cur.lastrowid


def effektiver_zustand(db, wissen_id):
    row = db.execute("SELECT zustand FROM wissen WHERE id = ?", (wissen_id,)).fetchone()
    if not row:
        return None
    z = row[0]
    for (wirkung,) in db.execute(
            "SELECT wirkung FROM evidenzen WHERE wissen_id = ? ORDER BY id", (wissen_id,)):
        z = WIRKUNG_ZUSTAND.get(wirkung, z) or z
    return z


def wissensgeschichte(db, wissen_id):
    row = db.execute("SELECT aussage, zustand, quelle, erstellt_am, gilt_unter FROM wissen WHERE id = ?",
                     (wissen_id,)).fetchone()
    if not row:
        print(f"WISSEN {wissen_id} nicht vorhanden.")
        return
    print(f"WISSEN [{wissen_id}] '{row[0]}' | initialer Zustand: {row[1]} | Quelle: {row[2]} | {row[3]}")
    for e in db.execute("SELECT id, wirkung, aussage, quelle, erstellt_am FROM evidenzen "
                        "WHERE wissen_id = ? ORDER BY id", (wissen_id,)):
        print(f"  EVIDENZ [{e[0]}] {e[1]}: '{e[2]}' (Quelle {e[3]}, {e[4]})")
    print(f"  effektiver Zustand JETZT: {effektiver_zustand(db, wissen_id)}")


def finde_wissen(db, begriff):
    return db.execute(
        "SELECT id, aussage, zustand, quelle, gilt_unter FROM wissen "
        "WHERE aussage LIKE ? ORDER BY id", (f"%{begriff}%",)).fetchall()


def zahlen_in(text):
    return sorted({float(m.replace(",", ".")) for m in re.findall(r"\d+(?:[.,]\d+)?", text)})


def pruefe(db, ziel_id, ja=False):
    ziel = db.execute("SELECT beschreibung, braucht, modus FROM ziele WHERE id = ?", (ziel_id,)).fetchone()
    if not ziel:
        print(f"ZIEL {ziel_id} nicht vorhanden.")
        return False
    beschreibung, braucht, modus = ziel
    print(f"NAVIGATOR prueft ZIEL [{ziel_id}] '{beschreibung}' (Modus {modus}, braucht: {braucht})")
    benoetigt = [b.strip() for b in re.split(r",\s+", braucht) if b.strip()]
    luecken_ids = []
    ausreichend_modus = MODUS_AUSREICHEND.get(modus, {"bestätigt"})
    stop = True
    for begriff in benoetigt:
        reihen = finde_wissen(db, begriff)
        aktive = [(r[0], r[1], r[3], r[4]) for r in reihen
                  if effektiver_zustand(db, r[0]) not in ("veraltet", "verworfen", "widerlegt")]
        if not aktive:
            print(f"  {begriff}: FEHLEND -> Wissensluecke")
            stop = False
            lid = luecke_anlegen(db, ziel_id, begriff, zustand="fehlend", ja=ja)
            if lid:
                luecken_ids.append(lid)
            continue
        zustände = [(r[0], effektiver_zustand(db, r[0])) for r in aktive]
        werte = sorted({v for r in aktive for v in zahlen_in(r[1])})
        kontext = {r[3] for r in aktive if r[3]}
        if len(werte) > 1:
            if len(kontext) > 1:
                print(f"  {begriff}: WIDERSPRUECHLICH ({werte}) - aber kontextualisierbar "
                      f"(Regel 7: aufspalten statt Mittelwert; nichts wird geloescht)")
            else:
                print(f"  {begriff}: WIDERSPRUECHLICH ({werte}) - Konflikt! Keine Mittelung, Quellen pruefen")
            stop = False
            lid = luecke_anlegen(db, ziel_id, begriff, zustand="widersprüchlich", ja=ja)
            if lid:
                luecken_ids.append(lid)
            continue
        best = zustände[0][1]
        if best in ausreichend_modus:
            print(f"  {begriff}: Zustand '{best}' - fuer Modus '{modus}' AUSREICHEND (Regel 9)")
        elif best == "unsicher":
            print(f"  {begriff}: unsicher (Schätzung) - fuer Modus '{modus}' NICHT ausreichend "
                  f"(grob ja, fest nein - zielabhaengig)")
            stop = False
            lid = luecke_anlegen(db, ziel_id, begriff, zustand="unsicher", ja=ja)
            if lid:
                luecken_ids.append(lid)
        else:
            print(f"  {begriff}: Zustand '{best}' - fuer Modus '{modus}' nicht ausreichend")
            stop = False
            lid = luecke_anlegen(db, ziel_id, begriff, zustand=best, ja=ja)
            if lid:
                luecken_ids.append(lid)
    if stop:
        print("  WISSENSZUSTAND AUSREICHEND -> STOP (Regel 10: Stopp ist ein gueltiger Zustand)")
        return True
    akts = db.execute("SELECT id, beschreibung, erwarteter_nutzen, aufwand FROM aktionen "
                      "WHERE status = 'vorgeschlagen' ORDER BY id").fetchall()
    if akts:
        print("  naechste Aktionen (Vorschlaege, Tuer entscheidet):")
        for a in akts:
            print(f"    AKTION [{a[0]}] {a[1]} | Nutzen {a[2]} | Aufwand {a[3]}")
    else:
        print("  keine Aktionen hinterlegt - Tuer fragt: Fotos pruefen / aehnliche Auftraege / Schaetzung?")
    print("  -> weiter (nein-Zweig der Schleife: K' noch nicht ausreichend)")
    return False


def liste(db):
    for t in ("wissen", "ziele", "luecken", "aktionen", "evidenzen"):
        n = db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t}: {n} Eintraege (append-only)")
    for r in db.execute("SELECT id, substr(aussage,1,55), zustand, quelle FROM wissen ORDER BY id"):
        eff = effektiver_zustand(db, r[0])
        print(f"  W[{r[0]}] {r[1]} | initial {r[2]} -> effektiv {eff} | {r[3]}")


def test():
    tmp = Path(tempfile.mkdtemp(prefix="stufe6-test-")) / "test.sqlite3"
    db = db_oeffnen(tmp)
    print("Härtetest Stufe 6 auf frischer Test-Kopie:", tmp)
    ok = True

    def check(name, bedingung):
        nonlocal ok
        print(f"  [{'PASS' if bedingung else 'FAIL'}] {name}")
        ok = ok and bedingung

    z_grob = ziel_anlegen(db, "Kunden groben Preis nennen", "arbeitszeit, material, anfahrt", "grob", ja=True)
    z_fest = ziel_anlegen(db, "verbindlichen Festpreis garantieren", "arbeitszeit", "fest", ja=True)

    print("Fall 1: Wissen fehlt")
    stop = pruefe(db, z_grob, ja=True)
    check("Fall 1: kein STOP, Luecke arbeitszeit angelegt",
          not stop and db.execute("SELECT COUNT(*) FROM luecken WHERE gesucht='arbeitszeit'").fetchone()[0] == 1)

    print("Fall 2: Wissen unsicher (Schätzung)")
    w1 = wissen_hinzufuegen(db, "Arbeitszeit Möbelmontage ≈ 3 h", "unsicher", "3 aehnliche Auftraege", ja=True)
    z_grob2 = ziel_anlegen(db, "grobe Schaetzung nennen", "arbeitszeit", "grob", ja=True)
    check("Fall 2a: Modus grob -> unsicher reicht -> STOP (Regel 9)", pruefe(db, z_grob2, ja=False))
    check("Fall 2b: Modus fest -> NICHT STOP (unsicher reicht nicht)", not pruefe(db, z_fest, ja=False))

    print("Fall 3: widersprüchlich (Hersteller 2h / eigene 4,2h / neue 3,7h) - kein Mittelwert, nichts geloescht")
    n_vorher = db.execute("SELECT COUNT(*) FROM wissen").fetchone()[0]
    wissen_hinzufuegen(db, "Arbeitszeit laut Hersteller: 2 h", "beobachtet", "Hersteller", gilt_unter="Idealbedingungen, reine Montage", ja=True)
    wissen_hinzufuegen(db, "Arbeitszeit eigene Erfahrung: 4,2 h", "beobachtet", "eigene Auftraege", gilt_unter="reale Bedingungen inkl. Anpassungen", ja=True)
    wissen_hinzufuegen(db, "Arbeitszeit Durchschnitt neue Auftraege: 3,7 h", "unsicher", "20 Auftraege 2027", ja=True)
    pruefe(db, z_fest, ja=True)
    n_nachher = db.execute("SELECT COUNT(*) FROM wissen").fetchone()[0]
    check("Fall 3: alle drei Quellen bleiben erhalten (nichts geloescht/averaged)", n_nachher == n_vorher + 3)
    check("Fall 3: widerspruechliche Luecke erkannt",
          db.execute("SELECT COUNT(*) FROM luecken WHERE zustand='widersprüchlich'").fetchone()[0] >= 1)

    print("Fall 4: veraltet (2026: 3h -> 2027: 3,8h); alter Eintrag bleibt, Status aendert sich via EVIDENZ")
    w_alt = db.execute("SELECT id FROM wissen WHERE aussage LIKE '%3 h%' ORDER BY id LIMIT 1").fetchone()[0]
    evidenz_hinzufuegen(db, w_alt, "macht veraltet", "20 vergleichbare Auftraege 2027", "≈ 3,8 h realistisch", ja=True)
    wissen_hinzufuegen(db, "Arbeitszeit Möbelmontage ≈ 3,8 h", "bestätigt", "20 Auftraege 2027", entstanden_aus=str(w_alt), ja=True)
    check("Fall 4: alter Eintrag effektiv 'veraltet'", effektiver_zustand(db, w_alt) == "veraltet")
    wissensgeschichte(db, w_alt)

    print("Fall 5: kontextabhaengig aufspalten (klein/normal/komplex), Original bleibt")
    wissen_hinzufuegen(db, "Möbelmontage klein ≈ 2,1 h", "bestätigt", "Erfahrung", gilt_unter="klein", ja=True)
    wissen_hinzufuegen(db, "Möbelmontage normal ≈ 3,4 h", "bestätigt", "Erfahrung", gilt_unter="normal", ja=True)
    wissen_hinzufuegen(db, "Möbelmontage komplex ≈ 5,0 h", "bestätigt", "Erfahrung", gilt_unter="komplex", ja=True)
    z_kompl = ziel_anlegen(db, "komplexen Auftrag kalkulieren", "komplex", "fest", ja=True)
    check("Fall 5: kontextZeile 'komplex' wird gefunden und reicht fuer fest", pruefe(db, z_kompl, ja=False))

    print("Fall 6: ausreichend -> STOP (Regel 9/10)")
    z_all = ziel_anlegen(db, "groben Preis mit allen Infos", "3,8", "grob", ja=True)
    check("Fall 6: STOP wenn genug bekannt", pruefe(db, z_all, ja=False))

    print("Härtetest Falsch-Info: W04 'sehr überzeugend' aber unbestätigt -> zaehlt nicht, ohne 'ja' nicht gespeichert")
    w04 = wissen_hinzufuegen(db, "Arbeitszeit Montage dauert nur 2,5 h (laut Kollegen, sehr ueberzeugend)", "unbestätigt", "Kollege", ja=True)
    z_falsch = ziel_anlegen(db, "Festpreis nur auf Basis der 2,5-h-Angabe", "2,5", "fest", ja=True)
    check("Falsch-Info: unbestätigt reicht nicht fuer Modus fest", not pruefe(db, z_falsch, ja=False))
    n_ev = db.execute("SELECT COUNT(*) FROM evidenzen").fetchone()[0]
    evidenz_hinzufuegen(db, w04, "bestätigt", "ueberzeugender Kollege", "stimmt angeblich", ja=False)
    check("Falsch-Info: Evidenz ohne 'ja' NICHT gespeichert (Tuer-Prinzip)",
          db.execute("SELECT COUNT(*) FROM evidenzen").fetchone()[0] == n_ev)
    check("Regel 6: neu schlaegt nicht automatisch alt (Zustand bleibt unbestätigt)",
          effektiver_zustand(db, w04) == "unbestätigt")

    print("Trigger-Check (append-only, Regel 1):")
    aktion_anlegen(db, "Fotos auswerten", nutzen="hoch", aufwand="gering", ja=True)
    for t in ("wissen", "ziele", "luecken", "aktionen", "evidenzen"):
        for op in (f"UPDATE {t} SET erstellt_am='x' WHERE id=1", f"DELETE FROM {t} WHERE id=1"):
            try:
                db.execute(op)
                check(f"Trigger {op.split()[0]} {t}", False)
            except sqlite3.IntegrityError:
                check(f"Trigger blockiert {op.split()[0]} auf {t}", True)
    db.close()
    print("GESAMT:", "ALLE PASS" if ok else "FEHLER")
    return ok


def main():
    p = argparse.ArgumentParser(description="Stufe 6: Wissenszustands-Navigator (Luecke/Ziel/Aktion/Evidenz, zielabhaengig, STOP)")
    p.add_argument("--wissen", metavar="TEXT", help="Wissen-Eintrag (Aussage)")
    p.add_argument("--zustand", metavar="Z", default="beobachtet", help="Zustand aus Katalog")
    p.add_argument("--quelle", metavar="Q", default="Session-Chat")
    p.add_argument("--gilt-unter", metavar="B", default="")
    p.add_argument("--aus", metavar="IDS", default="", help="entstanden_aus (IDs)")
    p.add_argument("--evidenz", metavar="W_ID", type=int, help="Evidenz auf WISSEN-ID")
    p.add_argument("--wirkung", metavar="W", default="bestätigt")
    p.add_argument("--aussage", metavar="T", default="")
    p.add_argument("--ziel", metavar="TEXT", help="neues Ziel anlegen")
    p.add_argument("--braucht", metavar="a,b,c", default="", help="benoetigte Begriffe, getrennt durch ', ' (Komma+Leerzeichen)")
    p.add_argument("--modus", metavar="grob|fest|langfristig", default="grob")
    p.add_argument("--luecke", metavar="ZIEL_ID", type=int, help="Luecke anlegen fuer ZIEL-ID")
    p.add_argument("--gesucht", metavar="T", default="")
    p.add_argument("--aktion", metavar="TEXT", help="Aktion anlegen")
    p.add_argument("--nutzen", default="mittel")
    p.add_argument("--aufwand", default="mittel")
    p.add_argument("--pruefe", metavar="ZIEL_ID", type=int, help="Navigator laufen lassen")
    p.add_argument("--geschichte", metavar="W_ID", type=int, help="Wissensgeschichte eines WISSEN-Eintrags")
    p.add_argument("--liste", action="store_true")
    p.add_argument("--ja", action="store_true", help="TÜR-'ja': anhaengen erlaubt")
    p.add_argument("--test", action="store_true", help="Härtetest (6 Zustaende + Falsch-Info) auf Test-Kopie")
    args = p.parse_args()
    if args.test:
        raise SystemExit(0 if test() else 1)
    db = db_oeffnen()
    if args.wissen:
        if args.zustand not in ZUSTAENDE:
            raise SystemExit(f"Unbekannter Zustand '{args.zustand}'. Katalog: {', '.join(ZUSTAENDE)}")
        wissen_hinzufuegen(db, args.wissen, args.zustand, args.quelle, args.gilt_unter, args.aus, ja=args.ja)
    if args.evidenz:
        if args.wirkung not in WIRKUNGEN:
            raise SystemExit(f"Unbekannte Wirkung '{args.wirkung}'. Erlaubt: {', '.join(WIRKUNGEN)}")
        evidenz_hinzufuegen(db, args.evidenz, args.wirkung, args.quelle, args.aussage or args.quelle, ja=args.ja)
    if args.ziel:
        ziel_anlegen(db, args.ziel, args.braucht, args.modus, ja=args.ja)
    if args.luecke:
        luecke_anlegen(db, args.luecke, args.gesucht or "unbekannt", ja=args.ja)
    if args.aktion:
        aktion_anlegen(db, args.aktion, nutzen=args.nutzen, aufwand=args.aufwand, ja=args.ja)
    if args.pruefe:
        pruefe(db, args.pruefe, ja=args.ja)
    if args.geschichte:
        wissensgeschichte(db, args.geschichte)
    if args.liste:
        liste(db)
    if not any([args.wissen, args.evidenz, args.ziel, args.luecke, args.aktion, args.pruefe, args.geschichte, args.liste]):
        p.print_help()
    db.close()


if __name__ == "__main__":
    main()

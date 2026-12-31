"""Isolierte Gegenproben der öffentlichen Einzelmodule."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from luna_datum import datum_lesen
from fragen import FELD_FRAGEN
from modul_ubu_lernen import verstehe, verarbeite
from blitz import nutze

def tests():
    n=0
    def check(name, ok):
        nonlocal n
        if not ok:
            raise AssertionError(name)
        n+=1
        print("PASS | "+name)
    check("Datum Deutsch", datum_lesen("31.12.2026")==date(2026,12,31))
    check("Ungültiges Datum offen", datum_lesen("2026-02-29") is None)
    check("Jahresende", datum_lesen("Ende 2027")==date(2027,12,31))
    check("Schaltjahr", datum_lesen("2028-02-29")==date(2028,2,29))
    check("13 Feldfragen", len(FELD_FRAGEN)==13)
    check("Unmarkierte Aussage", verstehe("unmarkierte Aussage") is None)
    check("UBU drei Felder", verarbeite(verstehe("Lerne: A | kennt | B"))["luna_lernvorschlag"]=={"von":"A","wort":"kennt","wert":"B"})
    check("UBU unvollständig",verarbeite(verstehe("Lerne: A | B"))["luna_lernvorschlag"] is None)
    with TemporaryDirectory() as d:
        p=Path(d)/"journal.jsonl"
        edges=[["A","bezieht sich auf","B"],["B","bezieht sich auf","C"]]
        meld=[(edges[0],"bestätigt","Test"),(edges[1],"bestätigt","Test")]
        z=nutze(p,"T1","synthetisch","A","C",edges,meld)
        check("Bestätigte Kette", z["nachher"]["aufwand"]==0)
        check("Wiederholung identisch", nutze(p,"T1","synthetisch","A","C",edges,meld)==z)
        check("Nur ein Journaleintrag",len(p.read_text().splitlines())==1)
        z2=nutze(p,"T2","synthetisch","A","C",edges,[(edges[1],"widerlegt","Test")])
        check("Widerspruch stoppt",z2["nachher"]["aufwand"] is None)
    print(f"{n} PASS / 0 FAIL")

if __name__=="__main__":
    tests()

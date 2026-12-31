"""GroDenKi | BeziehungsSuchkern 0.1 | 09.12.2026
Separater Sandkasten, nicht DenKi-Schema 2. Kein Netzwerkzugriff.
Beziehungen sind adressierbare Objekte. Jedes Objekt trägt DENNIS als Wurzel.
Wurzelbezug ist eine eigene Rolle, kein fachlicher Beleg und keine rekursive
Erzeugung neuer Wurzelbeziehungen. Keine automatische Wissensfreigabe.
Start: python GroDenKiBeziehungsSuchkern.py --test
"""
import argparse
from collections import deque
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
import tempfile

WURZEL = 'DENNIS'


def zeit():
    return datetime.now(timezone.utc).isoformat()


def norm(text):
    return str(text or '').lower().replace('ä','ae').replace('ö','oe').replace('ü','ue').replace('ß','ss')


class Suchkern:
    def __init__(self, pfad):
        self.db = sqlite3.connect(pfad)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        tabellen = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tabellen and tabellen != {'gro_objekt'}:
            self.db.close()
            raise ValueError('Fremdes Speicherschema: nichts geändert')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS gro_objekt(
          kennung TEXT PRIMARY KEY, art TEXT NOT NULL CHECK(art IN ('Punkt','Beziehung')),
          name TEXT NOT NULL, beschreibung TEXT NOT NULL, quelle TEXT NOT NULL,
          status TEXT NOT NULL CHECK(status IN ('offen','bestätigt','abgehakt')),
          wurzel TEXT NOT NULL REFERENCES gro_objekt(kennung),
          a TEXT REFERENCES gro_objekt(kennung), b TEXT REFERENCES gro_objekt(kennung),
          rueckbezug TEXT NOT NULL, zeitpunkt TEXT NOT NULL,
          CHECK((art='Punkt' AND a IS NULL AND b IS NULL) OR
                (art='Beziehung' AND a IS NOT NULL AND b IS NOT NULL AND a<>b))
        );
        CREATE TRIGGER IF NOT EXISTS gro_nicht_aendern BEFORE UPDATE ON gro_objekt
          BEGIN SELECT RAISE(ABORT,'Nur anhängen'); END;
        CREATE TRIGGER IF NOT EXISTS gro_nicht_loeschen BEFORE DELETE ON gro_objekt
          BEGIN SELECT RAISE(ABORT,'Nur anhängen'); END;
        ''')
        self.punkt(WURZEL, 'Dennis, der Mensch', 'Menschlicher Ausgangspunkt', 'Sandkasten: Dennis, Auftrag 09.12.2026', 'bestätigt')

    def schliessen(self):
        self.db.close()

    def _eintrag(self, kennung, art, name, beschreibung, quelle, status, a=None, b=None, rueckbezug=''):
        if not kennung or not name or not quelle:
            raise ValueError('Kennung, Name und Herkunft sind Pflicht')
        if status not in ('offen','bestätigt','abgehakt'):
            raise ValueError('Ungültiger Status')
        daten=(kennung,art,name,beschreibung,quelle,status,WURZEL,a,b,rueckbezug)
        alt=self.db.execute('SELECT kennung,art,name,beschreibung,quelle,status,wurzel,a,b,rueckbezug FROM gro_objekt WHERE kennung=?',(kennung,)).fetchone()
        if alt is not None:
            if tuple(alt)!=daten:
                raise ValueError('Kennung belegt: Original bleibt erhalten; neue Fassung nötig')
            return False
        with self.db:
            self.db.execute('INSERT INTO gro_objekt VALUES(?,?,?,?,?,?,?,?,?,?,?)',daten+(zeit(),))
        return True

    def punkt(self, kennung, name, beschreibung, quelle, status='offen'):
        return self._eintrag(kennung,'Punkt',name,beschreibung,quelle,status)

    def beziehung(self, kennung, a, b, name, rueckbezug, beschreibung, quelle, status='offen'):
        if not rueckbezug:
            raise ValueError('Rückbezug fehlt')
        if a==b or kennung in (a,b):
            raise ValueError('Selbstbezug in dieser Probe nicht zugelassen')
        return self._eintrag(kennung,'Beziehung',name,beschreibung,quelle,status,a,b,rueckbezug)

    def objekt(self, kennung):
        r=self.db.execute('SELECT * FROM gro_objekt WHERE kennung=?',(kennung,)).fetchone()
        return dict(r) if r else None

    def alle(self):
        return [dict(r) for r in self.db.execute('SELECT * FROM gro_objekt ORDER BY kennung')]

    def suche(self, frage):
        q=norm(frage).strip()
        if not q:
            return []
        ergebnis=[]
        for o in self.alle():
            if o['status']=='abgehakt': continue
            if q in norm(o['name']+' '+o['kennung']): art='Name'
            elif q in norm(o['beschreibung']+' '+o['quelle']+' '+o['rueckbezug']): art='Sinn (Texttreffer)'
            else: continue
            ergebnis.append({'kennung':o['kennung'],'name':o['name'],'treffer':art,'quelle':o['quelle'],'status':o['status'],'wurzel':o['wurzel']})
        return ergebnis

    def weg(self, start, ziel, *, fachlich=False, nur_bestaetigt=False):
        obj={o['kennung']:o for o in self.alle() if o['status']!='abgehakt' and (not nur_bestaetigt or o['status']=='bestätigt')}
        if start not in obj or ziel not in obj: return []
        g={k:set() for k in obj}
        def kante(a,b):
            if a in g and b in g: g[a].add(b);g[b].add(a)
        for k,o in obj.items():
            if not fachlich and k!=WURZEL: kante(k,o['wurzel'])
            if o['art']=='Beziehung' and (not fachlich or WURZEL not in (o['a'],o['b'])):
                # Ein unvollständiger Bezug wird nicht als fachlicher Weg verwendet.
                if o['a'] in obj and o['b'] in obj:
                    kante(k,o['a']); kante(k,o['b'])
        q=deque([start]); vorher={start:None}
        while q:
            x=q.popleft()
            if x==ziel:
                p=[]
                while x is not None: p.append(x);x=vorher[x]
                return p[::-1]
            for y in sorted(g[x]):
                if y not in vorher: vorher[y]=x;q.append(y)
        return []

    def querkandidat(self,a,b):
        if a==b or WURZEL in (a,b) or not self.objekt(a) or not self.objekt(b): return False
        # Wurzelpfad oder anderer kurzer Pfad ist kein Grund, eine neue Bedeutung zu verwerfen.
        # True ist nur ein Prüfauftrag, kein Beweis und keine automatische Verbindung.
        return not any(o['art']=='Beziehung' and {o['a'],o['b']}=={a,b} and o['status']!='abgehakt' for o in self.alle())

    def pruefe(self):
        return all(o['wurzel']==WURZEL and bool(self.weg(WURZEL,o['kennung'])) for o in self.alle() if o['status']!='abgehakt')


def tests():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'probe.sqlite'; s=Suchkern(p)
        def check(name, cond):
            if not cond: raise AssertionError(name)
            print('PASS | '+name)
        q='Synthetische Testdaten, kein Fachbeweis'
        s.punkt('MAT','Mathematik','Zahlen',q,'bestätigt');s.punkt('CHEM','Chemie','Stoffe',q,'bestätigt')
        check('Wurzelpfad vorhanden',s.weg('MAT','CHEM')==['MAT','DENNIS','CHEM'])
        check('Wurzelpfad kein fachlicher Pfad',s.weg('MAT','CHEM',fachlich=True)==[])
        check('Querbezug trotz Zwei-Schritt-Wurzelpfad möglich',s.querkandidat('MAT','CHEM'))
        s.beziehung('B1','MAT','CHEM','Mengenbezug','Mengenbezug zurück','Testkandidat',q)
        check('Beziehung selbst besitzt Wurzelbezug',s.weg('DENNIS','B1')==['DENNIS','B1'])
        check('Fachlicher Hinweg',s.weg('MAT','CHEM',fachlich=True)==['MAT','B1','CHEM'])
        check('Fachlicher Rückweg',s.weg('CHEM','MAT',fachlich=True)==['CHEM','B1','MAT'])
        check('Ungeprüfte Beziehung nicht im bestätigten Weg',s.weg('MAT','CHEM',fachlich=True,nur_bestaetigt=True)==[])
        check('Doppelter Kandidat wird erkannt',not s.querkandidat('MAT','CHEM'))
        s.punkt('PHYS','Physik','Messung',q,'bestätigt')
        s.beziehung('B2','B1','PHYS','Messbezug','Rückbezug Messung','Beziehung zu Beziehung vorbereiten',q)
        s.beziehung('B3','B1','B2','Vergleich','Rückvergleich','Zwei Beziehungen verbunden',q)
        check('Beziehung zwischen Beziehungen',s.objekt('B3')['a']=='B1' and s.objekt('B3')['b']=='B2')
        check('Auch neue Beziehungs-Ebene mit Wurzel',s.weg('DENNIS','B3')==['DENNIS','B3'])
        check('Alle Objekte erreichbar',s.pruefe())
        check('Name und Sinn auffindbar',bool(s.suche('Mengenbezug')) and bool(s.suche('Testkandidat')))
        check('Nichttreffer bleibt leer',s.suche('zzzzz-nicht-vorhanden')==[])
        check('Wiederholung idempotent',not s.beziehung('B1','MAT','CHEM','Mengenbezug','Mengenbezug zurück','Testkandidat',q))
        try: s.punkt('MAT','Anderer Name','X',q)
        except ValueError: check('Keine Überschreibung gleicher Kennung',s.objekt('MAT')['name']=='Mathematik')
        else: raise AssertionError('Überschreibung zugelassen')
        try: s.beziehung('FEHLER','MAT','FEHLT','Falsch','Zurück','Test',q)
        except sqlite3.IntegrityError: check('Unbekannter Endpunkt abgewiesen',s.objekt('FEHLER') is None)
        else: raise AssertionError('Fehlender Endpunkt zugelassen')
        try:
            with s.db: s.db.execute("DELETE FROM gro_objekt WHERE kennung='B3'")
        except sqlite3.IntegrityError: check('Löschversuch abgewiesen',s.objekt('B3') is not None)
        else: raise AssertionError('Löschen zugelassen')
        s.schliessen();s=Suchkern(p)
        check('Neustart behält Beziehungen und Wurzel',s.pruefe() and s.objekt('B3')['b']=='B2')
        check('Endliche Zahl von Objekten, keine Wurzel-Endlosschleife',len(s.alle())==7)
        s.schliessen()
        fremd=Path(d)/'denki.sqlite'; db=sqlite3.connect(fremd);db.execute('CREATE TABLE eintrag(id TEXT)');db.close()
        try: Suchkern(fremd)
        except ValueError: check('Vorhandenes DenKi-Fremdschema geschützt',sqlite3.connect(fremd).execute('SELECT name FROM sqlite_master WHERE type="table"').fetchall()==[('eintrag',)])
        else: raise AssertionError('Fremdschema verändert')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');a=p.parse_args()
    if a.test: tests()
    else: p.print_help()

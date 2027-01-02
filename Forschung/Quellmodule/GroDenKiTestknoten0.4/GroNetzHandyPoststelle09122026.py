"""GroNetz Handy-Poststelle 0.1: isolierte lokale Transportprobe.
Grundlage: GN-P-006/GN-P-011, 16.–18.11.2026; Wurzelauskunft 09.12.
Kein Netzwerk, keine Android-APK, keine automatische Wissensübernahme.
Benutzt eine eigene SQLite-Datei; bestehender DenKi-Speicher bleibt unverändert.
"""
import argparse
import json
import sqlite3
import tempfile
from pathlib import Path
from datetime import datetime, timezone

WURZEL = 'DENNIS'
FELDER = {'kennung','quelle','zeitpunkt','status','naechster_knoten','eigentliches_ziel','inhalt'}
FORMAT = 'GroDenKi-Austausch-0.1'
ARTEN = {'EINTRAG','BEZIEHUNG','ZIEL','LÜCKE','AKTION','EVIDENZ'}

def zeit():
    return datetime.now(timezone.utc).isoformat()

def jsontext(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False)

class Poststelle:
    def __init__(self,pfad,kennung):
        if not isinstance(kennung,str) or not kennung.strip(): raise ValueError('Knotenkennung fehlt')
        self.kennung=kennung
        self.db=sqlite3.connect(pfad)
        self.db.execute('PRAGMA foreign_keys=ON')
        tab={r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tab and tab!={'post_identitaet','post_nachricht','post_ereignis'}:
            self.db.close(); raise ValueError('Fremder Speicher')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS post_identitaet(kennung TEXT PRIMARY KEY,wurzel TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS post_nachricht(kennung TEXT PRIMARY KEY,inhalt TEXT NOT NULL,roh TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS post_ereignis(nachricht TEXT NOT NULL REFERENCES post_nachricht(kennung),art TEXT NOT NULL,zeit TEXT NOT NULL,info TEXT NOT NULL,PRIMARY KEY(nachricht,art));
        ''')
        for table in ('post_identitaet','post_nachricht','post_ereignis'):
            for verb in ('UPDATE','DELETE'):
                self.db.execute(f"CREATE TRIGGER IF NOT EXISTS {table}_{verb.lower()} BEFORE {verb} ON {table} BEGIN SELECT RAISE(ABORT,'Nur anhaengen'); END")
        rows=self.db.execute('SELECT kennung,wurzel FROM post_identitaet').fetchall()
        if rows and rows!=[(kennung,WURZEL)]:
            self.db.close(); raise ValueError('Knotenidentität abweichend')
        if not rows:
            with self.db: self.db.execute('INSERT INTO post_identitaet VALUES (?,?)',(kennung,WURZEL))
    def close(self): self.db.close()
    def _lesen(self,k):
        r=self.db.execute('SELECT inhalt FROM post_nachricht WHERE kennung=?',(k,)).fetchone()
        if not r: raise ValueError('Nachricht unbekannt')
        return json.loads(r[0])
    def _ereignis(self,k,art,info):
        alt=self.db.execute('SELECT info FROM post_ereignis WHERE nachricht=? AND art=?',(k,art)).fetchone()
        v=jsontext(info)
        if alt:
            if alt[0]!=v: raise ValueError('Ereigniskonflikt')
            return False
        self.db.execute('INSERT INTO post_ereignis VALUES (?,?,?,?)',(k,art,zeit(),v));return True
    def status(self,k):
        self._lesen(k)
        return [r[0] for r in self.db.execute('SELECT art FROM post_ereignis WHERE nachricht=? ORDER BY rowid',(k,))]
    def empfangen(self,roh):
        if not isinstance(roh,str) or len(roh.encode('utf-8'))>256000: raise ValueError('Nachricht zu groß oder kein Text')
        def eindeutig(paare):
            d={}
            for k,v in paare:
                if k in d: raise ValueError('Doppeltes JSON-Feld')
                d[k]=v
            return d
        m=json.loads(roh,object_pairs_hook=eindeutig,parse_constant=lambda s: (_ for _ in ()).throw(ValueError('Ungültige Zahl')))
        if not isinstance(m,dict) or set(m)!=FELDER: raise ValueError('LÜCKE: Nachrichtenfelder')
        for f in FELDER-{'inhalt'}:
            if not isinstance(m[f],str) or not m[f].strip(): raise ValueError('LÜCKE: '+f)
        if m['naechster_knoten']!=self.kennung or m['eigentliches_ziel']!=self.kennung: raise ValueError('Falscher Empfänger; keine Weiterleitung in dieser Probe')
        if m['status']!='offen': raise ValueError('Unzulässiger Eingangsstatus')
        if datetime.fromisoformat(m['zeitpunkt'].replace('Z','+00:00')).tzinfo is None: raise ValueError('Zeitpunkt ohne Zeitzone')
        p=m['inhalt']
        if not isinstance(p,dict) or set(p)!={'format','wurzel','eintraege'} or p['format']!=FORMAT or p['wurzel']!=WURZEL or not isinstance(p['eintraege'],list): raise ValueError('Falscher Austauschzettel')
        ids=set()
        for e in p['eintraege']:
            if not isinstance(e,dict) or any(not isinstance(e.get(k),str) or not e[k].strip() for k in ('kennung','art','inhalt','quelle','status')): raise ValueError('LÜCKE: Eintragsfelder')
            if e['art'] not in ARTEN or e['status']!='offen' or e['kennung'] in ids or e['kennung']==WURZEL: raise ValueError('Unzulässiger Eintrag')
            ids.add(e['kennung'])
            if e['art']=='BEZIEHUNG' and (any(not isinstance(e.get(k),str) or not e[k].strip() for k in ('a','b','rueckbezug')) or e['a']==e['b'] or e['kennung'] in (e['a'],e['b'])): raise ValueError('LÜCKE: Beziehungsfelder')
        # Die Endpunkte werden erst beim DenKi-Import gegen den dortigen Bestand geprüft.
        k=m['kennung']; v=jsontext(m)
        with self.db:
            alt=self.db.execute('SELECT inhalt FROM post_nachricht WHERE kennung=?',(k,)).fetchone()
            if alt and alt[0]!=v: raise ValueError('Kennungskonflikt; Original bleibt')
            if not alt: self.db.execute('INSERT INTO post_nachricht VALUES (?,?,?)',(k,v,roh))
            self._ereignis(k,'EMPFANG',{'wurzel':WURZEL,'empfaenger':self.kennung})
        return {'kennung':k,'bescheid':'EMPFANG','neu':not bool(alt),'annahme':False if not 'ANNAHME' in self.status(k) else True}
    def vorlegen(self,k): return self._lesen(k)['inhalt']
    def annehmen(self,k,freigabe):
        if freigabe is not True: raise PermissionError('Ausdrückliche Freigabe fehlt')
        self._lesen(k)
        with self.db: return self._ereignis(k,'ANNAHME',{'freigabe':'lokale Benutzerentscheidung'})
    def uebergabe(self,k):
        if 'ANNAHME' not in self.status(k): raise PermissionError('Noch nicht angenommen')
        return self.vorlegen(k)
    def rueckmeldung(self,k,ergebnis):
        if 'ANNAHME' not in self.status(k): raise PermissionError('Noch nicht angenommen')
        if ergebnis not in ('importiert','abgelehnt','offen'): raise ValueError('Unbekannter Importstatus')
        with self.db: return self._ereignis(k,'ANTWORT',{'importstatus':ergebnis})

def tests():
    n=0
    def check(label,cond):
        nonlocal n
        assert cond,label
        n+=1;print('PASS | '+label)
    def ablehnung(label,fn,klasse=ValueError):
        try:fn()
        except klasse:check(label,True)
        else:raise AssertionError(label)
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'post.sqlite'; s=Poststelle(f,'HANDY-TEST')
        m={'kennung':'TEST-01','quelle':'NAVI-TEST','zeitpunkt':'2026-12-09T12:00:00+00:00','status':'offen','naechster_knoten':'HANDY-TEST','eigentliches_ziel':'HANDY-TEST','inhalt':{'format':FORMAT,'wurzel':WURZEL,'eintraege':[{'kennung':'TEST-A','art':'EINTRAG','inhalt':'Synthetische Probe','quelle':'NAVI-TEST','status':'offen'}]}}
        roh=json.dumps(m,ensure_ascii=False)
        check('Empfang ohne Annahme',s.empfangen(roh)['annahme'] is False and s.status('TEST-01')==['EMPFANG'])
        check('Wortgetreuer Eingang erhalten',s.db.execute('SELECT roh FROM post_nachricht').fetchone()[0]==roh)
        check('Wiederholung keine Doppelablage',not s.empfangen(roh)['neu'] and s.db.execute('SELECT count(*) FROM post_nachricht').fetchone()[0]==1)
        ablehnung('Kennungskonflikt',lambda:s.empfangen(json.dumps(dict(m,quelle='ANDERS'))))
        ablehnung('Falscher Empfänger',lambda:s.empfangen(json.dumps(dict(m,naechster_knoten='FREMD'))))
        ablehnung('Fehlendes Pflichtfeld',lambda:s.empfangen(json.dumps({k:v for k,v in m.items() if k!='quelle'})))
        ablehnung('Keine Annahme ohne Freigabe',lambda:s.annehmen('TEST-01',False),PermissionError)
        ablehnung('Keine Übergabe vor Annahme',lambda:s.uebergabe('TEST-01'),PermissionError)
        ablehnung('Keine Antwort vor Annahme',lambda:s.rueckmeldung('TEST-01','importiert'),PermissionError)
        check('Annahme getrennt vom Empfang',s.annehmen('TEST-01',True) and s.status('TEST-01')==['EMPFANG','ANNAHME'])
        check('Übergabe nur freigegebener Zettel',s.uebergabe('TEST-01')==m['inhalt'])
        check('Antwort als gesondertes Ereignis',s.rueckmeldung('TEST-01','offen') and s.status('TEST-01')==['EMPFANG','ANNAHME','ANTWORT'])
        ablehnung('Antwortkonflikt bleibt offen',lambda:s.rueckmeldung('TEST-01','importiert'))
        s.close();s=Poststelle(f,'HANDY-TEST');check('Neustart behält Empfang und Freigabe',s.uebergabe('TEST-01')==m['inhalt'] and len(s.status('TEST-01'))==3)
        s.close();ablehnung('Falsche Knotenidentität',lambda:Poststelle(f,'FREMD'))
        fremd=Path(d)/'fremd.sqlite';db=sqlite3.connect(fremd);db.execute('CREATE TABLE eintrag(id TEXT)');db.close();ablehnung('Fremden DenKi-Speicher nicht verändern',lambda:Poststelle(fremd,'HANDY-TEST'))
    print(f'{n} PASS / 0 FAIL')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');a=p.parse_args()
    if a.test:tests()
    else:p.print_help()

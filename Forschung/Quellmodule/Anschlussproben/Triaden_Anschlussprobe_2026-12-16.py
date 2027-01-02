"""Isolierter Prüfadapter, keine neuen produktiven Module. Python 3.10+.
Aufruf: python Triaden_Anschlussprobe_2026-12-16.py /pfad/werkstatt09
Originalmodule bleiben unverändert. Nur synthetische Daten, keine Zustellung.
"""
import sys, tempfile, json, subprocess, hashlib, sqlite3
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import werkstatt as w
from laola09 import Welle, Bezug

# Je Beziehung eine adressierbare Box: Quelle, Version/Rückweg und Zustand.
# Bestehender Suchkern speichert append-only; eine Relation ist ein Ereignis.
A,B,C,D='ABRUF','AUSGABE','PRUEFUNG','DENKI'
EDGES=[Bezug(A,B,True,True,True,True),Bezug(B,C,True,True,True,True),Bezug(C,A,True,True,True,True),Bezug(B,D,True,True,False,True)]

def melden(pfad,id,z,q,r):
    s=w.Suchkern(pfad)
    try:
        for k in ('Datei','Register'):s.punkt(k,k,'Künstlicher Testpunkt','Testaufbau','bestätigt')
        payload=json.dumps({'zustand':z,'rueckweg':r},sort_keys=True)
        kid='E:'+id
        alt=s.objekt(kid)
        if alt:
            if (alt['beschreibung'],alt['quelle'])!=(payload,q):raise ValueError('Kennungskonflikt')
            return []
        # Single-writer Test; Einfügereihenfolge statt ggf. gleicher Zeitstempel.
        vorher=s.db.execute("SELECT beschreibung,quelle FROM gro_objekt WHERE art='Beziehung' AND a='Datei' AND b='Register' ORDER BY rowid DESC LIMIT 1").fetchone()
        neu=vorher is None or tuple(vorher)!=(payload,q)
        msg=[]
        if neu:
            # Original 0.9 prüft Durchlass und Ziele, 0.8 baut Herkunftsmeldung.
            n=Welle(EDGES); ziel=n.melden('DENNIS',A,z,id,q,r,synthetisch=True)
            kanten={}
            for b in EDGES:
                if n.ruf('blitz',True,b.bedarf,b.angebot,b.abgabe,b.annahme)=='WEITER':kanten.setdefault(b.von,[]).append(b.nach)
            msg=w.Laola(kanten).melden(id,A,z,q,r)
            if {m['station'] for m in msg}!={m['station'] for m in ziel}:raise ValueError('Zielkonflikt')
        s.beziehung(kid,'Datei','Register','Ereignis','Ereignis zurück',payload,q,'offen')
        return msg
    finally:s.schliessen()

def fachauskunft(mm,frage):
    plan=mm.ausfuehren({'WURZEL':'DENNIS','frage':frage},'antwort')
    # Nur für die konkrete Suchauskunft. Kein genereller Wahrheitsprüfer.
    if plan['status']!='FUND':return 'LUECKE',[]
    treffer=plan['ergebnis']
    if not isinstance(treffer,list):return 'LUECKE',[]
    fest=[x for x in treffer if x['status']=='bestätigt' and x['treffer']=='Name' and x['name'].casefold()==frage.casefold()]
    return ('FUND',fest) if len(fest)==1 else ('OFFEN' if treffer else 'LUECKE',[])

if len(sys.argv)>2:
    print(json.dumps(melden(Path(sys.argv[2]),*sys.argv[3:]),ensure_ascii=False));sys.exit()

checks=[]
def check(n,ok):
    assert ok,n;checks.append(n);print('PASS | '+n,flush=True)
def reject(fn):
    try:fn()
    except (ValueError,sqlite3.IntegrityError):return True
    return False
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'ereignisse.sqlite'
    def run(id,z,q,r):return melden(p,id,z,q,r)
    m=run('1','FUND','QUELLE-V1','DATEI-V1')
    check('Erste Meldung nur an erlaubte Ziele',{x['station'] for x in m}=={B,C})
    check('Quelle, Rückweg und Ereignis erhalten',all((x['quelle'],x['rueckweg'],x['ereignis'])==('QUELLE-V1','DATEI-V1','1') for x in m))
    check('Neue Kennung, gleicher Inhalt bleibt still',run('2','FUND','QUELLE-V1','DATEI-V1')==[])
    m=run('3','FUND','QUELLE-V2','DATEI-V2')
    check('Neue Quelle bei gleichem Zustand löst Zielplanung aus',len(m)==2 and all(x['quelle']=='QUELLE-V2' for x in m))
    m=run('4','FUND','QUELLE-V2','DATEI-V3')
    check('Neuer Rückweg bei gleichem Zustand wird erkannt',len(m)==2 and all(x['rueckweg']=='DATEI-V3' for x in m))
    check('Gleiche Kennung mit anderer Quelle stoppt',reject(lambda:run('4','FUND','FREMD','DATEI-V3')))
    # Tatsächlich neuer Python-Prozess, dieselbe temporäre Datenbank.
    out=subprocess.check_output([sys.executable,__file__,sys.argv[1],str(p),'3','FUND','QUELLE-V2','DATEI-V2'],text=True)
    check('Neuer Prozess unterdrückt altes Ereignis',json.loads(out)==[])
    out=subprocess.check_output([sys.executable,__file__,sys.argv[1],str(p),'5','LUECKE','QUELLE-V2','DATEI-V3'],text=True)
    check('Neuer Prozess verarbeitet echten Zustandswechsel',len(json.loads(out))==2)
    s=w.Suchkern(p)
    check('Fünf Ereignisbeziehungen bleiben erhalten',len([o for o in s.alle() if o['kennung'].startswith('E:')])==5)
    check('Erste Fassung und Quelle unverändert',s.objekt('E:1')['quelle']=='QUELLE-V1' and json.loads(s.objekt('E:1')['beschreibung'])['rueckweg']=='DATEI-V1')
    check('Beziehung selbst über Wurzel erreichbar',s.weg('DENNIS','E:3')==['DENNIS','E:3'])
    check('Offene Ereignisbox kein bestätigter Fachbeleg',s.weg('Datei','Register',fachlich=True,nur_bestaetigt=True)==[])
    check('Append-only schützt alte Fassung',reject(lambda:s.db.execute("UPDATE gro_objekt SET quelle='X' WHERE kennung='E:1'")))
    s.schliessen()
    s=w.Suchkern(Path(d)/'fach.sqlite');s.punkt('F','Testdatei','synthetisch','Q1','bestätigt');s.punkt('O','Kandidat','synthetisch','Q2','offen')
    mm=w.ModulModul([w.mod('ABRUF',['frage'],'fund','Suche',lambda d:s.suche(d['frage'])),w.mod('AUSGABE',['fund'],'antwort','Ausgabe',lambda d:d['fund'])]);before=s.alle()
    check('Originalplan meldet leeren Treffer als FUND',mm.ausfuehren({'WURZEL':'DENNIS','frage':'unbekannt'},'antwort')['status']=='FUND')
    check('Fachprüfung meldet leere Treffer als LUECKE',fachauskunft(mm,'unbekannt')==('LUECKE',[]))
    check('Offener Kandidat bleibt OFFEN',fachauskunft(mm,'Kandidat')==('OFFEN',[]))
    check('Eindeutiger bestätigter exakter Name liefert FUND',fachauskunft(mm,'Testdatei')[0]=='FUND')
    check('Bloßer Beschreibungstreffer nicht als Fachfund',fachauskunft(mm,'synthetisch')==('OFFEN',[]))
    check('Fachbestand bei Suche unverändert',s.alle()==before)
    s.punkt('F2','Testdatei','anderer Gegenstand','Q3','bestätigt')
    check('Mehrdeutiger Name bleibt OFFEN',fachauskunft(mm,'Testdatei')==('OFFEN',[]))
    s.schliessen()
print(f'{len(checks)}/{len(checks)} erwartete Beobachtungen; 1 reproduzierte Originalgrenze. Nur synthetischer Einzel-Schreiber-Test. Keine Zustellung, keine atomare Empfängerquittung, keine echte Authentisierung, keine Produktivfreigabe.')

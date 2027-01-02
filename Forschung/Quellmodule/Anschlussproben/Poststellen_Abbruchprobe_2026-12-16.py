"""Isolierte Prüfkopplung, keine produktive Zustellung.
Aufruf: python Poststellen_Abbruchprobe_2026-12-16.py WERKSTATT09 POSTSTELLENORDNER
Originale unverändert; künstliche Daten, ein Schreiber je Speicher.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path[:0] = sys.argv[1:3]
from GroDenKiBeziehungsSuchkern import Suchkern
from GroNetzHandyPoststelle09122026 import Poststelle, FORMAT, WURZEL

QUELLE='SYNTHETISCH-V1'; ZIEL='HANDY-TEST'
NACHRICHT={'kennung':'E1:'+ZIEL,'quelle':'NAVI-TEST','zeitpunkt':'2026-12-16T17:00:00+00:00','status':'offen','naechster_knoten':ZIEL,'eigentliches_ziel':ZIEL,'inhalt':{'format':FORMAT,'wurzel':WURZEL,'eintraege':[{'kennung':'TEST-A','art':'EINTRAG','inhalt':'Künstlicher Dateibefund, Rückweg: TEST-DATEI-V1','quelle':QUELLE,'status':'offen'}]}}
ROH=json.dumps(NACHRICHT,ensure_ascii=False,sort_keys=True)

def absender(p):
    s=Suchkern(p/'sender.sqlite')
    s.punkt('ABS','Absender','Test','Testaufbau','offen')
    s.punkt('EMP','Empfänger','Test','Testaufbau','offen')
    return s

def vorgang(p,phase):
    s=absender(p)
    try:
        s.beziehung('E1','ABS','EMP','Zustellauftrag','Absender',ROH,QUELLE,'offen')
        if phase=='vor_empfang': os._exit(71)
        if s.objekt('Q1'): return 'BEREITS_QUITTIERT'
        e=s.objekt('E1'); r=Poststelle(p/'empfaenger.sqlite',ZIEL)
        try: q=r.empfangen(e['beschreibung'])
        finally: r.close()
        if phase=='nach_empfang': os._exit(72)
        if q['kennung']!=NACHRICHT['kennung'] or q['bescheid']!='EMPFANG': raise ValueError('Quittung passt nicht')
        s.beziehung('Q1','E1','EMP','Empfangsquittung','Zustellauftrag',json.dumps({'kennung':q['kennung'],'bescheid':q['bescheid']},sort_keys=True),ZIEL,'offen')
        if phase=='nach_quittung': os._exit(73)
        return 'EMPFANG_QUITTIERT'
    finally: s.schliessen()

if len(sys.argv)>3:
    print(vorgang(Path(sys.argv[3]),sys.argv[4]));sys.exit()

checks=[]
def check(n,ok):
    assert ok,n; checks.append(n);print('PASS | '+n,flush=True)
def verweigert(f,typ):
    try: f()
    except typ: return True
    return False

def run(p,phase): return subprocess.run([sys.executable,__file__,*sys.argv[1:3],str(p),phase],capture_output=True,text=True)
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    check('Prozessabbruch vor Empfang simuliert',run(p,'vor_empfang').returncode==71)
    s=absender(p);check('Zustellauftrag vor Abbruch dauerhaft, Quittung fehlt',s.objekt('E1')['beschreibung']==ROH and s.objekt('Q1') is None);s.schliessen()
    check('Empfängerspeicher noch nicht angelegt',not (p/'empfaenger.sqlite').exists())
    check('Wiederaufnahme: Prozessabbruch nach dauerhaftem Empfang',run(p,'nach_empfang').returncode==72)
    r=Poststelle(p/'empfaenger.sqlite',ZIEL);check('Empfang erhalten, keine Annahme',r.status(NACHRICHT['kennung'])==['EMPFANG']);r.close()
    s=absender(p);check('Empfang ohne Absenderquittung erkennbar',s.objekt('Q1') is None);s.schliessen()
    check('Wiederholung: Abbruch nach dauerhafter Quittung',run(p,'nach_quittung').returncode==73)
    s=absender(p);check('Quittung als Beziehung zum Ereignis und Empfänger',s.objekt('Q1')['a']=='E1' and s.objekt('Q1')['b']=='EMP');check('Ursprünglicher Auftrag unverändert',s.objekt('E1')['beschreibung']==ROH);s.schliessen()
    check('Neustart erkennt vorhandene Quittung',run(p,'normal').stdout.strip()=='BEREITS_QUITTIERT')
    r=Poststelle(p/'empfaenger.sqlite',ZIEL);k=NACHRICHT['kennung']
    check('Nur eine Originalnachricht und ein Empfang',r.db.execute('SELECT count(*) FROM post_nachricht').fetchone()[0]==1 and r.status(k)==['EMPFANG'])
    check('Wortgetreuer Inhalt und Herkunft erhalten',r.db.execute('SELECT roh FROM post_nachricht').fetchone()[0]==ROH and r.vorlegen(k)['eintraege'][0]['quelle']==QUELLE)
    check('Keine Übergabe ohne Annahme',verweigert(lambda:r.uebergabe(k),PermissionError))
    check('Keine Annahme ohne simulierte Freigabe',verweigert(lambda:r.annehmen(k,False),PermissionError))
    check('Abweichender Inhalt mit gleicher Kennung abgewiesen',verweigert(lambda:r.empfangen(json.dumps(dict(NACHRICHT,quelle='ANDERS'))),ValueError))
    check('Annahme ausdrücklich separat',r.annehmen(k,True) and r.status(k)==['EMPFANG','ANNAHME'])
    check('Übergabe liefert freigegebenen Zettel',r.uebergabe(k)==NACHRICHT['inhalt'])
    check('Antwort offen bleibt getrennt',r.rueckmeldung(k,'offen') and r.status(k)==['EMPFANG','ANNAHME','ANTWORT'])
    check('Originalgrenze: spätere Antwortfassung wird abgewiesen',verweigert(lambda:r.rueckmeldung(k,'importiert'),ValueError))
    r.close();r=Poststelle(p/'empfaenger.sqlite',ZIEL)
    check('Empfang, Annahme, Antwort nach Neustart erhalten',r.status(k)==['EMPFANG','ANNAHME','ANTWORT']);r.close()
print(f'{len(checks)}/{len(checks)} erwartete Beobachtungen, davon eine reproduzierte Originalgrenze. Lokale Einzelschreiber-Testkopplung. Keine atomare Zustellung über zwei Speicher, keine echte Authentisierung, kein Drive-Transport, keine automatische Wissensübernahme. Empfängerquittung ist nicht sachliche Erledigung. Wiederanlauf wird im Test explizit ausgelöst; kein Wächter-Dauerbetrieb.')

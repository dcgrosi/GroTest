"""Separater synthetischer Prüfadapter. Kein Produktivmodul, kein Netzwerk.
Aufruf: python SCRIPT WERKSTATT09 POSTSTELLENORDNER
Ein Schreiber; Wächter ist eine aufrufbare Lesefunktion, kein Scheduler.
"""
import sys, json, os, subprocess, tempfile, sqlite3
from pathlib import Path
sys.path[:0]=sys.argv[1:3]
from GroDenKiBeziehungsSuchkern import Suchkern
from GroNetzHandyPoststelle09122026 import Poststelle, FORMAT, WURZEL
Q='SYNTHETISCH'; K='TEST-M1'; Z='HANDY-TEST'
M={'kennung':K,'quelle':'NAVI-TEST','zeitpunkt':'2026-12-16T18:00:00+00:00','status':'offen','naechster_knoten':Z,'eigentliches_ziel':Z,'inhalt':{'format':FORMAT,'wurzel':WURZEL,'eintraege':[{'kennung':'TEST-E1','art':'EINTRAG','inhalt':'Künstlicher Befund','quelle':Q,'status':'offen'}]}}
ROH=json.dumps(M,ensure_ascii=False,sort_keys=True)
def canon(d):return json.dumps(d,ensure_ascii=False,sort_keys=True)
def open_db(p):return Suchkern(p/'geschichte.sqlite'),Poststelle(p/'post.sqlite',Z)
def init(s):
    s.punkt('ABS','Absender','Test',Q,'bestätigt');s.punkt('EMP','Empfänger','Test',Q,'bestätigt')
    s.beziehung('AUF','ABS','EMP','Auftrag','Auftrag zurück',ROH,Q,'offen')
def fassungen(s):
    return [o for o in s.alle() if o['name']=='Antwortfassung']
def daten(o):return json.loads(o['beschreibung'])
def kette(s):
    vs=fassungen(s); by={o['kennung']:o for o in vs}; chain=[]; prev='AUF'
    while True:
        nxt=[o for o in vs if o['a']==prev]
        if not nxt:break
        if len(nxt)!=1:raise ValueError('Mehrere Köpfe')
        o=nxt[0]
        if o['kennung'] in [a['kennung'] for a in chain] or o['b']!='EMP' or daten(o)['vorgaenger']!=prev or daten(o)['nachricht']!=K:raise ValueError('Ungültiger Rückweg')
        chain.append(o);prev=o['kennung']
    if len(chain)!=len(by):raise ValueError('Abgetrennte Fassung')
    return chain
def fassung(s,r,id,vorgaenger,delta,quelle,freigabe):
    if freigabe is not True or 'ANNAHME' not in r.status(K):raise PermissionError('TÜR')
    if set(delta)!={'sachstatus'} or delta['sachstatus'] not in ('offen','erledigt','abgelehnt'):raise ValueError('Status')
    payload=canon({'nachricht':K,'vorgaenger':vorgaenger,'delta':delta})
    if s.objekt(id):
        alt=s.objekt(id)
        if alt['beschreibung']==payload and alt['quelle']==quelle:return False
        raise ValueError('Kennungskonflikt')
    c=kette(s);head=c[-1]['kennung'] if c else 'AUF'
    if vorgaenger!=head:raise ValueError('Veralteter Kopf; keine stille Überschreibung')
    return s.beziehung(id,vorgaenger,'EMP','Antwortfassung','Vorgänger '+vorgaenger,payload,quelle,'offen')
def bestaetigen(s,id,beleg,freigabe):
    if freigabe is not True:raise PermissionError('TÜR')
    if id not in [o['kennung'] for o in kette(s)] or not beleg:raise ValueError('Beleg fehlt')
    return s.beziehung('B:'+id,id,'EMP','Prüfbestätigung','Fassung '+id,beleg,Q,'bestätigt')
def auskunft(s):
    chain=kette(s);aktiv=None;stand={};best={}
    for o in chain:
        stand.update(daten(o)['delta'])
        if s.objekt('B:'+o['kennung']):aktiv=o['kennung'];best=stand.copy()
    return {'neueste':chain[-1]['kennung'] if chain else None,'kandidat':stand,'bestaetigt':best,'aktive_fassung':aktiv}
def waechter(s,r):
    # Nur lesen. EMPFANG ist nicht ANNAHME oder sachliche Erledigung.
    if not s.objekt('AUF'):return 'KEIN_AUFTRAG'
    if not s.objekt('QUIT'):return 'ZUSTELLUNG_OFFEN'
    if 'ANNAHME' not in r.status(K):return 'ANNAHME_OFFEN'
    a=auskunft(s)
    if a['neueste']!=a['aktive_fassung']:return 'PRUEFUNG_OFFEN'
    if a['bestaetigt'].get('sachstatus')=='erledigt':return 'ERLEDIGT'
    if a['bestaetigt'].get('sachstatus')=='abgelehnt':return 'ABGELEHNT'
    return 'SACHLICH_OFFEN'
def zustellversuch(s,r):
    if waechter(s,r)!='ZUSTELLUNG_OFFEN':return False
    q=r.empfangen(s.objekt('AUF')['beschreibung'])
    if q['kennung']!=K or q['bescheid']!='EMPFANG':raise ValueError('Falsche Quittung')
    return s.beziehung('QUIT','AUF','EMP','Quittung','Auftrag zurück',canon(q),Z,'offen')
if len(sys.argv)>3:
    s,r=open_db(Path(sys.argv[3]));mode=sys.argv[4]
    try:
        if mode=='scan':print(waechter(s,r))
        elif mode=='abbruch':
            fassung(s,r,'F2','F1',{'sachstatus':'erledigt'},'TEST-Q2',True);os._exit(79)
        elif mode=='zustellen':print(zustellversuch(s,r))
    finally:s.schliessen();r.close()
    sys.exit()
checks=[]
def check(label,v):
    assert v,label;checks.append(label);print('PASS | '+label,flush=True)
def reject(fn,typ=ValueError):
    try:fn()
    except typ:return True
    return False
def run(p,mode):return subprocess.run([sys.executable,__file__,*sys.argv[1:3],str(p),mode],capture_output=True,text=True,check=False)
with tempfile.TemporaryDirectory() as d:
    p=Path(d);s,r=open_db(p);init(s)
    check('Wächter findet offenen Zustellauftrag',waechter(s,r)=='ZUSTELLUNG_OFFEN')
    before=s.alle();check('Wächterscan verändert keine Wissensobjekte',waechter(s,r)=='ZUSTELLUNG_OFFEN' and before==s.alle())
    s.schliessen();r.close()
    check('Neuer Prozess findet denselben offenen Auftrag',run(p,'scan').stdout.strip()=='ZUSTELLUNG_OFFEN')
    check('Expliziter Wiederanlauf nutzt Originalpoststelle',run(p,'zustellen').stdout.strip()=='True')
    s,r=open_db(p);check('Genau ein Empfang und dauerhafte Quittung',r.status(K)==['EMPFANG'] and s.objekt('QUIT') is not None)
    check('Empfang ist keine Annahme',waechter(s,r)=='ANNAHME_OFFEN')
    check('Wiederanlauf nach Quittung bleibt still',not zustellversuch(s,r))
    check('Keine Fassung vor Annahme',reject(lambda:fassung(s,r,'F1','AUF',{'sachstatus':'offen'},Q,True),PermissionError))
    r.annehmen(K,True);r.rueckmeldung(K,'offen')
    check('Annahme ist keine Erledigung',waechter(s,r)=='SACHLICH_OFFEN')
    check('Ohne simuliertes Ja keine Antwortfassung',reject(lambda:fassung(s,r,'F1','AUF',{'sachstatus':'offen'},Q,False),PermissionError))
    check('Erste Fassung mit Rückweg gespeichert',fassung(s,r,'F1','AUF',{'sachstatus':'offen'},Q,True))
    check('Antwort ohne Prüfung bleibt offen',waechter(s,r)=='PRUEFUNG_OFFEN')
    check('Bestätigung ist eigene Beziehung',bestaetigen(s,'F1','Synthetischer Prüfbeleg',True) and s.objekt('F1')['status']=='offen')
    check('Bestätigt offen ist nicht erledigt',waechter(s,r)=='SACHLICH_OFFEN')
    check('Originalgrenze: zweiter Antwortstatus abgewiesen',reject(lambda:r.rueckmeldung(K,'importiert')))
    old=s.objekt('F1');s.schliessen();r.close()
    check('Tatsächlicher Prozessabbruch nach Fassungsablage',run(p,'abbruch').returncode==79)
    check('Wächter findet unbestätigte Fassung nach Neustart',run(p,'scan').stdout.strip()=='PRUEFUNG_OFFEN')
    s,r=open_db(p)
    a=auskunft(s);check('Ungeprüfte neue Fassung verdrängt bestätigte nicht',a['neueste']=='F2' and a['aktive_fassung']=='F1' and a['bestaetigt']=={'sachstatus':'offen'})
    check('Schattenkopie: alter Stand und Quelle bleiben exakt',s.objekt('F1')==old and daten(s.objekt('F2'))['vorgaenger']=='F1')
    check('Identische Wiederholung bleibt still',not fassung(s,r,'F2','F1',{'sachstatus':'erledigt'},'TEST-Q2',True))
    check('Kennungskonflikt stoppt',reject(lambda:fassung(s,r,'F2','F1',{'sachstatus':'abgelehnt'},'TEST-Q2',True)))
    check('Veralteter Vorgänger stoppt',reject(lambda:fassung(s,r,'F3','F1',{'sachstatus':'abgelehnt'},Q,True)))
    check('Keine Bestätigung ohne Freigabe',reject(lambda:bestaetigen(s,'F2','Testbeleg',False),PermissionError))
    check('Keine Bestätigung ohne Beleg',reject(lambda:bestaetigen(s,'F2','',True)))
    check('Neue bestätigte Fassung wird aktiv',bestaetigen(s,'F2','Synthetischer Prüfbeleg für erledigt',True) and auskunft(s)['aktive_fassung']=='F2')
    check('Sachliche Erledigung separat erkennbar',waechter(s,r)=='ERLEDIGT')
    check('Originalantwort und Empfang unverändert',r.status(K)==['EMPFANG','ANNAHME','ANTWORT'] and r.db.execute("SELECT info FROM post_ereignis WHERE art='ANTWORT'").fetchone()[0]=='{"importstatus":"offen"}')
    check('Append-only schützt alte Fassung',reject(lambda:s.db.execute("UPDATE gro_objekt SET quelle='X' WHERE kennung='F1'"),sqlite3.IntegrityError))
    s.schliessen();r.close()
    check('Neuer Prozess erkennt bestätigte Erledigung',run(p,'scan').stdout.strip()=='ERLEDIGT')
print(f'{len(checks)}/{len(checks)} erwartete Beobachtungen, davon eine reproduzierte Originalgrenze. Testadapter nutzt Original-Suchkern und Original-Poststelle; neue Verknüpfungsregeln nur im Adapter. Synthetische Belege und Freigaben; kein realer Import, kein laufender Wächter, kein Drive-Transport, kein Mehrschreiber- oder Sicherheitsnachweis.')

from felder import *
from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib,io,sys
from stufe2 import PFLICHTFELDER_AUFTRAG
A,B='Auftrag A','Auftrag B'
werte=['18.12.2026','Testkunde','Montage','Schrank','n','Testort','19.12.2026 10 Uhr','90 min','2 h','keine','kein Material','erledigt','Anfrage-7']
anzahl=0
def check(ok,t):
    global anzahl
    if not ok:raise AssertionError(t)
    anzahl+=1
    print('OK',t,file=sys.__stdout__)
def lauf(o):
    p=o/'test.db';j=o/'journal.jsonl'
    db=s.db_oeffnen(p)
    check(tuple(map(schluessel,PFLICHTFELDER_AUFTRAG))==FELDER and len(FELDER)==13,'Stufe 2 und Luna stimmen überein')
    def put(f,w,q='Test',ja=True):
        return aufnehmen(db,'Lerne: '+A+' | '+f+' | '+w,q,ja)
    def lesen(n,a=A):return pruefe(db,a,j,str(n))
    ids=[]
    for i,(f,w) in enumerate(zip(FELDER,werte)):
        check(not put(f,w,ja=False) and not put(f,w,'') and not put(f,'noch unbekannt') and not put(f,''),f+' ohne Freigabe, Quelle oder Wert')
        vorher=lesen('vor'+str(i))
        check(vorher['fehlt']==list(FELDER[i:]) and vorher['frage']==FELD_FRAGEN[f],f+' Rückfrage')
        ids.append(put(PFLICHTFELDER_AUFTRAG[i],w))
        r=lesen(i)
        check(r['felder'][f]['wert']==({'datum':'2026-12-18','wandbefestigung_ja_nein':'nein'}.get(f,w)) and r['felder'][f]['wege'],f+' Wert und Rückweg')
    check(r['vorlage_vollstaendig'] and not r['freigegeben'] and not r['frage'],'Vorlage ohne Freigabe')
    check(set(r['bezuege'])=={'kunde','leistung','ort'},'Luna-Bezüge')
    db.close();db=s.db_oeffnen(p)
    check(lesen('neu')==r,'Wiederöffnung')
    check(lesen('B',B)['fehlt']==list(FELDER),'Auftrag B erbt kein Feld')
    check(not put(FELDER[4],'vielleicht') and not put('Datum','31.02.2026') and not put('Zusatz','Wert'),'ungültige Angaben')
    for i,(f,w) in enumerate(zip(FELDER,werte)):
        k=put(f,'20261219' if i==0 else 'j' if i==4 else w+' anders','Gegenprobe')
        r=lesen('konflikt'+str(i))
        check(r['fehlt']==[f] and r['felder'][f]['zustand']=='Widerspruch',f+' Konflikt isoliert')
        s.evidenz_hinzufuegen(db,k,'macht veraltet','Prüfer','Korrektur',ja=True)
        check(lesen('zurueck'+str(i))['vorlage_vollstaendig'],f+' Rückkehr')
    for i,k in enumerate(ids):s.evidenz_hinzufuegen(db,k,'macht veraltet','Prüfer','zurückgezogen',ja=True)
    check(lesen('ende')['fehlt']==list(FELDER),'Alle Belege zurückgezogen')
    db.close()
if __name__=='__main__':
    with TemporaryDirectory() as o,contextlib.redirect_stdout(io.StringIO()):lauf(Path(o))
    print(anzahl,'Prüfgruppen bestanden')

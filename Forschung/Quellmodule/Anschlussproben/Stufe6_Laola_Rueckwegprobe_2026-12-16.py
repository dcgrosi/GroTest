"""Isolierte Gegenprobe mit Originalfunktionen, keine Änderung der Module.
Aufruf: python Stufe6_Laola_Rueckwegprobe_2026-12-16.py WERKSTATT09 STUFE6.py FORM03.py
Ausschließlich synthetische Daten und temporäre DB. Keine echte Freigabe.
"""
import sys, importlib.util, tempfile
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from werkstatt import ModulModul, mod, Laola
from laola09 import Welle, Bezug

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
s6=load('stufe6_test',sys.argv[2]); form=load('form03_test',sys.argv[3])
n=0
def check(name,condition):
    global n
    assert condition,name
    n+=1; print('PASS | '+name)
q='Synthetische Briefprobe'; rw='FORM/BRIEF-01'; eid='BRIEF-01'
# Vorhandene Originalfunktionen, keine Vermischung der Durchlassregeln.
old=Laola({'FORM':['ABRUF'],'ABRUF':['PRUEFUNG'],'PRUEFUNG':['FORM']})
new=Welle([Bezug('FORM','ABRUF',True,True,True,True),Bezug('ABRUF','PRUEFUNG',True,True,True,True),Bezug('PRUEFUNG','FORM',True,True,True,True)])
a=old.melden(eid,'FORM','LUECKE',q,rw); b=new.melden('DENNIS','FORM','LUECKE',eid,q,rw,synthetisch=True)
check('0.8 und 0.9 planen dieselben Stationen bei offenen Testkanten', {x['station'] for x in a}=={x['station'] for x in b}=={'ABRUF','PRUEFUNG'})
check('0.8 trägt Ereignis, Quelle und Rückweg vollständig',all(x['ereignis']==eid and x['quelle']==q and x['rueckweg']==rw for x in a))
check('0.9 verliert Herkunft in ausgegebenen Zielmeldungen',all(set(x)=={'station','zustand'} for x in b))
# Nur Vergleich/Prüfadapter: niemals alte Reichweite als Berechtigung nutzen.
# Metadaten aus dem bekannten synthetischen Eingangsereignis an zugelassene Zielplanung anlegen.
merged=[dict(x,ereignis=eid,quelle=q,rueckweg=rw) for x in b]
check('Manuelle Prüfkopplung ergänzt Herkunft nur für Ziele der 0.9',all(x in a for x in merged) and len(merged)==len(b))
blocked=Welle([Bezug('FORM','ABRUF',True,True,True,False),Bezug('ABRUF','PRUEFUNG',True,True,True,True)])
check('Bei verweigerter Annahme kein Empfänger und keine Metadatenweitergabe',blocked.melden('DENNIS','FORM','LUECKE',eid,q,rw,synthetisch=True)==())
check('Wiederholung 0.9 bleibt still',new.melden('DENNIS','FORM','LUECKE',eid,q,rw,synthetisch=True)==())
with tempfile.TemporaryDirectory() as td:
    db=s6.db_oeffnen(Path(td)/'test.sqlite3')
    m=ModulModul([mod('FORM',['text'],'formbefund','Originalparser',lambda d:form.parse_sentence(d['text']))])
    out=m.ausfuehren({'WURZEL':'DENNIS','text':'Ohne Stift und Zettel kein Brief.'},'formbefund')
    check('Planstatus FUND bei FORM=None reproduziert',out['status']=='FUND' and out['ergebnis'] is None)
    goal=s6.ziel_anlegen(db,'Fachliche Brief-Erkennung','Briefbezug','fest',ja=True)
    wid=s6.wissen_hinzufuegen(db,'Briefbezug nicht erkannt','unbestätigt',q,entstanden_aus=eid,ja=True)
    check('Stufe 6 stoppt nicht bei unbestätigtem Ergebnis',s6.pruefe(db,goal,ja=True) is False)
    check('Wissensherkunft gespeichert',db.execute('SELECT quelle,entstanden_aus FROM wissen WHERE id=?',(wid,)).fetchone()==(q,eid))
    check('Lücke mit Ziel-ID verbunden',db.execute('SELECT gesucht,zustand FROM luecken WHERE ziel_id=?',(goal,)).fetchone()==('Briefbezug','unbestätigt'))
    # Neue unabhängige synthetische Evidenz erst nach simulierter Test-TÜR.
    s6.evidenz_hinzufuegen(db,wid,'bestätigt','Testquelle','Teststatus',ja=False)
    check('Nein übernimmt keine Evidenz',s6.effektiver_zustand(db,wid)=='unbestätigt')
    # Isolierter Positivkontrollfall: strukturierter, bestätigter Testbezug.
    g2=s6.ziel_anlegen(db,'Positivkontrolle','Testbezug','fest',ja=True)
    s6.wissen_hinzufuegen(db,'Testbezug vorhanden','bestätigt',q,ja=True)
    check('Bestätigter Kontrollfall ausreichend',s6.pruefe(db,g2,ja=False) is True)
    # Neue Grenze: lexikalische Suche unterscheidet keine Aussagepolarität.
    g3=s6.ziel_anlegen(db,'Positive gemeinsame Wirkung belegen','Schreibbezug','fest',ja=True)
    s6.wissen_hinzufuegen(db,'Schreibbezug besteht nicht','bestätigt',q,ja=True)
    check('Grenze: bestätigte Negation genügt trotzdem Stichwort-Ziel',s6.pruefe(db,g3,ja=False) is True)
    db.close()
print(f'{n}/{n} erwartete Beobachtungen, einschließlich reproduzierter Grenzen. Kein Produktivnachweis.')

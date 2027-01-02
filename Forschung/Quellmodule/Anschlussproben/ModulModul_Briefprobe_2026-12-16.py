"""Isolierter Prüfadapter, kein Originalmodul oder produktiver Einbau.
Aufruf: python ModulModul_Briefprobe_2026-12-16.py PFAD_ZUR_WERKSTATT09 PFAD_ZU_FORM03.py
Nur künstliche Testdaten, keine Speicherung außerhalb temporärer Testdatenbank.
"""
import sys, tempfile, importlib.util
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from werkstatt import ModulModul, mod
from GroDenKiBeziehungsSuchkern import Suchkern
from laola09 import Welle, Bezug
spec=importlib.util.spec_from_file_location('form03',sys.argv[2]); form=importlib.util.module_from_spec(spec); spec.loader.exec_module(form)
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name); print('PASS | '+name)
with tempfile.TemporaryDirectory() as td:
    s=Suchkern(Path(td)/'test.sqlite'); quelle='Synthetische Briefprobe; nach Band 2, Fortsetzung 21'
    for id,name in [('A','Stift'),('B','Zettel'),('F','Schreiben'),('C','Brief')]: s.punkt(id,name,name,quelle)
    for id,a,b,name,reverse in [('AF','A','F','wirkt mit beim','nutzt'),('BF','B','F','wirkt mit beim','nutzt'),('FC','F','C','erzeugt im Beispiel','entsteht durch')]: s.beziehung(id,a,b,name,reverse,'Testkandidat',quelle)
    before=s.alle()
    def abruf(d):
        # Explizit manuell vorbereitete IDs, nicht aus FORM semantisch abgeleitet.
        return {'formbefund':d['formbefund'],'wege':[s.weg('A','C',fachlich=True),s.weg('B','C',fachlich=True)],'rueckwege':[s.weg('C','A',fachlich=True),s.weg('C','B',fachlich=True)]}
    def unnoetig(_): raise AssertionError('nicht benötigtes Modul geweckt')
    m=ModulModul([mod('FORM',['text'],'formbefund','Originalparser',lambda d:form.parse_sentence(d['text'])),mod('ABRUF',['formbefund'],'wege','Manuell vorbereitete Suchfrage',abruf),mod('AUSGABE',['wege'],'antwort','Ausgabe',lambda d:d['wege']),mod('WINZLING',['futter','freigabeFutter'],'lernstand','nicht benötigt',unnoetig),mod('GRONETZ',['text'],'fern','gesperrt',unnoetig,False)])
    data={'WURZEL':'DENNIS','text':'Ohne Stift und Zettel kein Brief.'}
    result=m.ausfuehren(data,'antwort'); print('BEOBACHTUNG |',result)
    check('Kleinster Plan FORM, ABRUF, AUSGABE',result['aktiv']==['FORM','ABRUF','AUSGABE'])
    check('Winzling und GroNetz schlafen',set(result['schlafen'])=={'WINZLING','GRONETZ'})
    check('Hin- und Rückwege der vorbereiteten Kandidaten',all(x==y[::-1] for x,y in zip(result['ergebnis']['wege'],result['ergebnis']['rueckwege'])))
    check('Keine bestätigten fachlichen Wege aus offenen Kandidaten',s.weg('A','C',fachlich=True,nur_bestaetigt=True)==[])
    check('Fehlende Eingabe ergibt LUECKE',m.ausfuehren({'WURZEL':'DENNIS'},'antwort')['status']=='LUECKE')
    check('Gesperrtes Netz ergibt LUECKE',m.ausfuehren(data,'fern')['status']=='LUECKE')
    # Absichtlich keine automatische Interpretation als fachlicher Erfolg.
    check('Grenze reproduziert: FORM None, dennoch Planstatus FUND',result['ergebnis']['formbefund'] is None and result['status']=='FUND')
    w=Welle([Bezug('FORM','ABRUF',True,True,True,True),Bezug('ABRUF','PRUEFUNG',True,True,True,True),Bezug('PRUEFUNG','FORM',True,True,True,True)])
    meld=w.melden('DENNIS','FORM','LUECKE','BRIEF-01',quelle,'FORM/BRIEF-01',synthetisch=True)
    print('BEOBACHTUNG |',meld)
    check('La-Ola plant Abruf und Prüfung',set(x['station'] for x in meld)=={'ABRUF','PRUEFUNG'})
    check('Grenze reproduziert: Meldung ohne Herkunft und Rückweg',all(set(x)=={'station','zustand'} for x in meld))
    check('Wiederholung stoppt',w.melden('DENNIS','FORM','LUECKE','BRIEF-01',quelle,'FORM/BRIEF-01',synthetisch=True)==())
    check('Testwissen bleibt unverändert',s.alle()==before and s.pruefe())
    s.schliessen()
print(f'{len(checks)}/{len(checks)} erwartete Beobachtungen bestätigt; darunter zwei reproduzierte Grenzen, keine produktive Freigabe.')

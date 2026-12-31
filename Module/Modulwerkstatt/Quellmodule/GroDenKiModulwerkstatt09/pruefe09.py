import itertools, random
from laola09 import Welle, Bezug, STATIONEN

def b(a,z,bedarf=True,angebot=True,abgabe=True,annahme=True):
    return Bezug(a,z,bedarf,angebot,abgabe,annahme)

def check(name, condition):
    if not condition: raise AssertionError(name)
    print('PASS | '+name,flush=True)

def abgewiesen(f):
    try:f()
    except ValueError:return True
    return False

A,B,C,D,E,F,G,H=STATIONEN
w=Welle([b(A,B),b(B,C),b(C,A),b(B,D,abgabe=False),b(D,E),b(A,F,annahme=False),b(A,G,bedarf=False),b(A,H,angebot=False)])
for root,need,offer,send,recv in itertools.product((False,True),repeat=5):
    expected='STOPP:WURZEL' if not root else 'SCHLAFEN' if not need else 'LUECKE' if not offer else 'VORLEGEN' if not (send and recv) else 'WEITER'
    assert w.ruf('blitz',root,need,offer,send,recv)==expected
check('32 Durchlasskombinationen in GroCode',True)
check('GroCode Reichweite durch Kreis, Ursprung bleibt lokal',w.reichweite(A)==(B,C))
check('Fehlende Abgabe oder Annahme blockiert auch nachgelagerte Stationen',D not in w.reichweite(A) and E not in w.reichweite(A) and F not in w.reichweite(A))
check('Nicht benoetigte und nicht angebotene Module bleiben still',G not in w.reichweite(A) and H not in w.reichweite(A))
check('Rueckweg ueber Kreis endet',w.reichweite(C)==(A,B))
check('Isolierte Station bleibt still',w.reichweite(H)==())

def meld(k,z='FUND',q='KUNSTQUELLE',r='KUNSTRUECKWEG',root='DENNIS',synth=True):return w.melden(root,A,z,k,q,r,synthetisch=synth)
check('Falsche Wurzel abgelehnt',abgewiesen(lambda:meld('0',root='FREMD')))
check('Nicht synthetische Daten abgelehnt',abgewiesen(lambda:meld('0',synth=False)))
check('Freier Text als Zustand abgelehnt',abgewiesen(lambda:meld('0','PRIVAT')))
check('Neuer Zustand liefert nur Station und Zustand',meld('1')==({'station':B,'zustand':'FUND'},{'station':C,'zustand':'FUND'}))
check('Identische Ereignis-ID bleibt still',meld('1')==())
check('Neue ID ohne Zustandsunterschied bleibt still',meld('2')==())
check('Widerspruechliche gleiche Kennung bleibt Fehler',abgewiesen(lambda:meld('1','LUECKE')))
check('Neuer Zustand weckt nur betroffene Stationen',meld('3','LUECKE')==({'station':B,'zustand':'LUECKE'},{'station':C,'zustand':'LUECKE'}))
check('Doppelte Bezugskante abgelehnt',abgewiesen(lambda:Welle([b(A,B),b(A,B)])))
check('Unechte Wahrheitswerte abgelehnt',abgewiesen(lambda:Welle([b(A,B,annahme=1)])))
check('Unbekannte Station abgelehnt',abgewiesen(lambda:Welle([b(A,'FREMD')])))
# Gegenprobe: Python-Referenz nur im Test, nicht im neuen Reichweitenkern.
rng=random.Random(9)
for i in range(64):
    edges=[b(x,y,*[rng.random()<0.85 for _ in range(4)]) for x in STATIONEN for y in STATIONEN if rng.random()<0.33]
    start=rng.choice(STATIONEN)
    todo=[start]; seen={start}
    for x in todo:
        for e in edges:
            if e.von==x and all((e.bedarf,e.angebot,e.abgabe,e.annahme)) and e.nach not in seen:
                seen.add(e.nach);todo.append(e.nach)
    assert set(Welle(edges).reichweite(start))==seen-{start},i
check('64 deterministische Graph-Gegenproben gegen Python-Referenz',True)
# Tatsächlicher Anschluss an den vorhandenen 0.8-Kern, nur Kunstmaterial.
import tempfile, math
from pathlib import Path
import werkstatt as alt
with tempfile.TemporaryDirectory() as t:
    pfad=Path(t); kern=alt.Suchkern(pfad/'wissen.sqlite')
    kern.punkt('ZA','Zahnrad','Testzahnrad','Synthetische Probe','bestätigt')
    vorher=kern.alle(); puffer=alt.Lernpuffer(pfad/'lernen.sqlite')
    module=alt.ModulModul([
        alt.mod('ABRUF',['frage'],'treffer','Suche',lambda d:kern.suche(d['frage'])),
        alt.mod('AUSGABE',['treffer'],'antwort','Fund',lambda d:d['treffer'])])
    plan=alt.testplan(module,__file__)
    fund=module.ausfuehren({'WURZEL':'DENNIS','frage':'Zahnrad'},'antwort',**plan)
    check('Beide Übergänge geprüft',fund['pruefung']==[
        'VOR:ABRUF','NACH:ABRUF','SOLL_OK:ABRUF',
        'VOR:AUSGABE','NACH:AUSGABE','SOLL_OK:AUSGABE'])
    from pruefmodul_anschluss import PruefFehler
    from dataclasses import replace
    for fehler in ['SOLL_IST:ABRUF','SOLL_IST:AUSGABE','PRUEFPLAN_FEHLT:AUSGABE','QUELL_SHA256']:
        probe=alt.testplan(module,__file__)
        if fehler.startswith('SOLL_IST'):
            probe['soll'][fehler.split(':')[1]]=[]
        elif fehler.startswith('PRUEFPLAN'):
            del probe['soll']['AUSGABE']
        else:
            probe['vertraege']['ABRUF']=replace(probe['vertraege']['ABRUF'],quell_sha256='falsch')
        try:
            module.ausfuehren({'WURZEL':'DENNIS','frage':'Zahnrad'},'antwort',**probe)
        except PruefFehler as exc:
            check(fehler,str(exc)==fehler)
        else:
            raise AssertionError(fehler)
    check('Vorhandener Suchkern und Modul-Modul unveraendert angeschlossen',fund['aktiv']==['ABRUF','AUSGABE'] and fund['ergebnis'][0]['kennung']=='ZA')
    z=Welle([b(A,B),b(B,C,annahme=False),b(C,G)])
    check('Ohne Annahme keine Welle zum Lernpuffer',z.melden('DENNIS',A,'FUND','T1','synthetisch','ZA',synthetisch=True)==({'station':B,'zustand':'FUND'},))
    z=Welle([b(A,B),b(B,C)])
    meldung=z.melden('DENNIS',A,'FUND','T1','synthetisch','ZA',synthetisch=True)
    check('Lernpuffer erreichbar, aber keine automatische Futterfreigabe',any(m['station']==C for m in meldung) and puffer.text()=='')
    spur=('frage Zahnrad suchen '+fund['ergebnis'][0]['kennung']+' fund antwort '+' '.join(fund['aktiv'])+' ')*10
    check('Ohne Ja kein Lernfutter',not puffer.anbieten('T1',spur,'Kunstprobe',synthetisch=True) and puffer.text()=='')
    check('Simuliertes Ja erlaubt ausschliesslich Testfutter',puffer.anbieten('T1',spur,'Kunstprobe',ja=True,synthetisch=True))
    mess=alt.lernprobe(puffer,24)
    print('MESSUNG |',mess,flush=True)
    check('Original-Winzling trainiert auf freigegebener Suchspur im RAM',math.isfinite(mess['nachher']) and mess['nachher']<mess['vorher'] and not mess['gewichte_gespeichert'])
    check('Kein Eingriff in Wissen',kern.alle()==vorher and kern.pruefe())
    puffer.schliessen();kern.schliessen()
print('30 neue Pruefpunkte PASS; 32 Durchlasskombinationen und 64 Graphfaelle enthalten.')

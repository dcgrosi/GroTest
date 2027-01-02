import werkstatt as alt
from laola09 import Welle, Bezug, STATIONEN
from pathlib import Path
import tempfile, hashlib, random

# Prüfadapter: 0.9 entscheidet Zielmenge, 0.8 baut Meldungen.
# Nur statischer synthetischer Testgraph, keine Zustellung.
class Kopplung:
    def __init__(self, bezuege):
        self.neu=Welle(bezuege)
        kanten={}
        for b in bezuege:
            if self.neu.ruf('blitz',True,b.bedarf,b.angebot,b.abgabe,b.annahme)=='WEITER':
                kanten.setdefault(b.von,[]).append(b.nach)
        self.alt=alt.Laola(kanten)
    def melden(self,wurzel,station,zustand,kennung,quelle,rueckweg,*,synthetisch=False):
        ziel=self.neu.melden(wurzel,station,zustand,kennung,quelle,rueckweg,synthetisch=synthetisch)
        meldungen=self.alt.melden(kennung,station,zustand,quelle,rueckweg)
        if {m['station'] for m in ziel}!={m['station'] for m in meldungen}:
            raise AssertionError('Zielkonflikt; keine Übergabe')
        return meldungen

def b(a,z,bedarf=True,angebot=True,abgabe=True,annahme=True):return Bezug(a,z,bedarf,angebot,abgabe,annahme)
checks=[]
def check(n,ok):
    assert ok,n
    checks.append(n);print('PASS | '+n)
def reject(fn):
    try:fn()
    except ValueError:return True
    return False
A,B,C,D,E,F,G,H=STATIONEN
edges=[b(A,B),b(B,C),b(C,A),b(B,D,abgabe=False),b(D,E),b(A,F,annahme=False),b(A,G,bedarf=False),b(A,H,angebot=False)]
k=Kopplung(edges)
def meld(k,id,z='FUND',q='KUNSTQUELLE-V1',r='DATEI-V1',root='DENNIS',synth=True):return k.melden(root,A,z,id,q,r,synthetisch=synth)
m=meld(k,'E1')
check('Zielmenge 0.9 stimmt mit erlaubter 0.8-Weitergabe überein',{x['station'] for x in m}=={B,C})
check('Herkunft, Rückweg und Ereignis-ID vollständig',all((x['quelle'],x['rueckweg'],x['ereignis'])==('KUNSTQUELLE-V1','DATEI-V1','E1') for x in m))
check('Gesperrte Stationen und Folgepfade ohne Meldung',not ({A,D,E,F,G,H}&{x['station'] for x in m}))
check('Gleiche Ereignis-ID unterdrückt',meld(k,'E1')==[])
check('Gleiche Kennung mit anderer Herkunft abgewiesen',reject(lambda:meld(k,'E1',q='ANDERE')))
check('Falsche Testwurzel abgewiesen',reject(lambda:meld(k,'E2',root='FREMD')))
check('Nichtsynthetischer Aufruf abgewiesen',reject(lambda:meld(k,'E2',synth=False)))
m2=meld(k,'E2','LUECKE','KUNSTQUELLE-V2','DATEI-V2')
check('Zustandswechsel liefert aktualisierte Herkunft',len(m2)==2 and all(x['quelle']=='KUNSTQUELLE-V2' and x['rueckweg']=='DATEI-V2' for x in m2))
check('Grenze: neue Quelle bei gleichem Zustand bleibt still',meld(k,'E3','LUECKE','KUNSTQUELLE-V3','DATEI-V3')==[])
check('Grenze: Neustart wiederholt bereits gemeldetes Ereignis',len(meld(Kopplung(edges),'E1'))==2)
# 64 zufällige statische Graphen, 4 Meldungen pro Graph mit verschiedenen Zuständen
rng=random.Random(16)
for i in range(64):
    ed=[b(x,y,*[rng.random()<.85 for _ in range(4)]) for x in STATIONEN for y in STATIONEN if rng.random()<.3]
    kk=Kopplung(ed);start=rng.choice(STATIONEN)
    for j,z in enumerate(['FUND','FUND','LUECKE','GEPRUEFT']):
        msg=kk.melden('DENNIS',start,z,f'T{i}-{j}',f'Quelle-{j}',f'Rueckweg-{j}',synthetisch=True)
        assert all(x['quelle']==f'Quelle-{j}' and x['rueckweg']==f'Rueckweg-{j}' for x in msg)
        if j==1:assert not msg
        else:assert {x['station'] for x in msg}==set(kk.neu.reichweite(start))
check('64 Graphen / 256 Meldungsversuche ohne Zielkonflikt',True)
with tempfile.TemporaryDirectory() as d:
    s=alt.Suchkern(Path(d)/'probe.sqlite')
    s.punkt('F','Datei','Testdatei','KUNSTQUELLE-V1','bestätigt')
    s.punkt('R','Register','Testregister','KUNSTQUELLE-V1','bestätigt')
    s.beziehung('FR','F','R','verzeichnet in','enthält','Testbezug','KUNSTQUELLE-V1','bestätigt')
    before=s.alle()
    mm=alt.ModulModul([alt.mod('ABRUF',['frage'],'fund','Suche',lambda d:s.suche(d['frage'])),alt.mod('AUSGABE',['fund'],'antwort','Ausgabe',lambda d:d['fund'])])
    x=mm.ausfuehren({'WURZEL':'DENNIS','frage':'Datei'},'antwort')
    check('Vorhandener Suchkern und Modul-Modul finden Testdatei',x['status']=='FUND' and x['ergebnis'][0]['kennung']=='F')
    check('Bestätigter Hin- und Rückweg aus Suchkern',s.weg('F','R',fachlich=True,nur_bestaetigt=True)==['F','FR','R'] and s.weg('R','F',fachlich=True,nur_bestaetigt=True)==['R','FR','F'])
    check('Grenze: leere Trefferliste wird weiterhin als FUND gemeldet',mm.ausfuehren({'WURZEL':'DENNIS','frage':'NICHTVORHANDEN'},'antwort')['status']=='FUND' and mm.ausfuehren({'WURZEL':'DENNIS','frage':'NICHTVORHANDEN'},'antwort')['ergebnis']==[])
    check('Wissensbestand unverändert',before==s.alle() and s.pruefe())
    s.schliessen()
print(f'{len(checks)}/{len(checks)} erwartete Beobachtungen; 3 reproduzierte Grenzen; keine Produktivfreigabe.')

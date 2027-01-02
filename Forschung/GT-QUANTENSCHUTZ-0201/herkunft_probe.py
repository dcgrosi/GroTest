"""Isolierte Gegenprobe der Blaupause 14.09.2026.
Explizit deklarierte Herkunftskanten, keine automatische Quellenidentifikation,
keine realen Kunden- oder Unternehmensdaten. Originalmodule unverändert."""
import sys,tempfile,json
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'Forschung/Quellmodule/GroDenKiModulwerkstatt09/GroDenKiBeziehungsSuchkern.py').is_file())
sys.path.insert(0,str(ROOT/'Forschung/Quellmodule/GroDenKiModulwerkstatt09'))
from GroDenKiBeziehungsSuchkern import Suchkern
sys.path.insert(0,str(ROOT/'Module/Einzelmodule'))
from blitz import nutze
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name);print('PASS | '+name)
# Minimal test adapter. Traverse *directed* declared derivation only; generic
# undirected graph reachability is not evidence that a node was derived.
def roots(s,identifier,active=frozenset()):
    if identifier in active:return set(), {'Zyklus:'+identifier}
    obj=s.objekt(identifier)
    if not obj or obj['status']!='bestätigt':return set(), {'unbestätigt:'+identifier}
    edges=[e for e in s.alle() if e['art']=='Beziehung' and e['a']==identifier and e['name']=='stammt aus']
    if not edges:
        return ({identifier},set()) if obj['beschreibung']=='deklarierter Ursprung' else (set(),{'fehlender Ursprung:'+identifier})
    found=set(); gaps=set()
    for e in edges:
        if e['status']!='bestätigt':gaps.add('offene Kante:'+e['kennung']);continue
        a,b=roots(s,e['b'],active|{identifier});found|=a;gaps|=b
    return found,gaps
with tempfile.TemporaryDirectory() as d:
    s=Suchkern(Path(d)/'probe.sqlite')
    q='synthetische September-Testdaten'
    def p(k,origin=False):s.punkt(k,k,'deklarierter Ursprung' if origin else 'Dokument',q,'bestätigt')
    def edge(k,a,b,status='bestätigt',kind='stammt aus'):s.beziehung(k,a,b,kind,'Ursprung zurück',q,q,status)
    p('H01',True);p('H02',True);p('EIGEN',True)
    docs=[f'D{i:03}' for i in range(1,101)]
    for i,k in enumerate(docs):p(k);edge(f'B{i:03}',k,'H01')
    check('100 verschiedene Dokumentknoten vorhanden',len([s.objekt(k) for k in docs])==100)
    check('100 bestätigte fachliche Rückwege zu H01',all(s.weg(k,'H01',fachlich=True,nur_bestaetigt=True) for k in docs))
    r=[roots(s,k) for k in docs]
    check('100 deklarierte Kopien ergeben genau einen Ursprung',set.union(*(a for a,_ in r))=={'H01'} and not any(b for _,b in r))
    check('zweiter Hersteller plus eigener Erfahrungsverbund ergeben drei deklarierte Gruppen',set.union(*(a for a,_ in r),roots(s,'H02')[0],roots(s,'EIGEN')[0])=={'H01','H02','EIGEN'})
    # Nested chain: five citations, one common origin.
    for k in ('HND','BLOG','KI','ZIT1','ZIT2'):p(k)
    for i,(a,b) in enumerate([('HND','H01'),('BLOG','HND'),('KI','BLOG'),('ZIT1','H01'),('ZIT2','KI')]):edge('K'+str(i),a,b)
    check('fünf mehrstufige Herkunftsketten ergeben einen Ursprung',set.union(*(roots(s,k)[0] for k in ('HND','BLOG','KI','ZIT1','ZIT2')))=={'H01'})
    p('MIX');edge('M1','MIX','H01');edge('M2','MIX','H02')
    check('mehrere tatsächliche deklarierte Eltern bleiben getrennt',roots(s,'MIX')==({'H01','H02'},set()))
    p('UNBEKANNT');check('unbekannter Ursprung nicht als unabhängig gezählt',roots(s,'UNBEKANNT')[0]==set() and bool(roots(s,'UNBEKANNT')[1]))
    p('OFFEN');edge('B-OFFEN','OFFEN','H01','offen')
    check('unbestätigter Herkunftsbezug bleibt offen',roots(s,'OFFEN')==(set(),{'offene Kante:B-OFFEN'}))
    p('A');p('B');edge('C1','A','B');edge('C2','B','A')
    check('Zyklus endet ohne erfundenen Ursprung',roots(s,'A')[0]==set() and bool(roots(s,'A')[1]))
    p('ANDERER');edge('ANDERER-B','ANDERER','H01',kind='ist ähnlich')
    check('fachliche Ähnlichkeit ist kein Herkunftsbeleg',bool(s.weg('ANDERER','H01',fachlich=True)) and roots(s,'ANDERER')[0]==set())
    p('VERMISCHT');edge('VM1','VERMISCHT','H01');edge('VM2','VERMISCHT','H02','offen')
    check('teilweise bekannte Herkunft bleibt als unvollständig markiert',roots(s,'VERMISCHT')==({'H01'},{'offene Kante:VM2'}))
    origs=[f'ORI{i:03}' for i in range(100)]
    for k in origs:p(k,True)
    check('Gegenprobe: 100 ausdrücklich getrennte Ursprungskennungen bleiben 100',len(set.union(*(roots(s,k)[0] for k in origs)))==100)
    # This is explicitly a limit: identity/independence is not inferred from truth.
    check('Grenze: zwei falsch als eigenständig deklarierte IDs werden nicht automatisch erkannt',len(roots(s,'ORI001')[0]|roots(s,'ORI002')[0])==2)
    s.schliessen()
    # Existing Blitz only consumes supplied states. 100 messages do not imply
    # 100 independent observations or automatically outweigh counterevidence.
    journal=Path(d)/'blitz.jsonl';e=['Montage','hat Schätzung','Zeit']
    messages=[(e,'bestätigt',k) for k in docs]
    a=nutze(journal,'E100','Hersteller','Montage','Zeit',[e],messages)['nachher']
    check('Blitz speichert 100 Meldungen; zählt sie nicht als 100 Pfade',len(a['herkunft'][0][2])==100 and len(a['kleinste'])==1 and a['aufwand']==0)
    b=nutze(journal,'G1','Hersteller','Montage','Zeit',[e],[(e,'widerlegt','synthetische Gegenprobe')])['nachher']
    check('eine Gegenmeldung bleibt Widerspruch trotz 100 Bestätigungen',b['herkunft'][0][1]=='Widerspruch' and b['aufwand'] is None)
    c=nutze(journal,'K1','Einsatzzeit','Montage','Zeit',[e],[(e,'bestätigt','synthetische eigene Beobachtung')])['nachher']
    check('andere Ziel-/Messkontexte bleiben getrennt',c['herkunft'][0][1]=='bestätigt' and len(c['herkunft'][0][2])==1)
    check('Grenze: Blitz selbst gibt Herkunftsgruppen nicht als eigene Kennzahl zurück','ursprungsgruppen' not in a)
print(json.dumps({'pass':len(checks),'checks':checks,'scope':'deklarierte Quellenbeziehungen; kein automatischer Wahrheits- oder Unabhängigkeitsnachweis'},ensure_ascii=False))


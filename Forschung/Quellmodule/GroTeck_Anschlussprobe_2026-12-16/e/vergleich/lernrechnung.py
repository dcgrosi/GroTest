"""Isolierte Gegenprobe am wiedergewonnenen Stand 6; keine produktive Freigabe.
Aufruf: python lernrechnung.py PFAD_ZUM_ENTPACKTEN_BAND6_ARCHIV
KI-Testableitung: C=F(A,B), Z: mindestens 1% Verbesserung im Trainingsfenster,
K: quadratische Aenderungsnorm; Kandidaten aus Startwerten 2,3 und Addition.
Gradienten, Softmax, Kreuzentropie und L2 sind konventionell, NICHT Dennis' Originalrechnung.
Keine Gewichte geschrieben. Adam ausschließlich in gesonderter Kontrolle.
"""
import sys, pathlib, importlib.util, json, math, random, copy, hashlib
from unittest.mock import patch
p=pathlib.Path(sys.argv[1]).resolve(); source=p/'winzling-stufe-1-2026-11-16.py'; data=p/'Gedaechtnis'/'stand-0006.json'
orig={f:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('winzling_vergleich',source); w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
d=json.loads(data.read_text()); voc=d['vokabular']; checks=[]
def check(n,ok):
    checks.append(bool(ok)); print(('PASS' if ok else 'FAIL')+' | '+n,flush=True); assert ok,n

def state(k):return {n:copy.deepcopy(getattr(k,n)) for n in k.NAMEN}
def put(k,s):
    for n in k.NAMEN:setattr(k,n,copy.deepcopy(s[n]))
def loaded():
    k=w.Kern(len(voc)); assert w.stand_laden(k,voc)==25843;return k
k=loaded(); base=state(k)
check('Stand 6 ueber Original-Ladefunktion geladen', d['stand']==6 and d['vorhang'] is True)
check('119 Zeichen und 11584 Parameter',len(voc)==119 and k.parameter_zahl()==11584)
check('Alle neun Gewichtsmatrizen exakt uebernommen',base==d['parameter'])
check('Alle Parameter endlich',all(math.isfinite(x) for m in base.values() for row in m for x in row))
check('Wiederholtes Laden exakt',state(loaded())==base)
a=[voc.index('a')]*16;b=a[:];b[8:]=[voc.index('b')]*8
pa=k.vorwaerts(a)[0];pb=k.vorwaerts(b)[0]
check('Vorhang: spaetere Zeichen beeinflussen fruehere Ausgaben nicht',max(abs(x-y) for ra,rb in zip(pa[:8],pb[:8]) for x,y in zip(ra,rb))<1e-12)
check('Ausgabeverteilungen endlich und normiert',all(all(math.isfinite(x) and x>=0 for x in r) and abs(sum(r)-1)<1e-10 for r in pa))
train=('a folgt b. b folgt c. c folgt a. ' * 14)
test=('c folgt a. a folgt b. c folgt b. b folgt a. ' * 6)
held=list(w.beispiele(test,voc,12,random.Random(9)))
seq=[2,3]
while len(seq)<7:seq.append(seq[-1]+seq[-2])
alphas=[.05*n/2 for n in seq]
steps=24

def loss(k,ex):return sum(k.verlust(k.vorwaerts(x)[0],y) for x,y in ex)/len(ex)
def proposal(k,old,g,a):
    cost=0.
    for n in k.NAMEN:
        m=[]
        for row,grad in zip(old[n],g[n]):
            delta=[max(-1.,min(1.,-a*z)) for z in grad];cost+=sum(z*z for z in delta);m.append([x+z for x,z in zip(row,delta)])
        setattr(k,n,m)
    return cost
print('VERSUCH | 24 Schritte je Zweig und Folge, zwei Folgen. Kandidaten',alphas,flush=True)
for seed in (1,7):
    samples=list(w.beispiele(train,voc,steps,random.Random(seed)))
    for mode in ('unveraendert','fest-0.05','universal','Adam-Kontrolle'):
        k=loaded(); before=loss(k,held);accepted=0;fallback=0;unchanged=0;regress=0;forward=0
        if mode!='unveraendert':
            for i,(x,y) in enumerate(samples,1):
                probs,buf=k.vorwaerts(x);forward+=1;l=k.verlust(probs,y);g=k.rueckwaerts(x,y,buf,probs)
                if mode=='Adam-Kontrolle':k.adam_schritt(g,i);continue
                with patch.object(k,'adam_schritt',side_effect=AssertionError('Adam verboten')):
                    old=state(k)
                    if mode=='fest-0.05':proposal(k,old,g,.05);continue
                    best=(l,None);choose=None
                    for a in alphas:
                        cost=proposal(k,old,g,a);now=loss(k,[(x,y)]);forward+=1
                        if math.isfinite(now) and now<best[0]:best=(now,a)
                        if math.isfinite(now) and now<=.99*l:choose=(now,a);accepted+=1;break
                    if choose is None:choose=best;fallback+=1
                    if choose[1] is None:put(k,old);unchanged+=1
                    else:proposal(k,old,g,choose[1])
                    if choose[0]>l+1e-12:regress+=1
        after=loss(k,held)
        print(f'MESSUNG | {seed} {mode} Testverlust {before:.8f} -> {after:.8f} | Vorwaerts {forward} | Ziel {accepted} Fallback {fallback} Unveraendert {unchanged} Rueckschritt {regress}',flush=True)
        check(f'{seed} {mode} endlicher Testverlust',math.isfinite(after))
        if mode=='universal':check(f'{seed} Universal-Kandidat: kein Rueckschritt auf aktuellem Trainingsfenster',regress==0 and accepted+fallback==steps)
        if mode=='unveraendert':check(f'{seed} Kontrollstand unveraendert',state(k)==base and before==after)
check('Originalquellen und Archivgewichte bytegleich',all(hashlib.sha256(f.read_bytes()).hexdigest()==h for f,h in orig.items()))
print(f'{sum(checks)}/{len(checks)} erwartete Beobachtungen. Keine Gewichte geschrieben. Keine produktive Integration.',flush=True)

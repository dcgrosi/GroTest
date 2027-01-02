"""Isolierte Anschlussprobe, keine Produktivfreigabe."""
import sys
from pathlib import Path
from itertools import combinations
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09'))
from werkstatt import ModulModul, mod
from pruefmodul_anschluss import Vertrag, quell_hash
COLS=(1,2,4,8,3,5,6,7,9,10,11)
def syndrom(x):
    s=0
    for i,c in enumerate(COLS):
        if x>>i&1: s^=c
    return s
def code(d):
    return [x for x in range(2048) if syndrom(x)==0][:d['anzahl']]
def pruefe(d):
    w=d['woerter']
    return dict(anzahl=len(w),abstand=min((a^b).bit_count() for a,b in combinations(w,2)),korrekt=sum(min(w,key=lambda z:(z^(x^(1<<i))).bit_count())==x for x in w for i in range(11)))
m=ModulModul([mod('R08_CODE',['anzahl'],'woerter','Testcode',code),mod('R08_ABSTAND',['woerter'],'befund','Gegenprobe',pruefe)])
pfad=str(Path(__file__).resolve().relative_to(root))
v={x.name:Vertrag(x.name,'Anschlussprobe',quell_hash(x.arbeit),x.eingang,x.ausgang,x.erlaubt,(pfad,)) for x in m.module}
s={'R08_CODE':lambda w:len(w)==76 and len(set(w))==76 and all(syndrom(x)==0 for x in w),'R08_ABSTAND':dict(anzahl=76,abstand=3,korrekt=836)}
r=m.ausfuehren({'WURZEL':'DENNIS','anzahl':76},'befund',vertraege=v,soll=s)
assert r['status']=='FUND'
print(r)

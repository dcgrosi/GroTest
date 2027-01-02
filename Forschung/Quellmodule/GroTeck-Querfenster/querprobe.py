import json, hashlib, itertools
from pathlib import Path
import winzling
p=Path(__file__).parent
k=winzling.Kern(128)
def h():return hashlib.sha256(repr([getattr(k,n) for n in k.NAMEN]).encode()).hexdigest()
before=h(); rows=[]; cache={}
def lesen(s):
 if s not in cache:
  probs,_=k.vorwaerts([ord(c) for c in s]);cache[s]=tuple(x for row in probs for x in row)
 return cache[s]
for line in (p/'Lernspur.jsonl').read_text().splitlines():
 d=json.loads(line)
 for edge,status,origin in d['nachher']['herkunft']:
  t=json.dumps({'kontext':d['eingang']['kontext'],'bezug':edge,'status':status},ensure_ascii=True,sort_keys=True)
  f=[t[i:i+16].ljust(16) for i in range(0,len(t),16)]
  rows.append((d['eingang']['kennung'],t,f,[lesen(s) for s in f]))
results=[]; collisions=0
for (a,t,f,v),(b,u,g,w) in itertools.combinations(rows,2):
 if a==b:continue
 matches=[]
 for i,x in enumerate(v):
  for j,y in enumerate(w):
   if x==y:
    matches.append([i,j]);collisions+=f[i]!=g[j]
 results.append(dict(a=a,b=b,identisch=t==u,gleichposition=sum(i==j for i,j in matches),quer=sum(i!=j for i,j in matches),vergleiche=len(v)*len(w),treffer=matches))
# kontrollierte Verschiebung um ein ganzes Fenster und um ein Zeichen
s='abcdefghijklmnop'; t='qrstuvwxyzABCDEF'; v=[lesen(s),lesen(t)]; w=[lesen('0123456789ABCDEF'),*v]; assert v[0]==w[1] and v[1]==w[2]
u='X'+s+t; z=[lesen(u[i:i+16].ljust(16)) for i in range(0,len(u),16)]; assert not any(x==y for x in v for y in z)
# gleitendes Fenster findet dieselben Zeichen nach Verschiebung
assert lesen(u[1:17])==v[0] and lesen(u[17:33])==v[1]
assert h()==before
out=dict(paare=len(results),vergleiche=sum(r['vergleiche'] for r in results),quer_treffer=sum(r['quer'] for r in results),verschiedene_mit_quer=sum(not r['identisch'] and r['quer']>0 for r in results),neue_paare=sum(not r['identisch'] and r['quer']>0 and not r['gleichposition'] for r in results),kollisionen=collisions,gewichte_unveraendert=True,kontrollen=['Ganzfensterverschiebung erkannt','Einzelzeichenverschiebung im festen Raster nicht erkannt','Gleitendes Fenster erkennt Einzelzeichenverschiebung'],details=results)
(p/'Querfenster.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print({k:v for k,v in out.items() if k!='details'})

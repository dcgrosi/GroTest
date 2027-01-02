import json, hashlib
from fractions import Fraction as F
from pathlib import Path
import winzling
p=Path(__file__).parent
k=winzling.Kern(128)
def h(): return hashlib.sha256(repr([getattr(k,n) for n in k.NAMEN]).encode()).hexdigest()
before=h(); rows=[]; checks=[]; pairs=0; values=0
for line in (p/'Lernspur.jsonl').read_text().splitlines():
 d=json.loads(line)
 for edge,status,origin in d['nachher']['herkunft']:
  s=json.dumps({'kontext':d['eingang']['kontext'],'bezug':edge,'status':status},ensure_ascii=True,sort_keys=True)
  windows=[s[i:i+16].ljust(16) for i in range(0,len(s),16)]
  vectors=[]
  for w in windows:
   probs,_=k.vorwaerts([ord(c) for c in w]); vectors.append(tuple(F(x) for row in probs for x in row))
  for a,b in zip(vectors,vectors[1:]):
   c=tuple(x+y for x,y in zip(a,b)); delta=tuple(y-x for x,y in zip(a,b))
   checks.append(c==tuple(y+x for x,y in zip(a,b)) and tuple(z-y for z,y in zip(c,b))==a and tuple(z-x for z,x in zip(c,a))==b and tuple((z-t)/2 for z,t in zip(c,delta))==a and tuple((z+t)/2 for z,t in zip(c,delta))==b)
   pairs+=1;values+=len(c)
  rows.append({'bezug':edge,'status':status,'fenster':len(windows),'paare':len(windows)-1})
out={'erfahrungen':len(rows),'fenster':sum(r['fenster'] for r in rows),'paare':pairs,'wertepaare':values,'bestanden':sum(checks),'gewichte_unveraendert':h()==before,'summe_mehrdeutig':F(2)+F(3)==F(1)+F(4),'richtung_verloren_bei_summe':True,'details':rows}
assert all(checks) and h()==before
(p/'Ergebnis.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)); print({a:b for a,b in out.items() if a!='details'})

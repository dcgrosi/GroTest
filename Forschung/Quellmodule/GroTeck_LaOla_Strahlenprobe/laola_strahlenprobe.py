from fractions import Fraction as F
from pathlib import Path
import sys,tempfile
sys.path[:0]=[str(Path(__file__).parent/p) for p in ('w','b')]
from laola09 import Welle,Bezug
from goldblitz import blitz

def prime(n):
 return n>=2 and all(n%d for d in range(2,int(n**.5)+1))
class Anschluss:
 # KI-Testadapter: Ereignisidentitaet statt Statuswechsel; keine echte Zustellung.
 def __init__(self,w): self.w=w; self.spur={}
 def melden(self,id,quelle,rueckweg):
  e=(quelle,rueckweg)
  if id in self.spur:
   if self.spur[id]!=e: raise ValueError('Konflikt')
   return ()
  z=self.w.reichweite('LERNPUFFER');self.spur[id]=e
  return z
w=Welle([Bezug('LERNPUFFER','WINZLING',True,True,True,True),Bezug('LERNPUFFER','FORM',True,False,True,True)])
a=Anschluss(w); alt={F(i,24) for i in range(24)}
with tempfile.TemporaryDirectory() as td:
 for s in range(1,11):
  n=24*2**s; alle={F(i,n) for i in range(n)}; neu=alle-alt
  p={F(i,n) for i in range(3,n,2) if prime(i)}
  assert alt<=alle and len(neu)==n//2 and p<=neu
  # Beidseitige Nachbarn der neuen Position, als explizite gerichtete Kanten.
  kanten=[edge for i in range(3,n,2) if prime(i) for edge in [('A',str(F(i,n))),(str(F(i,n)),'B')]]
  t=blitz(Path(td)/'blitz.jsonl',str(s),'Strahlen','A','B',kanten)['anfrage']['treffer']
  assert set(t)=={str(x) for x in p}
  for x in p:
   i=int(x*n); l=F(i-1,n); r=F(i+1,n)%1
   assert l in alt and r in alt
   id=str(x); q=(str(l),str(r)); assert a.melden(id,'Halbierung',q)==('WINZLING',)
   assert not a.melden(id,'Halbierung',q)
  print(s,n,len(neu),len(p),'PASS')
  alt=alle
 print('Ereignisse',len(a.spur))
 try: a.melden(next(iter(a.spur)),'anders','anders')
 except ValueError: print('Konflikt PASS')
 else: raise AssertionError('Konflikt')

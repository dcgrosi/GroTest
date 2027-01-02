from goldblitz import blitz
from pathlib import Path
import tempfile,subprocess,sys,json
k=[('A','B'),('A','C'),('B','D'),('C','D'),('A','E'),('D','F')]
def test(p):
 def run(i,u=None,c='Probe',a='A',d='D'):return blitz(p,str(i),c,a,d,k,u)
 t=run(1)
 assert t['rang']==['B','C'] and t['vorher']==t['nachher']
 t=run(2,('C',True))
 assert t['neuer_rang']==['C','B'] and t['verlust'][1]<t['verlust'][0]
 auftrag=dict(kennung='3',kontext='Probe',start='A',ziel='D',kanten=k)
 q=p.with_suffix('.json')
 q.write_text(json.dumps(auftrag),encoding='utf8')
 r=json.loads(subprocess.check_output([sys.executable,'goldblitz.py',str(p),str(q)]))
 assert r['rang']==['C','B'] and r['vorher']==t['nachher']
 assert run(4,c='Andere')['vorher']=={'B':0,'C':0}
 assert run(5,a='D',d='A')['rang']==[]
 r=run(6,('C',False))
 assert r['neuer_rang']==['B','C'] and r['verlust'][1]<r['verlust'][0]
 assert run(6,('C',False))==r and len(p.read_text().splitlines())==6
 for i,u in [(6,('C',True)),(7,('E',True))]:
  try:run(i,u)
  except ValueError:pass
  else:raise AssertionError
 assert len(p.read_text().splitlines())==6
 print(p.read_text())
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as d:test(Path(d)/'probe.jsonl')

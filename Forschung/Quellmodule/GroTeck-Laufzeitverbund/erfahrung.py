"""Neuer Adapter: bestätigte Erfahrungen je Bedarf und Anbieter, keine Gewichtsänderung."""
import contextlib,io,json,tempfile
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
 import probe as basis

def lesen(p):
 return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
def merken(p,bedarf,modul,ergebnis,beleg):
 assert ergebnis in ('BESTAETIGT','FEHLER') and beleg
 with p.open('a') as f:f.write(json.dumps(dict(bedarf=bedarf,modul=modul,ergebnis=ergebnis,beleg=beleg),ensure_ascii=False)+'\n')
def wahl(p,bedarf,angebote,wurzel='DENNIS',erlaubt=True):
 kandidaten=sorted(k for k,a in angebote.items() if bedarf in a and k in basis.nodes)
 status=basis.tor(wurzel=='DENNIS',bool(bedarf),bool(kandidaten),erlaubt,True)
 if status!='WEITER':return status,None
 historie=lesen(p)
 # Keine erfundene Gewichtung: nur bestätigte, nicht widerlegte Erfahrung bevorzugen.
 gut=[k for k in kandidaten if any(e['bedarf']==bedarf and e['modul']==k and e['ergebnis']=='BESTAETIGT' for e in historie) and not any(e['bedarf']==bedarf and e['modul']==k and e['ergebnis']=='FEHLER' for e in historie)]
 if len(kandidaten)==1:return 'WEITER',kandidaten[0]
 return ('WEITER',gut[0]) if len(gut)==1 else ('VORLEGEN',None)
def test():
 p=Path('Erfahrungen.jsonl');p.unlink(missing_ok=True)
 b='auftrag.offene_frage';f='W-FIRMA-SOFTWARE';l='W-SPIEGELWESEN';a={f:{b},l:{b}};out=[]
 def check(name,got,want):
  assert got==want,(name,got,want);out.append(dict(test=name,ergebnis=got))
 check('Mehrdeutigkeit vorher',wahl(p,b,a),('VORLEGEN',None))
 with tempfile.TemporaryDirectory() as t:
  t=Path(t);s=basis.luna.Speicher(str(t/'L.db'));basis.beispiele(s);v=basis.Verbund(t,s)
  try:
   r=v.frage('Auftrag A');check('Originalabruf',r['frage'],'Welcher Möbeltyp?');merken(p,b,f,'BESTAETIGT','Originalabruf: erwartete Frage bestätigt')
  finally:v.schliessen();s.db.close()
 check('Auswahl nach Erfahrung',wahl(p,b,a),('WEITER',f))
 check('Erneutes Einlesen',wahl(Path(str(p)),b,a),('WEITER',f))
 check('Keine Übertragung auf fremden Bedarf',wahl(p,'wissen.herkunft',{f:{'wissen.herkunft'},l:{'wissen.herkunft'}}),('VORLEGEN',None))
 check('Keine Freigabe',wahl(p,b,a,erlaubt=False),('VORLEGEN',None))
 check('Fremde Wurzel',wahl(p,b,a,wurzel='FREMD'),('STOPP:WURZEL',None))
 merken(p,b,f,'FEHLER','Künstlicher Gegenbeleg: Auswahl nicht zuverlässig')
 check('Widerspruch stoppt Bevorzugung',wahl(p,b,a),('VORLEGEN',None))
 check('Historie erhalten',len(lesen(p)),2)
 Path('Lernpruefung.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':test()

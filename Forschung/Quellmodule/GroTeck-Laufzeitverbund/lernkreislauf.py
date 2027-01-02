"""Neuer Testadapter: Ergebnis -> Bedarf. Keine produktive Freigabe."""
import contextlib,io,json,tempfile
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
 import probe as basis
from erfahrung import merken, lesen
from laufzeitwahl import auswahl
from test13 import werte
from felder import FELDER

def lauf(p,antworten,erlaubt=True,wurzel='DENNIS',auftrag='Auftrag A',konflikt=False):
 s=basis.luna.Speicher(str(p/'L.db'));basis.beispiele(s);v=basis.Verbund(p,s)
 journal=[];historie=p/'Lernspur.jsonl';bedarf='auftrag.offene_frage';r=None
 # Neue explizite Angebote am vorhandenen Software- und Spiegelwesen-Knoten.
 basis.angebote['W-FIRMA-SOFTWARE'].add('auftrag.beleg_speichern')
 basis.angebote['W-SPIEGELWESEN'].add('gespraech.rueckfrage')
 def abruf():
  x=v.frage(auftrag)
  if x['vorlage_vollstaendig']:return 'FERTIG_OHNE_FREIGABE',x
  if x['felder'][x['fehlt'][0]]['zustand']=='Widerspruch':return 'KONFLIKT',x
  return 'gespraech.rueckfrage',x
 def rueckfrage():
  f=r['fehlt'][0]
  if f not in antworten:return 'WARTET_AUF_MENSCH',r
  return 'auftrag.beleg_speichern',r
 def speichern():
  f=r['fehlt'][0];w,ja=antworten[f]
  if ja is not True:return 'ABGELEHNT',r
  if not v.bestaetigen(auftrag,f,w,'Synthetischer Testbeleg',ja):return 'UNGUELTIG',r
  return 'auftrag.offene_frage',r
 dispatch={'auftrag.offene_frage':abruf,'gespraech.rueckfrage':rueckfrage,'auftrag.beleg_speichern':speichern}
 try:
  if konflikt:v.bestaetigen(auftrag,'Kunde','Anderer Testkunde','Gegenprobe',True)
  for _ in range(50):
   a=auswahl(historie,bedarf,basis.angebote,wurzel,erlaubt)
   if a['status']!='WEITER':return a['status'],journal,r
   modul=a['modul']
   # Fachaufrufe nur für den tatsächlich implementierten Anbieter.
   erwartet='W-SPIEGELWESEN' if bedarf=='gespraech.rueckfrage' else 'W-FIRMA-SOFTWARE'
   if modul!=erwartet:return 'VORLEGEN',journal,r
   folge,r=dispatch[bedarf]()
   journal.append(dict(bedarf=bedarf,wahl=a,frage=r['frage'],offen=len(r['fehlt']),folge=folge,rueckweg=list(reversed(a['weg']))))
   # Nur überprüfbare lokale Ergebnisse, keine Bestätigung aus bloßem Aufruf.
   if bedarf=='auftrag.beleg_speichern' and folge=='auftrag.offene_frage':
    feld=r['fehlt'][0]; nach=v.frage(auftrag)
    if feld not in nach['fehlt']:
     merken(historie,bedarf,modul,'BESTAETIGT',f'{auftrag}: {feld} nach bestätigter Speicherung erneut geprüft')
   if folge not in dispatch:return folge,journal,r
   bedarf=folge
  return 'GRENZE',journal,r
 finally:v.schliessen();s.db.close()

def test():
 out={};antworten=dict(zip(FELDER,[(w,True) for w in werte]))
 for name,a,kw,erwartet in [('voll',antworten,{},'FERTIG_OHNE_FREIGABE'),('warten',{}, {},'WARTET_AUF_MENSCH'),('nein',{'moebeltyp':('Schrank',False)}, {},'ABGELEHNT'),('gesperrt',antworten,{'erlaubt':False},'VORLEGEN'),('fremd',antworten,{'wurzel':'FREMD'},'STOPP:WURZEL'),('konflikt',antworten,{'konflikt':True},'KONFLIKT')]:
  with tempfile.TemporaryDirectory() as t:
   status,j,r=lauf(Path(t),a,**kw);assert status==erwartet,(name,status,erwartet)
   if name=='voll':
    assert len(lesen(Path(t)/'Lernspur.jsonl'))==10;assert len(j)==31 and not r['freigegeben'] and not r['fehlt'];status2,j2,r2=lauf(Path(t),{});assert status2==status and len(j2)==1
    status3,j3,r3=lauf(Path(t),{},auftrag='Auftrag B');assert len(r3['fehlt'])==13
   if name!='voll':assert not lesen(Path(t)/'Lernspur.jsonl')
   out[name]=dict(status=status,schritte=j,erfahrungen=lesen(Path(t)/'Lernspur.jsonl'))
 Path('Lernkreislauf-Ergebnis.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print({k:(v['status'],len(v['schritte'])) for k,v in out.items()})
if __name__=='__main__':test()

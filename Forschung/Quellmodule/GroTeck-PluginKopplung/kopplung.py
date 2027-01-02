import importlib.util,sys,json
from pathlib import Path
from blitz import nutze
p=Path(__file__).parent
s=importlib.util.spec_from_file_location('grocode',p/'grocode-interpreter-2026-12-09.py');g=importlib.util.module_from_spec(s);sys.modules[s.name]=g;s.loader.exec_module(g)
original=(p/'GroDenKiModulwahl08.gro').read_text()
angebote={'Quellcode':('GitLab','https://gitlab.com/groteck-group/KiBi'),'Ringrechnung':('Notion','https://example.invalid/notion-test'),'Gesamtstand':('Drive','https://example.invalid/drive-test')}
def tor(w,b,a,e,n):
 l=g.Läufer();l.laufe(g.lese(original+'\ndurchlass('+','.join(str(int(x)) for x in (w,b,a,e,n))+')⇒ergebnis.\n'));return l.welt['ergebnis']
def plan(bedarf,wurzel,erlaubt,neu=True):
 a=angebote.get(bedarf);status=tor(wurzel=='Dennis',bool(bedarf),bool(a),erlaubt,neu)
 if status!='WEITER':return {'stand':status}
 plattform,quelle=a
 kanten=[['Bedarf:'+bedarf,'benötigt',plattform],[plattform,'bietet',quelle],[quelle,'Rückgabe an','Ausgang:'+bedarf]]
 r=nutze(p/'Lernspur.jsonl','Plan:'+bedarf,'Plugin-Leseprobe','Bedarf:'+bedarf,'Ausgang:'+bedarf,kanten)
 return {'stand':status,'plattform':plattform,'quelle':quelle,'weg':r['nachher']['kleinste'],'offen':r['nachher']['aufwand']}
if __name__=='__main__':
 tests=[]
 for b,w,e,n,s in [('Quellcode','Dennis',True,True,'WEITER'),('Ringrechnung','Dennis',True,True,'WEITER'),('Gesamtstand','Dennis',True,True,'WEITER'),('Unbekannt','Dennis',True,True,'LUECKE'),('Quellcode','Andere',True,True,'STOPP:WURZEL'),('Quellcode','Dennis',False,True,'VORLEGEN'),('Quellcode','Dennis',True,False,'RUHE'),('','Dennis',True,True,'SCHLAFEN')]:
  r=plan(b,w,e,n);assert r['stand']==s,(r,s);tests.append({'bedarf':b,'ergebnis':r})
 (p/'Pruefung.json').write_text(json.dumps(tests,ensure_ascii=False,indent=2));print(json.dumps(tests,ensure_ascii=False))

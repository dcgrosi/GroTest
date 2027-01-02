from kopplung import *
befunde={'Quellcode':{'dateien':['README.md','WERKSTATT.md'],'projekt':'TEST-PROJEKT'},'Ringrechnung':{'titel':'Der goldene Blitz – Ringketten, Universalformel und Rückweg | 13.12.2026','befund':'Notion-Seite gelesen'},'Gesamtstand':{'titel':'GroTeck – Gesamtarbeitsstand 18. Dezember 2026','zeichen':12182}}
# Historische Befunde, für öffentliche Demonstration mit Platzhaltern.
for b,antwort in befunde.items():
 r=plan(b,'Dennis',True);k=r['weg'][0];assert r['stand']=='WEITER'
 er=nutze(p/'Lernspur.jsonl','Rueckgabe:'+b,'Plugin-Leseprobe','Bedarf:'+b,'Ausgang:'+b,k,[(x,'bestätigt','Historischer Demonstrationsbefund; '+r['quelle']) for x in k]);assert er['nachher']['aufwand']==0
 print(b,er['vorher']['aufwand'],er['nachher']['aufwand'])
(p/'Rueckgaben.json').write_text(json.dumps(befunde,ensure_ascii=False,indent=2))

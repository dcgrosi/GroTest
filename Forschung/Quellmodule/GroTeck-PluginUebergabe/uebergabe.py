import json
from pathlib import Path
from kopplung import plan, nutze
from uuid import uuid4

def auftrag(bedarf,wurzel,erlaubt):
    r=plan(bedarf,wurzel,erlaubt)
    if r['stand']!='WEITER': return r
    return {**r,'bedarf':bedarf,'kennung':uuid4().hex}

def ruecklauf(a,b,journal):
    if a['stand']!='WEITER' or b.get('kennung')!=a['kennung'] or b.get('quelle')!=a['quelle'] or b.get('plattform')!=a['plattform']:
        raise ValueError('Rückgabe passt nicht zum Auftrag')
    k=a['weg'][0]
    meldungen=[(x,'bestätigt','Leseantwort '+a['kennung']+' '+a['quelle']) for x in k] if b.get('erfolg') is True else []
    return nutze(journal,'Rückgabe:'+a['kennung'],'Plugin-Übergabe','Bedarf:'+a['bedarf'],'Ausgang:'+a['bedarf'],k,meldungen)

def lauf(bedarf,wurzel,erlaubt,lesen,journal):
    a=auftrag(bedarf,wurzel,erlaubt)
    if a['stand']!='WEITER': return a
    return ruecklauf(a,lesen(a),journal)

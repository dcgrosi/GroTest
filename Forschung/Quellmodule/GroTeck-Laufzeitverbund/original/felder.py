"""GroTeck · Feldprüfung für einen Auftrag. Keine Auftragsfreigabe."""
import json,re
import stufe6 as s
import modul_ubu_lernen as ubu
from auftrag import datum,MODUL
from fragen import FELD_FRAGEN, AUFTRAG_BEZUEGE
from blitz import nutze
FELDER=tuple(MODUL['pflichtfelder'])
def schluessel(x):
    return re.sub(r'[ /]+','_',x.strip().casefold().replace('ö','oe').replace('ä','ae'))
def klar(x):
    return isinstance(x,str) and bool(x.strip()) and not re.search(r'[|\r\n]',x) and x.strip().casefold() not in ('?','-','unbekannt','noch unbekannt','nicht bekannt','ungeklärt','nicht angegeben','herkunft unbekannt')
def wert(f,x):
    if not klar(x):return None
    x=x.strip()
    if f=='datum':return datum('Datum '+x)
    if MODUL['feldregeln'].get(f)=='ja_nein':
        return {'j':'ja','ja':'ja','n':'nein','nein':'nein'}.get(x.casefold())
    if x.casefold() in ('keine angabe','noch offen') and f!='status':return None
    return x
def auftragsname(a):
    return klar(a) and a.startswith('Auftrag ') and klar(a[8:]) and a==a.strip() and a[8:]==a[8:].strip()
def aufnehmen(db,satz,quelle,ja=False):
    if ja is not True or not klar(quelle):return None
    e=ubu.verstehe(satz)
    v=ubu.verarbeite(e)['luna_lernvorschlag'] if e else None
    if not v or not auftragsname(v['von']):return None
    f=schluessel(v['wort'])
    if f not in FELDER:return None
    w=wert(f,v['wert'])
    if w is None:return None
    return s.wissen_hinzufuegen(db,f+' '+w,'bestätigt',quelle.strip(),gilt_unter=v['von'],entstanden_aus=satz,ja=True)
def pruefe(db,auftrag,journal,ereignis):
    if not auftragsname(auftrag) or not klar(ereignis):raise ValueError('Kennung fehlt')
    daten={f:{} for f in FELDER}
    streit=set()
    for i,t,q in db.execute('SELECT id,aussage,quelle FROM wissen WHERE gilt_unter=? ORDER BY id',(auftrag,)):
        if not klar(q):continue
        for f in FELDER:
            m=re.fullmatch(re.escape(f)+r'(?:\s*[:=]\s*|\s+)(.+)',t.strip(),re.I)
            if not m:continue
            w=wert(f,m[1])
            if w is None:continue
            z=s.effektiver_zustand(db,i)
            if z=='widersprüchlich':streit.add(f)
            if z=='bestätigt':daten[f].setdefault(w,[]).append([i,q])
            break
    ergebnis={}
    for f,werte in daten.items():
        konflikt=f in streit or len(werte)>1
        ziel='Feld/'+f
        kanten=[];meld=[]
        for w,belege in werte.items():
            for i,q in belege:
                b='Beleg/'+str(i)
                for k in ([auftrag,'belegt durch',b],[b,f,'Wert/'+w],['Wert/'+w,'erfüllt',ziel]):
                    kanten.append(k)
                    if not konflikt or k[1]!='erfüllt':meld.append([k,'bestätigt',q])
        if not kanten:kanten=[[auftrag,'offen',ziel]]
        ctx=json.dumps([auftrag,f,werte,konflikt],ensure_ascii=False)
        e=nutze(journal,json.dumps([ereignis,auftrag,f]),ctx,auftrag,ziel,kanten,meld)['nachher']
        ok=len(werte)==1 and not konflikt and e['aufwand']==0
        ergebnis[f]=dict(wert=next(iter(werte)) if ok else None,
            zustand='Widerspruch' if konflikt else ('belegt' if ok else 'offen'),
            belege=werte,wege=e['kleinste'] if ok else [])
    fehlen=[f for f in FELDER if ergebnis[f]['wert'] is None]
    frage=None
    if fehlen:
        f=fehlen[0]
        frage=('Widerspruch klären. ' if ergebnis[f]['zustand']=='Widerspruch' else '')+FELD_FRAGEN[f]
    return dict(auftrag=auftrag,felder=ergebnis,fehlt=fehlen,frage=frage,
                bezuege={f:ergebnis[f]['wert'] for f in AUFTRAG_BEZUEGE if ergebnis[f]['wert'] is not None},
                vorlage_vollstaendig=not fehlen,freigegeben=False)

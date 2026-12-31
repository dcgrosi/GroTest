"""GroTeck · Goldener Blitz E1 · Dennis. Lokale Einzelprozessprobe."""
import json
from pathlib import Path

def nutze(journal,kennung,kontext,start,ziel,bezuege,meldungen=()):
    """Ein Bezug = [von, Beziehungswort, nach]. Meldung = [Bezug, Stand, Quelle].
    Aufrufer übergibt nur für diesen Bedarf zulässige Bezüge und geprüfte Meldungen.
    """
    def wort(x):
        if not isinstance(x,str) or not x.strip(): raise ValueError('Kennung fehlt')
        return x
    def bezug(b):
        if not isinstance(b,(list,tuple)) or len(b)!=3: raise ValueError('U-B-U fehlt')
        return tuple(map(wort,b))
    for x in (kennung,kontext,start,ziel): wort(x)
    if start==ziel: raise ValueError('Start und Ziel getrennt angeben')
    kanten=list(dict.fromkeys(map(bezug,bezuege)))
    neu=[]
    for b,s,q in meldungen:
        b=bezug(b)
        if b not in kanten or s not in ('bestätigt','widerlegt','veraltet','offen','nicht zugänglich'):
            raise ValueError('Bezug oder Stand unzulässig')
        m=[list(b),s,wort(q)]
        if m not in neu: neu.append(m)
    eingang=dict(wurzel='Dennis',kennung=kennung,kontext=kontext,start=start,ziel=ziel,
                 bezuege=list(map(list,kanten)),meldungen=neu)
    pfad=Path(journal)
    spur={}
    def merke(e):
        for b,s,q in e['meldungen']:
            spur.setdefault(tuple(b),[]).append([e['kennung'],s,q])
    if pfad.exists():
        with pfad.open(encoding='utf8') as f:
            for zeile in f:
                alt=json.loads(zeile)
                if alt['fassung']!='E1': raise ValueError('Fremdes Journal')
                e=alt['eingang']
                if e['wurzel']!='Dennis': raise ValueError('Andere Wurzel')
                if e['kennung']==kennung:
                    if e!=eingang: raise ValueError('Kennung anders belegt')
                    return alt
                if e['kontext']==kontext: merke(e)
    # Zwei Suchrichtungen. Jede Teilspur besucht einen Punkt höchstens einmal.
    def spuren(p,richtung,besucht):
        yield p,()
        for b in kanten:
            if b[richtung]!=p or b[2-richtung] in besucht: continue
            n=b[2-richtung]
            for t,rest in spuren(n,richtung,besucht|{n}):
                yield t,(b,)+rest
    rechts={}
    for t,r in spuren(ziel,2,{ziel}): rechts.setdefault(t,[]).append(r)
    wege={}
    for t,l in spuren(start,0,{start}):
        for r in rechts.get(t,[]):
            weg=l+r[::-1]
            if len({start}|{b[2] for b in weg})==len(weg)+1:
                wege.setdefault(weg,[]).append(t)
    def auskunft():
        def stand(b):
            aktiv=set()
            for _,s,_ in spur.get(b,[]):
                if s=='veraltet': aktiv.clear()
                elif s in ('bestätigt','widerlegt'): aktiv.add(s)
            if len(aktiv)>1: return 'Widerspruch'
            if aktiv: return next(iter(aktiv))
            return 'offen'
        pfade=[]
        for weg,treff in wege.items():
            offen=[list(b) for b in weg if stand(b)=='offen']
            stop=[list(b) for b in weg if stand(b) in ('Widerspruch','widerlegt')]
            pfade.append(dict(weg=list(map(list,weg)),treffpunkte=treff,offen=offen,
                              aufwand=None if stop else len(offen),halt=stop))
        minimum=min((p['aufwand'] for p in pfade if not p['halt']),default=None)
        return dict(pfade=pfade,kleinste=[p['weg'] for p in pfade if not p['halt'] and p['aufwand']==minimum],
                    aufwand=minimum,herkunft=[[list(b),stand(b),spur.get(b,[])[:]] for b in kanten])
    vor=auskunft()
    merke(eingang)
    ergebnis=dict(fassung='E1',eingang=eingang,vorher=vor,nachher=auskunft())
    with pfad.open('a',encoding='utf8') as f:
        f.write(json.dumps(ergebnis,ensure_ascii=False)+'\n')
    return ergebnis

if __name__=='__main__':
    import sys
    auftrag=json.loads(Path(sys.argv[2]).read_text(encoding='utf8'))
    print(json.dumps(nutze(sys.argv[1],**auftrag)['nachher'],ensure_ascii=False,indent=2))

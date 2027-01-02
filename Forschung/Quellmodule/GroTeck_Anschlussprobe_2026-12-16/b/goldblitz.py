"""GroTeck • Goldener Blitz 0.1 • Dennis • isolierte Lernprobe, Python 3.10+
Nur freigegebene, pseudonyme Kennungen verwenden. Ein Schreiber je Journal.
Die Datei im synchronisierten Ordner wird lokal ergänzt. Kein eigener Cloudzugang.
"""
import json, math, sys
from pathlib import Path

def blitz(datei, kennung, kontext, start, ziel, kanten, urteil=None):
    """Gerichtete Zwei-Schritt-Wege. Urteil = (Treffpunkt, True/False) oder None."""
    pfad=Path(datei)
    bisher=[json.loads(s) for s in pfad.read_text(encoding='utf8').splitlines()] if pfad.exists() else []
    links={v for u,v in kanten if u==start}
    rechts={u for u,v in kanten if v==ziel}
    wege=sorted((links & rechts)-{start,ziel})
    anfrage=dict(wurzel='Dennis',id=kennung,kontext=kontext,start=start,ziel=ziel,
                 treffer=wege,urteil=list(urteil) if urteil is not None else None)
    nutzungen=0
    w=dict.fromkeys(wege,0.)
    for alt in bisher:
        a=alt['anfrage']
        if a['id']==kennung:
            if a!=anfrage: raise ValueError('Kennung bereits anders belegt')
            return alt
        if all(a[k]==anfrage[k] for k in ('wurzel','kontext','start','ziel')):
            nutzungen+=1
            for m in wege:
                if m in alt['nachher']: w[m]=alt['nachher'][m]
    def rang(d): return sorted(d,key=lambda m:(-d[m],m))
    neu=w.copy()
    eintrag=dict(anfrage=anfrage,nutzung=nutzungen+1,vorher=w,rang= rang(w),schritt=0.)
    if urteil is not None:
        m,ja=urteil
        if m not in w or type(ja)!=bool: raise ValueError('Unpassende Rückmeldung')
        # Binäre Vorhersage je Weg. Stabile logarithmische Verlustfunktion.
        def verlust(x):
            z=-x if ja else x
            return max(z,0)+math.log1p(math.exp(-abs(z)))
        x=w[m]
        p=1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))
        g=p-int(ja)
        basis=verlust(x)
        beste=(basis,0.,x)
        for n in (2,3,5,8,13,21,34):
            alpha=.05*n/2
            y=x+max(-1.,min(1.,-alpha*g))
            l=verlust(y)
            if l<beste[0]: beste=(l,alpha,y)
            if l<=.99*basis: break
        l,alpha,neu[m]=beste
        eintrag.update(schritt=alpha,verlust=[basis,l])
    eintrag.update(nachher=neu,neuer_rang=rang(neu))
    with pfad.open('a',encoding='utf8') as f:
        f.write(json.dumps(eintrag,ensure_ascii=False)+'\n')
    return eintrag

if __name__=='__main__':
    # Aufruf mit Journalpfad und JSON-Auftrag als Dateipfad
    print(json.dumps(blitz(sys.argv[1],**json.loads(Path(sys.argv[2]).read_text(encoding='utf8'))),indent=2))

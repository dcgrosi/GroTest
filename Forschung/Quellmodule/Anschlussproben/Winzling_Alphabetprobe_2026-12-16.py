"""Isolierte Gegenprobe, keine produktive Freigabe. Aufruf: python SCRIPT PFAD_WERKSTATT09"""
import sys, tempfile, hashlib, json, copy, random, math
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import winzling as w
A='test a folgt b. test b folgt a. '
B='test a folgt A. test A folgt Ω. test Ω folgt a. '
old=sorted(set(A)); new=sorted(set(A+B)); added=sorted(set(new)-set(old))
count=0
def check(label,v):
    global count
    assert v,label
    count+=1;print('PASS | '+label,flush=True)
def train(k,text,v,n,start=0):
    for i,(x,y) in enumerate(w.beispiele(text,v,n,random.Random(42+start)),start+1):
        p,c=k.vorwaerts(x);k.adam_schritt(k.rueckwaerts(x,y,c,p),i)
def measure(k,v,text):
    x=[v.index(c) for c in text[:w.T_FENSTER]]; y=[v.index(c) for c in text[1:w.T_FENSTER+1]]
    return k.verlust(k.vorwaerts(x)[0],y)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as t:
    w.GEDAECHTNIS=Path(t)/'Gedaechtnis'
    k=w.Kern(len(old));train(k,A*12,old,12);f=w.stand_speichern(k,old,12); h=digest(f)
    data=json.loads(f.read_text()); orig=copy.deepcopy(data['parameter'])
    try:w.stand_laden(w.Kern(len(new)),new); refused=False
    except SystemExit:refused=True
    check('Original verweigert geaendertes Alphabet ohne Ueberschreiben',refused and digest(f)==h)
    # Neue Testidee, nicht vorhandene Originalfunktion: gemeinsames Zeichen als Identitaet.
    # E wird als Einbettung UND als Ausgabematrix verwendet. Alle anderen Matrizen behalten.
    bigger=w.Kern(len(new)); ix={c:i for i,c in enumerate(new)}
    for name in k.NAMEN:
        if name=='E':
            for i,c in enumerate(old):bigger.E[ix[c]]=copy.deepcopy(orig['E'][i])
        else:setattr(bigger,name,copy.deepcopy(orig[name]))
    check('Alle alten Zeichenzeilen und sonstigen Parameter exakt uebernommen',all(bigger.E[ix[c]]==orig['E'][i] for i,c in enumerate(old)) and all(getattr(bigger,n)==orig[n] for n in k.NAMEN if n!='E'))
    check('Neue Zeichen, alte Adressen duerfen sich verschieben',len(new)>len(old) and any(ix[c]!=i for i,c in enumerate(old)) and bigger.V==len(new))
    x=[old.index(c) for c in A[:w.T_FENSTER]]; xx=[ix[old[i]] for i in x]
    p0,c0=k.vorwaerts(x);p1,c1=bigger.vorwaerts(xx)
    err=max(abs(p0[t][i]-p1[t][ix[c]]/sum(p1[t][ix[z]] for z in old)) for t in range(len(x)) for i,c in enumerate(old))
    check('Alte interne Darstellung exakt und bedingte alte Verteilung erhalten',c0['x2']==c1['x2'] and err<1e-12)
    raw=max(abs(p0[t][i]-p1[t][ix[c]]) for t in range(len(x)) for i,c in enumerate(old))
    check('Neue Softmax-Normierung aendert absolute alte Wahrscheinlichkeiten',raw>1e-9)
    before=[measure(bigger,new,s) for s in (A,B)];train(bigger,(A+B)*12,new,12,12);after=[measure(bigger,new,s) for s in (A,B)]
    check('Training mit neuen Zeichen laeuft und bleibt endlich',all(math.isfinite(x) for x in before+after))
    # Simuliertes Ja nur fuer den temporaeren Teststand; kein produktiver Bescheid.
    g=w.stand_speichern(bigger,new,24); check('Neuer Stand getrennt, alter Stand bytegleich',g!=f and digest(f)==h)
    re=w.Kern(len(new));check('Erweiterter Stand erneut exakt ladbar',w.stand_laden(re,new)==24 and all(getattr(re,n)==getattr(bigger,n) for n in re.NAMEN))
    # Isolierte Ruecknahme, kein produktiver Versionswechsel.
    import shutil
    w.GEDAECHTNIS=Path(t)/'rollback';w.GEDAECHTNIS.mkdir();shutil.copy2(f,w.GEDAECHTNIS/f.name)
    back=w.Kern(len(old));check('Alter Stand nach Ruecknahme exakt ladbar',w.stand_laden(back,old)==12 and all(getattr(back,n)==orig[n] for n in back.NAMEN))
    print('MESSUNG | '+json.dumps(dict(old=len(old),new=len(new),added=added,parameters_old=k.parameter_zahl(),parameters_new=bigger.parameter_zahl(),conditional_error=err,absolute_delta=raw,loss_before=before,loss_after=after),ensure_ascii=False),flush=True)
print(f'{count}/{count} erwartete Beobachtungen. Synthetische Daten, Teststaende temporaer. Adam-Zustand neu; keine semantische oder produktive Freigabe.')

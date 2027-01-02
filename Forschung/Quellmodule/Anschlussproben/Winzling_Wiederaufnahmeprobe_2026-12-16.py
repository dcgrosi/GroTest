"""Isolierter Pruefadapter: python SCRIPT PFAD_ZUR_WERKSTATT09.
Keine echten Daten, simulierte TÜR nur für temporäre Teststände.
Originalkern, Lernpuffer und Standfunktionen unverändert.
"""
import sys, tempfile, subprocess, json, hashlib, random, shutil, math
from collections import Counter
from pathlib import Path
werk=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(werk))
from werkstatt import Lernpuffer
import winzling as w
A='test a folgt b. test b folgt c. test c folgt a. '
B='test c folgt b. test b folgt a. test a folgt c. '
H='test a folgt a. test b folgt b. test c folgt c. '
vok=sorted(set(A)); assert set(B)==set(A)==set(H)
assert not any(H[i:i+w.T_FENSTER+1] in (A*12) or H[i:i+w.T_FENSTER+1] in (B*12) for i in [0,15,30])
# Fixe, vom Training getrennte Prüffenster; kein semantischer Test.
def windows(text):
    return [([vok.index(c) for c in text[i:i+w.T_FENSTER]],[vok.index(c) for c in text[i+1:i+w.T_FENSTER+1]]) for i in range(len(text)-w.T_FENSTER)]
held=windows(H)
# Entferne auch etwaige exakte Überschneidungen an Satzübergängen.
train_union=A*12+' '+B*12
held=[(x,y) for x,y in held if ''.join(vok[c] for c in x)+vok[y[-1]] not in train_union]
assert held
old=windows(A)
def measure(k,items):
    counts=Counter((tuple(x),tuple(y)) for x,y in items)
    return sum(n*k.verlust(k.vorwaerts(list(x))[0],list(y)) for (x,y),n in counts.items())/len(items)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def params(k):return hashlib.sha256(json.dumps({n:getattr(k,n) for n in k.NAMEN},sort_keys=True).encode()).hexdigest()
def worker(td,round,ja):
    w.GEDAECHTNIS=td/'Gedaechtnis'; w.SPEICHER_DATEI=td/'laeufe.sqlite'
    p=Lernpuffer(td/'puffer.sqlite'); text=p.text(); assert sorted(set(text))==vok
    k=w.Kern(len(vok)); n=w.stand_laden(k,vok); start=params(k)
    before=[measure(k,s) for s in (windows(text),held,old)]
    for i,(x,y) in enumerate(w.beispiele(text,vok,24,random.Random(8+round)),n+1):
        probs,cache=k.vorwaerts(x); k.adam_schritt(k.rueckwaerts(x,y,cache,probs),i)
    after=[measure(k,s) for s in (windows(text),held,old)]
    end=params(k); stand=None
    # Der originale Lauf speichert erst nach Ja; Adapter bildet dieses Tor
    # für synthetische, temporäre Teststände nach, kein Produktivbescheid.
    if ja:
        f=w.stand_speichern(k,vok,n+24); stand=f.name
        db=w.speicher_oeffnen(); sources=p.db.execute('SELECT id,quelle FROM futter ORDER BY id').fetchall()
        with db:db.execute('INSERT INTO laeufe (erstellt_am,iterationen_gesamt,verlust_start,verlust_ende,beispiel_text,futter_quellen,status) VALUES (?,?,?,?,?,?,?)',(w.jetzt(),n+24,before[0],after[0],'synthetischer test',json.dumps(sources),'freigegeben'))
        db.close()
    p.schliessen()
    print(json.dumps(dict(round=round,accepted=ja,loaded=n,candidate=n+24,start=start,end=end,stand=stand,before=before,after=after,held_windows=len(held),parameters=k.parameter_zahl())),flush=True)
if len(sys.argv)>2:
    worker(Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='ja');sys.exit()
count=0
def check(label,v):
    global count
    assert v,label; count+=1;print('PASS | '+label,flush=True)
def run(td,i,ja):
    r=subprocess.run([sys.executable,__file__,str(werk),str(td),str(i),'ja' if ja else 'nein'],capture_output=True,text=True,check=True,timeout=60)
    d=json.loads(r.stdout);print('MESSUNG | '+json.dumps(d),flush=True);return d
with tempfile.TemporaryDirectory() as t:
    td=Path(t); p=Lernpuffer(td/'puffer.sqlite')
    check('Ohne Ja kein Futter',not p.anbieten('A',A*12,'synthetische Spur A',synthetisch=True))
    check('Futter A einmal aufgenommen',p.anbieten('A',A*12,'synthetische Spur A',ja=True,synthetisch=True) and not p.anbieten('A',A*12,'synthetische Spur A',ja=True,synthetisch=True))
    p.schliessen(); r1=run(td,1,True); s1=td/'Gedaechtnis'/r1['stand']; h1=digest(s1)
    check('Stand 1 mit 24 Schritten gespeichert',r1['loaded']==0 and r1['candidate']==24 and s1.exists())
    p=Lernpuffer(td/'puffer.sqlite');check('Puffer nach Neustart erhalten',p.text()==A*12)
    check('Zuwachs B aufgenommen, Alphabet unveraendert',p.anbieten('B',B*12,'synthetische Spur B',ja=True,synthetisch=True) and sorted(set(p.text()))==vok);p.schliessen()
    r2=run(td,2,True);s2=td/'Gedaechtnis'/r2['stand']; h2=digest(s2)
    check('Neuer Prozess laedt exakt alte Parameter und 24 Schritte',r2['loaded']==24 and r2['start']==r1['end'])
    check('Stand 2 mit 48 Schritten, Stand 1 bytegleich',r2['candidate']==48 and digest(s1)==h1 and s2!=s1)
    r3=run(td,3,False)
    check('Nein verwirft 72-Schritte-Kandidaten',r3['loaded']==48 and r3['candidate']==72 and r3['stand'] is None and len(list((td/'Gedaechtnis').glob('*.json')))==2 and digest(s2)==h2)
    # Ruecknahmeprobe: alten Stand isoliert laden, keine aktive Version umschalten.
    rollback=td/'Ruecknahme';rollback.mkdir();shutil.copy2(s1,rollback/s1.name);w.GEDAECHTNIS=rollback
    k=w.Kern(len(vok));check('Ruecknahmeprobe: Stand 1 exakt wieder ladbar',w.stand_laden(k,vok)==24 and params(k)==r1['end'])
    check('Getrennte Prueffenster in keiner Trainingsspur',bool(held) and all(math.isfinite(x) for r in (r1,r2,r3) for x in r['before']+r['after']))
    w.SPEICHER_DATEI=td/'laeufe.sqlite'; db=w.speicher_oeffnen(); rows=db.execute('SELECT iterationen_gesamt,futter_quellen FROM laeufe ORDER BY id').fetchall();db.close()
    check('Zwei Laufbelege mit Herkunft, kein abgelehnter Lauf',len(rows)==2 and rows[0][0]==24 and rows[1][0]==48 and 'synthetische Spur B' in rows[1][1])
    print('HINWEIS | Testadapter, simulierte TÜR, keine Gewichtsfreigabe. Adam-Momente nach Neustart null; keine exakte Optimiererfortsetzung. Alle Teststaende temporaer.')
print(f'{count}/{count} erwartete Beobachtungen',flush=True)

"""GroDenKi/GroNetz Kreislauf 0.3. Two isolated local nodes, no live network.
Uses existing Poststelle and Suchkern. Import all-or-nothing; retry after lost receipt.
No automatic trust, no content verification, no access to production data.
"""
import argparse, json, sqlite3, tempfile, copy
from pathlib import Path
from collections import deque
from GroDenKiBeziehungsSuchkern import Suchkern, WURZEL, zeit
from GroNetzHandyPoststelle09122026 import Poststelle, FORMAT, jsontext

class Knoten:
    def __init__(self, ordner, name):
        self.ordner=Path(ordner); self.ordner.mkdir(parents=True,exist_ok=True)
        self.name=name
        self.post=Poststelle(self.ordner/'post.sqlite',name)
        self.speicher=Suchkern(self.ordner/'wissen.sqlite')
    def close(self): self.post.close(); self.speicher.schliessen()
    def empfangen(self, roh): return self.post.empfangen(roh)
    def uebernehmen(self, kennung, *, freigabe=False, unterbrechung=False):
        # Approval must be supplied by local caller; sender cannot grant rights.
        if 'ANNAHME' not in self.post.status(kennung): self.post.annehmen(kennung,freigabe)
        if 'ANTWORT' in self.post.status(kennung):
            info=self.post.db.execute("SELECT info FROM post_ereignis WHERE nachricht=? AND art='ANTWORT'",(kennung,)).fetchone()
            return {'kennung':kennung,'status':json.loads(info[0])['importstatus'],'neu':0}
        p=self.post.uebergabe(kennung)
        # Adapter accepts only the subset actually supported by the existing core.
        # All other types remain visible in Poststelle, never silently dropped.
        plan=[]
        for e in p['eintraege']:
            basis={'kennung','art','inhalt','quelle','status'}
            art=e['art']
            if art not in ('EINTRAG','BEZIEHUNG'): raise ValueError('LÜCKE: Adapter für '+art+' fehlt')
            if set(e)!=basis|({'a','b','rueckbezug'} if art=='BEZIEHUNG' else set()): raise ValueError('Unbekannte Felder')
            a,b=(e['a'],e['b']) if art=='BEZIEHUNG' else (None,None)
            # Keep full source payload in description, including origin and status.
            # Source approval to import does not establish truth.
            plan.append((e['kennung'],'Beziehung' if art=='BEZIEHUNG' else 'Punkt',e['inhalt'],jsontext(e),e['quelle'],'offen',WURZEL,a,b,e.get('rueckbezug','')))
        db=self.speicher.db
        neu=0
        # All writes in one transaction. Reuse the existing gro_objekt schema and triggers.
        with db:
            db.execute('BEGIN IMMEDIATE')
            bekannt={r[0] for r in db.execute('SELECT kennung FROM gro_objekt')}
            rest=[]
            for row in plan:
                alt=db.execute('SELECT kennung,art,name,beschreibung,quelle,status,wurzel,a,b,rueckbezug FROM gro_objekt WHERE kennung=?',(row[0],)).fetchone()
                if alt:
                    if tuple(alt)!=row: raise ValueError('Fassungskonflikt: '+row[0])
                else: rest.append(row)
            while rest:
                weiter=[]
                for row in rest:
                    if row[1]=='Beziehung' and not {row[7],row[8]}<=bekannt: weiter.append(row);continue
                    db.execute('INSERT INTO gro_objekt VALUES(?,?,?,?,?,?,?,?,?,?,?)',row+(zeit(),))
                    bekannt.add(row[0]);neu+=1
                if len(weiter)==len(rest): raise ValueError('LÜCKE: Endpunkt fehlt oder Zyklus')
                rest=weiter
        # Failure here represents a successful storage but missing acknowledgement.
        # Retrying is safe because rows are compared, not overwritten.
        if unterbrechung: raise ConnectionError('Testunterbrechung nach Speichercommit')
        self.post.rueckmeldung(kennung,'importiert')
        return {'kennung':kennung,'status':'importiert','neu':neu}
    def ausgabe(self, kennung, erlaubte_ids, ziel, *, freigabe=False):
        if freigabe is not True: raise PermissionError('Ausgangsfreigabe fehlt')
        if not erlaubte_ids or len(set(erlaubte_ids))!=len(erlaubte_ids): raise ValueError('Explizite eindeutige Auswahl nötig')
        eintraege=[]
        for k in erlaubte_ids:
            o=self.speicher.objekt(k)
            if not o or k==WURZEL or o['status']=='abgehakt':raise ValueError('Auswahl ungültig')
            # only imported test objects in this first adapter, no bulk export.
            e=json.loads(o['beschreibung']);eintraege.append(e)
        return nachricht(kennung,self.name,ziel,eintraege)
    def betroffen(self, start, tiefe=2):
        # Laola *test adapter*: no automatic writes; explicit finite depth; root
        # role is excluded from propagation to avoid waking the whole network.
        if type(tiefe) is not int or not 0<=tiefe<=10:raise ValueError('Tiefe')
        objs={o['kennung']:o for o in self.speicher.alle() if o['status']!='abgehakt'}
        if start not in objs:raise ValueError('LÜCKE')
        g={k:set() for k in objs}
        for k,o in objs.items():
            if o['art']=='Beziehung' and WURZEL not in (o['a'],o['b']) and o['a'] in g and o['b'] in g:
                for x in (o['a'],o['b']):g[k].add(x);g[x].add(k)
        gesehen={start};q=deque([(start,0)]);runden=[]
        while q:
            k,d=q.popleft();runden.append((k,d))
            if d<tiefe:
                for x in sorted(g[k]-gesehen):gesehen.add(x);q.append((x,d+1))
        return runden

def nachricht(k,quelle,ziel,eintraege):
    return jsontext({'kennung':k,'quelle':quelle,'zeitpunkt':zeit(),'status':'offen','naechster_knoten':ziel,'eigentliches_ziel':ziel,'inhalt':{'format':FORMAT,'wurzel':WURZEL,'eintraege':eintraege}})

def tests():
    n=0
    def check(label,cond):
        nonlocal n
        if not cond: raise AssertionError(label)
        n+=1;print('PASS | '+label)
    def nein(label,fn,klasse):
        try:fn()
        except klasse:check(label,True)
        else:raise AssertionError(label)
    def eintrag(k,text):return {'kennung':k,'art':'EINTRAG','inhalt':text,'quelle':'Synthetische Probe, kein Fachbeweis','status':'offen'}
    def bez(k,a,b,text):return dict(eintrag(k,text),art='BEZIEHUNG',a=a,b=b,rueckbezug='wird angetrieben von')
    with tempfile.TemporaryDirectory() as d:
        d=Path(d); a=Knoten(d/'A','A-TEST');b=Knoten(d/'B','B-TEST')
        ea,eb=eintrag('ZA','Zahnrad A'),eintrag('ZB','Zahnrad B');r=bez('R1','ZA','ZB','treibt an');r2=bez('R2','R1','ZA','Testbezug zur Beziehung')
        m=nachricht('M1','A-TEST','B-TEST',[r2,r,ea,eb])
        check('01 zwei unabhängige Speicher',len(a.speicher.alle())==len(b.speicher.alle())==1)
        check('02 Empfang ohne Übernahme',b.empfangen(m)['bescheid']=='EMPFANG' and len(b.speicher.alle())==1)
        nein('03 Nein erzeugt keinen Wissenseintrag',lambda:b.uebernehmen('M1'),PermissionError)
        check('04 vor Freigabe weiterhin leer',len(b.speicher.alle())==1)
        nein('05 Abbruch nach Commit vor Antwort',lambda:b.uebernehmen('M1',freigabe=True,unterbrechung=True),ConnectionError)
        check('06 keine falsche Quittung',b.post.status('M1')==['EMPFANG','ANNAHME'])
        b.close();b=Knoten(d/'B','B-TEST')
        check('07 Wiederanlauf bewahrt vollständige Daten',len(b.speicher.alle())==5)
        check('08 Wiederholung ohne Duplikat',b.uebernehmen('M1')['neu']==0 and len(b.speicher.alle())==5)
        check('09 tatsächlicher Import quittiert',b.post.status('M1')==['EMPFANG','ANNAHME','ANTWORT'])
        check('10 Hinweg',b.speicher.weg('ZA','ZB',fachlich=True)==['ZA','R1','ZB'])
        check('11 Rückweg',b.speicher.weg('ZB','ZA',fachlich=True)==['ZB','R1','ZA'])
        check('12 Beziehung zur Beziehung mit Wurzel',b.speicher.objekt('R2')['a']=='R1' and b.speicher.weg('DENNIS','R2')==['DENNIS','R2'])
        check('13 Annahme ist keine Wahrheitsbestätigung',b.speicher.weg('ZA','ZB',fachlich=True,nur_bestaetigt=True)==[])
        check('14 fehlender Suchtreffer bleibt Lücke',b.speicher.suche('xxxxxx')==[])
        bad=nachricht('M2','A-TEST','B-TEST',[eintrag('NEU','darf nicht teilweise landen'),bez('RFEHL','NEU','FEHLT','unvollständig')]);b.empfangen(bad)
        nein('15 unvollständiger Import abgewiesen',lambda:b.uebernehmen('M2',freigabe=True),ValueError)
        check('16 atomarer Rollback',b.speicher.objekt('NEU') is None and b.speicher.objekt('RFEHL') is None)
        konflikt=nachricht('M3','A-TEST','B-TEST',[eintrag('ZA','andere Aussage')]);b.empfangen(konflikt)
        nein('17 Fassungswiderspruch gemeldet',lambda:b.uebernehmen('M3',freigabe=True),ValueError)
        check('18 Original bleibt',b.speicher.objekt('ZA')['name']=='Zahnrad A')
        nein('19 kein unfreigegebener Export',lambda:b.ausgabe('M4',['ZA'],'A-TEST'),PermissionError)
        rueck=b.ausgabe('M4',['ZA','ZB','R1','R2'],'A-TEST',freigabe=True)
        check('20 nur ausgewählte Objekte',len(json.loads(rueck)['inhalt']['eintraege'])==4)
        # Local file delivery: durable file retained across simulated disconnection.
        f=d/'M4.json';f.write_text(rueck,encoding='utf-8');a.close();a=Knoten(d/'A','A-TEST')
        check('21 vor Zustellung getrennt',len(a.speicher.alle())==1)
        a.empfangen(f.read_text());check('22 Rückübertragung über Datei',a.uebernehmen('M4',freigabe=True)['neu']==4)
        check('23 Zustandsabgleich',a.speicher.weg('ZA','ZB',fachlich=True)==b.speicher.weg('ZA','ZB',fachlich=True))
        check('24 doppelte Zustellung nach Rückweg',not a.empfangen(f.read_text())['neu'] and a.uebernehmen('M4')['neu']==0)
        vorher=len(a.speicher.alle());w=a.betroffen('R1',2)
        check('25 Laola begrenzt, Wurzel kein Rundspruch',len({k for k,_ in w})==len(w) and all(k!='DENNIS' and t<=2 for k,t in w))
        check('26 Laola verändert keinen Eintrag',len(a.speicher.alle())==vorher)
        check('27 Wurzeltreue',a.speicher.pruefe() and b.speicher.pruefe())
        a.close();b.close()
    print(f'{n} PASS / 0 FAIL')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');a=p.parse_args()
    if a.test:tests()
    else:p.print_help()

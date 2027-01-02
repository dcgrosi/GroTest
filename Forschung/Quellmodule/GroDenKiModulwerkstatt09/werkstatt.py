"""GroDenKi 0.8: isolierte Modulwerkstatt, kein Android- oder Netzbetrieb.
Originalkern Winzling und GroCode unverändert. Neue Vermittlung ist Python.
Nur künstliche Testdaten. Kein Zugriff auf Nutzerdaten oder Netz.
"""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import importlib.util, itertools, json, random, sqlite3, tempfile, math
import winzling as w
from GroDenKiBeziehungsSuchkern import Suchkern

BASIS=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('grocode',BASIS/'grocode-interpreter-2026-12-09.py')
g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
l=g.Läufer(); l.laufe(g.lese((BASIS/'GroDenKiModulwahl08.gro').read_text()));l.laufe(g.lese((BASIS/'GroDenKiSuchwahl07.gro').read_text()))
def durchlass(*werte):
    if len(werte)!=5 or any(type(v) is not bool for v in werte): raise ValueError('Nur echte Wahrheitswerte')
    return l.rufe('durchlass',list(werte),1)

@dataclass(frozen=True)
class Modul:
    name:str
    eingang:frozenset
    ausgang:str
    zweck:str
    arbeit:object
    erlaubt:bool=True

def mod(name,ein,aus,zweck,arbeit,erlaubt=True):
    return Modul(name,frozenset(ein),aus,zweck,arbeit,erlaubt)

def _typwert(x):
    """Typen auch in verschachtelten, azyklischen Prüfdaten erhalten."""
    art = type(x)
    if art is dict:
        return art, frozenset((_typwert(k), _typwert(v)) for k, v in x.items())
    if art in (list, tuple):
        return art, tuple(map(_typwert, x))
    if art in (set, frozenset):
        return art, frozenset(map(_typwert, x))
    return art, x


def typgleich(ist, soll):
    try:
        return _typwert(ist) == _typwert(soll)
    except (RecursionError, TypeError):
        return False


class ModulModul:
    def __init__(self,module):
        self.module=tuple(module)
        if len(self.module)>20 or len({m.name for m in self.module})!=len(self.module): raise ValueError('Testgrenze oder doppelte Kennung')
    def plan(self,gegeben,gesucht):
        # Rueckwaerts nur relevante Angebote ermitteln; vorwaerts kuerzesten
        # ausreichenden Plan finden. Kein beliebiger Code, keine Freigabe.
        benoetigt={gesucht}; relevant=[]
        while True:
            neu=[m for m in self.module if m.erlaubt and m.ausgang in benoetigt and m not in relevant]
            if not neu:break
            relevant.extend(neu)
            for m in neu:benoetigt.update(m.eingang)
        start=frozenset(gegeben); q=deque([(start,())]); gesehen={start}
        while q:
            hat,p=q.popleft()
            if gesucht in hat:return p
            if len(gesehen)>4096:raise RuntimeError('Suchgrenze: offen')
            for m in sorted(relevant,key=lambda m:m.name):
                if m.eingang<=hat and m.ausgang not in hat:
                    zustand=hat|{m.ausgang}
                    if zustand not in gesehen: gesehen.add(zustand);q.append((zustand,p+(m,)))
        return None
    def ausfuehren(self,daten,gesucht,*,vertraege,soll):
        if daten.get('WURZEL')!='DENNIS':raise ValueError('Wurzel fehlt')
        p=self.plan(daten,gesucht)
        if p is None:return {'status':'LUECKE','aktiv':[],'schlafen':[m.name for m in self.module]}
        from copy import deepcopy
        from pruefmodul_anschluss import Pruefmodul, PruefFehler
        pruefer = Pruefmodul()
        for m in p:
            if m.name not in vertraege or m.name not in soll:
                raise PruefFehler("PRUEFPLAN_FEHLT:" + m.name)
        erwartet = deepcopy(soll)
        werte=dict(daten);aktiv=[]
        for m in p:
            if durchlass(True,True,True,m.erlaubt,True)!='WEITER':raise ValueError('Durchlass')
            vertrag = vertraege[m.name]
            pruefer.vor(m, vertrag, werte)
            ist = m.arbeit(deepcopy({k:werte[k] for k in m.eingang}))
            pruefer.nach(m, vertrag, ist)
            ziel = erwartet[m.name]
            passt = ziel(deepcopy(ist)) if callable(ziel) else typgleich(ist, ziel)
            if passt is not True:
                raise PruefFehler("SOLL_IST:" + m.name)
            pruefer.journal.append("SOLL_OK:" + m.name)
            werte[m.ausgang] = ist
            aktiv.append(m.name)
        return {'status':'FUND','pruefung':pruefer.journal,'belege':pruefer.nachweise,'ergebnis':werte[gesucht],'aktiv':aktiv,'schlafen':[m.name for m in self.module if m.name not in aktiv]}

class Laola:
    """Nur Zustand, Quelle und Rueckweg; kein Zugriff auf den Speicher."""
    def __init__(self,kanten):self.kanten=kanten;self.zustaende={};self.gesehen={}
    def melden(self,id,station,zustand,quelle,rueckweg):
        if not all(isinstance(x,str) and x for x in (id,station,zustand,quelle,rueckweg)):raise ValueError('Pflichtfeld')
        e=(station,zustand,quelle,rueckweg)
        if id in self.gesehen:
            if self.gesehen[id]!=e:raise ValueError('Ereigniskonflikt')
            return []
        self.gesehen[id]=e
        neu=self.zustaende.get(station)!=zustand
        if durchlass(True,True,True,True,neu)!='WEITER':return []
        self.zustaende[station]=zustand
        # Endliche Welle. Keine Wurzel-Fanout, nur deklarierte Abhaengigkeiten.
        q=deque([station]);besucht={station};meldungen=[]
        while q:
            a=q.popleft()
            for b in sorted(self.kanten.get(a,())):
                if b not in besucht:
                    besucht.add(b);q.append(b);meldungen.append({'station':b,'zustand':zustand,'quelle':quelle,'rueckweg':rueckweg,'ereignis':id})
        return meldungen

class Lernpuffer:
    """Nur synthetische, freigegebene Lernspur; Originalwissen nie geaendert."""
    def __init__(self,pfad):
        self.db=sqlite3.connect(pfad)
        self.db.executescript('''CREATE TABLE IF NOT EXISTS futter(id TEXT PRIMARY KEY, wurzel TEXT NOT NULL CHECK(wurzel='DENNIS'), text TEXT NOT NULL, quelle TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS u BEFORE UPDATE ON futter BEGIN SELECT RAISE(ABORT,'nur anhaengen'); END;
CREATE TRIGGER IF NOT EXISTS d BEFORE DELETE ON futter BEGIN SELECT RAISE(ABORT,'nur anhaengen'); END;''')
    def anbieten(self,id,text,quelle,*,ja=False,synthetisch=False):
        if ja is not True or synthetisch is not True:return False
        if not all(isinstance(x,str) and x for x in (id,text,quelle)) or len(text)>2000:raise ValueError('Testgrenze')
        alt=self.db.execute('SELECT text,quelle FROM futter WHERE id=?',(id,)).fetchone()
        if alt is not None:
            if alt!=(text,quelle):raise ValueError('Kennungskonflikt')
            return False
        with self.db:self.db.execute('INSERT INTO futter VALUES(?,?,?,?)',(id,'DENNIS',text,quelle))
        return True
    def text(self):return ' '.join(r[0] for r in self.db.execute('SELECT text FROM futter ORDER BY id'))
    def schliessen(self):self.db.close()

def lernprobe(puffer,schritte=24):
    # Originaler Kern, kein neuer Transformer. Nur ein begrenzter Test im RAM.
    # Fester Testwortschatz, wiederholte Formmuster: kein Nachweis freier Semantik.
    text=puffer.text()
    if len(text)<w.T_FENSTER+2 or ' ' not in text:raise ValueError('Kein ausreichendes freigegebenes Futter')
    if type(schritte) is not int or not 1<=schritte<=32:raise ValueError('Rechenlimit')
    vok=sorted(set(text));kern=w.Kern(len(vok));rnd=random.Random(8)
    proben=list(w.beispiele(text,vok,8,random.Random(42)))
    def messung():return sum(kern.verlust(kern.vorwaerts(x)[0],y) for x,y in proben)/len(proben)
    vorher=messung()
    for i,(x,y) in enumerate(w.beispiele(text,vok,schritte,rnd),1):
        probs,p=kern.vorwaerts(x);kern.adam_schritt(kern.rueckwaerts(x,y,p,probs),i)
    nachher=messung()
    return {'schritte':schritte,'parameter':kern.parameter_zahl(),'vorher':vorher,'nachher':nachher,'status':'RAM-KANDIDAT','gewichte_gespeichert':False}

def testplan(kette, datei):
    """Nur synthetische Probe. Vertragswerte aus der lokalen Testdefinition."""
    from pruefmodul_anschluss import Vertrag, ROOT, quell_hash
    pfad = str(Path(datei).resolve().relative_to(ROOT))
    vertraege = {m.name: Vertrag(m.name, "Probe", quell_hash(m.arbeit),
        m.eingang, m.ausgang, m.erlaubt, (pfad,)) for m in kette.module}
    treffer = [dict(kennung="ZA", name="Zahnrad", treffer="Name",
                    quelle="Synthetische Probe", status="bestätigt", wurzel="DENNIS")]
    def lernziel(x):
        return (x["status"] == "RAM-KANDIDAT" and typgleich(x["schritte"], 24)
                and x["gewichte_gespeichert"] is False
                and all(type(x[k]) in (int, float) and math.isfinite(x[k]) for k in ("vorher", "nachher"))
                and 0 <= x["nachher"] < x["vorher"])
    return dict(vertraege=vertraege, soll={"ABRUF": treffer, "AUSGABE": treffer,
                                         "Winzling": lernziel})

def pruefen():
    tests=[]
    def check(n,b):
        assert b,n;tests.append(n);print('PASS | '+n,flush=True)
    for w0,b,a,f,n in itertools.product((False,True),repeat=5):
        assert durchlass(w0,b,a,f,n)==('STOPP:WURZEL' if not w0 else 'SCHLAFEN' if not b else 'LUECKE' if not a else 'VORLEGEN' if not f else 'RUHE' if not n else 'WEITER')
    check('32 GroCode-Durchlasskombinationen',True)
    with tempfile.TemporaryDirectory() as d:
        d=Path(d); s=Suchkern(d/'wissen.sqlite');s.punkt('ZA','Zahnrad','Testzahnrad','Synthetische Probe','bestätigt')
        before=s.alle(); p=Lernpuffer(d/'lernen.sqlite')
        def winzling_lernen(daten):
            if daten['freigabeFutter'] is not True:raise ValueError('TUER')
            return lernprobe(p)
        def unnoetig(_):raise AssertionError('Schlafendes Modul wurde geweckt')
        m=ModulModul([mod('ABRUF',['frage'],'treffer','Lokale Suche',lambda d:s.suche(d['frage'])),mod('AUSGABE',['treffer'],'antwort','Fundstellen zeigen',lambda d:d['treffer']),mod('UMWEG',['frage'],'zwischen','langer Weg',unnoetig),mod('UMWEG2',['zwischen'],'treffer','langer Weg',unnoetig),mod('Gronetz',['frage'],'fern','Netzwerk',unnoetig,False),mod('Winzling',['freigabeFutter','futter'],'lernstand','Zeichen lernen',winzling_lernen),mod('Kamera',[],'bild','Kamera',unnoetig)])
        a=m.ausfuehren({'WURZEL':'DENNIS','frage':'Zahnrad'},'antwort',**testplan(m,__file__))
        check('Vorhandener Suchkern wirklich benutzt',a['ergebnis'][0]['kennung']=='ZA')
        check('Kleinster Plan statt Umweg',a['aktiv']==['ABRUF','AUSGABE'])
        check('Fuenf unnoetige Module schlafen',len(a['schlafen'])==5)
        check('Keine fremde Erreichbarkeit erfunden',m.ausfuehren({'WURZEL':'DENNIS','frage':'Zahnrad'},'fern',**testplan(m,__file__))['status']=='LUECKE')
        check('Keine Ausfuehrung bei fehlender Voraussetzung',m.ausfuehren({'WURZEL':'DENNIS'},'antwort',**testplan(m,__file__))['aktiv']==[])
        try:m.ausfuehren({'WURZEL':'FREMD','frage':'Zahnrad'},'antwort',**testplan(m,__file__));assert False
        except ValueError:check('Wurzelpflicht',True)
        la=Laola({'ABRUF':['AUSGABE'],'AUSGABE':['ABRUF','LERNPUFFER']})
        meld=la.melden('E1','ABRUF','FUND','synthetisch','ZA')
        check('Nur betroffene Stationen trotz Kreis',[x['station'] for x in meld]==['AUSGABE','LERNPUFFER'])
        check('Wiederholung bleibt still',la.melden('E1','ABRUF','FUND','synthetisch','ZA')==[])
        check('Gleicher Zustand mit neuer ID bleibt still',la.melden('E2','ABRUF','FUND','synthetisch','ZA')==[])
        check('Zustandswechsel loest Welle aus',len(la.melden('E3','ABRUF','LUECKE','synthetisch','ZA'))==2)
        try:la.melden('E1','ABRUF','FREMD','synthetisch','ZA');assert False
        except ValueError:check('Konflikt erkannt',True)
        # Lernangebot aus der realen synthetischen Suchspur und Wellenmeldung.
        assert any(x['station']=='LERNPUFFER' for x in meld)
        f=('frage Zahnrad suchen '+a['ergebnis'][0]['kennung']+' fund antwort '+ ' '.join(a['aktiv'])+' ') * 10
        check('Lernmodul ohne Freigabedaten nicht aufrufbar',m.ausfuehren({'WURZEL':'DENNIS','futter':f},'lernstand',**testplan(m,__file__))['status']=='LUECKE')
        check('Ohne Ja kein Lernfutter',not p.anbieten('E1',f,'synthetisch',synthetisch=True) and p.text()=='')
        check('Nicht als synthetisch markiertes Futter abgewiesen',not p.anbieten('E1',f,'synthetisch',ja=True))
        check('Freigegebene kuenstliche Lernspur',p.anbieten('E1',f,'synthetischer Test; simuliertes Ja',ja=True,synthetisch=True))
        check('Kein doppeltes Lernen aus Wiederholung',not p.anbieten('E1',f,'synthetischer Test; simuliertes Ja',ja=True,synthetisch=True))
        try:p.db.execute("UPDATE futter SET text='x'");assert False
        except sqlite3.IntegrityError:check('Lernhistorie append-only',True)
        p.schliessen();p=Lernpuffer(d/'lernen.sqlite');check('Lernspur nach erneutem Oeffnen',p.text()==f)
        lern=m.ausfuehren({'WURZEL':'DENNIS','freigabeFutter':True,'futter':p.text()},'lernstand',**testplan(m,__file__))
        check('Winzling allein geweckt fuer freigegebene Suchspur',lern['aktiv']==['Winzling'])
        mess=lern['ergebnis'];print('MESSUNG | '+json.dumps(mess),flush=True)
        check('Original-Winzling trainiert endlich und Verlust sinkt',math.isfinite(mess['nachher']) and mess['nachher']<mess['vorher'])
        check('Keine selbststaendige Gewichtsfreigabe',not mess['gewichte_gespeichert'] and not (d/'Gedaechtnis').exists())
        check('Wissensspeicher unveraendert',s.alle()==before and s.pruefe())
        p.schliessen();s.schliessen()
    print(f'{len(tests)} Pruefpunkte PASS',flush=True)

if __name__=='__main__':pruefen()

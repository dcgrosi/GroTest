"""GroTeck Eigenfassung 0.1 – KI-Anschlussprobe, keine produktive Freigabe.
Nur nachgewiesene additive Beziehungen, explizite UBU-Vorschläge und
Erhaltung/Wiederholung. Keine neuronale Rechnung, Kryptografie oder externe API.
Python-Listen, JSON und Datei-I/O sind Infrastruktur, nicht Dennis' Erfindung.
"""
import json
from pathlib import Path
import modul_ubu_lernen as ubu


def dreier(a=None,b=None,c=None):
    """Exakte additive Dreierbeziehung: genau zwei ganze Werte gegeben."""
    if sum(x is None for x in (a,b,c)) != 1 or any(type(x) is not int for x in (a,b,c) if x is not None):
        raise ValueError('Genau zwei ganze Werte erforderlich')
    if a is None: a=c-b
    elif b is None: b=c-a
    else: c=a+b
    return a,b,c


def folge(n):
    if type(n) is not int or n<2: raise ValueError('Mindestens zwei Werte')
    werte=[2,3]
    while len(werte)<n: werte.append(dreier(werte[-2],werte[-1])[2])
    return werte


def kleinste(kandidaten):
    """Z und K werden vorgegeben; Gleichstand bleibt offen. Kein Optimierer."""
    z=[(name,k) for name,k,erlaubt in kandidaten if erlaubt is True]
    if not z: return ()
    if any(type(k) is not int or k<0 for _,k in z): raise ValueError('Nichtnegative ganzzahlige Kosten')
    niedrig=min(k for _,k in z)
    return tuple(name for name,k in z if k==niedrig)


class Bestand:
    """Isolierter, einzelner Prozess. Append-only durch API, keine Zugriffssicherheit."""
    def __init__(self,pfad):
        self.pfad=Path(pfad)
        self.zeilen=[]
        if self.pfad.exists():
            for line in self.pfad.read_text(encoding='utf-8').splitlines():
                self.zeilen.append(json.loads(line))
        if self.zeilen and self.zeilen[0]!={'art':'wurzel','kennung':'DENNIS'}:
            raise ValueError('Wurzel fehlt')
        if not self.zeilen: self._anhaengen({'art':'wurzel','kennung':'DENNIS'})
    def _anhaengen(self,eintrag):
        with self.pfad.open('a',encoding='utf-8') as f: f.write(json.dumps(eintrag,ensure_ascii=False)+'\n')
        self.zeilen.append(eintrag)
    def vorschlag(self,satz):
        e=ubu.verstehe(satz)
        if e is None:return None
        p=ubu.verarbeite(e)['luna_lernvorschlag']
        if not p or not all(p.values()):return None
        if p['von']==p['wert']:return None
        return p
    def lernen(self,satz,quelle,kennung,*,ja=False):
        # Explizite Testfreigabe; kein echter Identitätsnachweis.
        if ja is not True:return 'NEIN'
        p=self.vorschlag(satz)
        if not p or not all(isinstance(x,str) and x.strip() for x in (quelle,kennung)):return 'OFFEN'
        e={'art':'beziehung','kennung':kennung,'wurzel':'DENNIS','quelle':quelle,'original':satz,**p}
        alt=[x for x in self.zeilen if x['kennung']==kennung]
        if alt:return 'RUHE' if alt==[e] else 'KONFLIKT'
        # Kein stilles Überschreiben: gleiche Aussage mit neuer Quelle bleibt eigene Evidenz.
        self._anhaengen(e)
        return 'NEU'
    def blitz(self,bezug):
        # Direkter Hin-/Rückbezug, keine allgemeine Mehrschritt-Suche.
        return [dict(x) for x in self.zeilen if x['art']=='beziehung' and bezug in (x['von'],x['wert'])]
    def zuordnung(self,satz):
        # Kleiner KI-Adapter zum dokumentierten Stufe-3-Anfangswort-Prinzip.
        teile=satz.split()
        if not teile:return ()
        return tuple(sorted({x['wert'] for x in self.blitz(teile[0]) if x['von']==teile[0] and x['wort']=='ordnet zu'}))
    def meldung(self,kennung):
        # Ereignisidentität samt Rückweg, keine autonome Zustellung.
        treffer=[x for x in self.zeilen if x['art']=='beziehung' and x['kennung']==kennung]
        if len(treffer)!=1:return None
        return {'kennung':kennung,'quelle':treffer[0]['quelle'],'rueckweg':(treffer[0]['von'],kennung,treffer[0]['wert'])}

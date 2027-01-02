"""GroDenKi 0.9: isolierter Anschluss der Laola-Reichweite in GroCode.
Keine echte Rechteverwaltung. Keine Chiffrierung, keine Netzwerkverbindung.
Nur statisch konfigurierte Teststationen und synthetische Zustandsmeldungen.
"""
from dataclasses import dataclass
from pathlib import Path
import werkstatt as alt

BASIS = Path(__file__).resolve().parent
STATIONEN = ('ABRUF','AUSGABE','LERNPUFFER','FORM','DENKI','GRONETZ','WINZLING','PRUEFUNG')
ZUSTAENDE = ('FUND','LUECKE','OFFEN','GEPRUEFT','FEHLER')

@dataclass(frozen=True)
class Bezug:
    von: str
    nach: str
    bedarf: bool
    angebot: bool
    abgabe: bool
    annahme: bool

class Welle:
    def __init__(self, bezuege):
        self._bezuege = tuple(bezuege)
        paare = set()
        for b in self._bezuege:
            if type(b) is not Bezug or b.von not in STATIONEN or b.nach not in STATIONEN:
                raise ValueError('Unbekannter Bezug')
            if any(type(x) is not bool for x in (b.bedarf,b.angebot,b.abgabe,b.annahme)):
                raise ValueError('Nur echte Wahrheitswerte')
            if (b.von,b.nach) in paare: raise ValueError('Doppelter Bezug')
            paare.add((b.von,b.nach))
        self._lauf = alt.g.Läufer()
        self._lauf.laufe(alt.g.lese((BASIS/'GroDenKiModulwahl08.gro').read_text() + '\n' + (BASIS/'GroDenKiLaola09.gro').read_text()))
        self._zustand = {}
        self._spur = {} # bleibt nur lokal im RAM; keine Weitergabe von Quelltext/Rueckweg

    def ruf(self, name, *werte):
        return self._lauf.rufe(name,list(werte),1)

    def reichweite(self, station):
        if station not in STATIONEN: raise ValueError('Unbekannte Station')
        masken = [0]*8
        for b in self._bezuege:
            if self.ruf('blitz',True,b.bedarf,b.angebot,b.abgabe,b.annahme)=='WEITER':
                masken[STATIONEN.index(b.von)] += 1 << STATIONEN.index(b.nach)
        maske=self.ruf('reichweite',1 << STATIONEN.index(station),*masken)
        if type(maske) is not int or not 0<=maske<=255: raise ValueError('Ungueltige Reichweite')
        return tuple(s for i,s in enumerate(STATIONEN) if self.ruf('enthaelt',maske,1<<i) is True)

    def melden(self, wurzel, station, zustand, kennung, quelle, rueckweg, *, synthetisch=False):
        if wurzel!='DENNIS' or synthetisch is not True: raise ValueError('Nur DENNIS Testkontext; keine echte Authentisierung')
        if station not in STATIONEN or zustand not in ZUSTAENDE: raise ValueError('Unbekannte Station oder Zustand')
        if not all(type(x) is str and 0<len(x)<=200 for x in (kennung,quelle,rueckweg)):
            raise ValueError('Pflichtfeld oder Testgrenze')
        ereignis = (station,zustand,quelle,rueckweg)
        if kennung in self._spur:
            if self._spur[kennung]!=ereignis: raise ValueError('Ereigniskonflikt')
            return ()
        if len(self._spur)>=256: raise ValueError('Testgrenze erreicht; offen')
        neu = self._zustand.get(station)!=zustand
        weiter = self.ruf('durchlass',True,True,True,True,neu)=='WEITER'
        # Erst nach erfolgreicher Berechnung wird die lokale Ereignisspur ergaenzt.
        ziele = self.reichweite(station) if weiter else ()
        self._spur[kennung]=ereignis
        if weiter:self._zustand[station]=zustand
        # Zielplanung, keine externe Zustellung oder automatische Ausfuehrung.
        return tuple({'station':s,'zustand':zustand} for s in ziele)

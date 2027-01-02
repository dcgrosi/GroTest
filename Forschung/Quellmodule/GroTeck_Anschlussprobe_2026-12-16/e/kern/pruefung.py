from pathlib import Path
from tempfile import TemporaryDirectory
from eigenkern import Bestand,dreier,folge,kleinste
import modul_ping_pong as ping
n=0
def check(name,ok):
 global n
 assert ok,name
 n+=1;print('PASS | '+name)
check('Dreier vorwaerts',dreier(2,3)==(2,3,5))
check('Dreier Rueckweg A',dreier(b=3,c=5)==(2,3,5))
check('Dreier Rueckweg B',dreier(a=2,c=5)==(2,3,5))
check('Erhaltung und Wiederholung',folge(7)==[2,3,5,8,13,21,34])
check('Minimalitaet nur unter Z',kleinste([('x',1,False),('y',3,True),('z',4,True)])==('y',))
check('Gleichstand bleibt sichtbar',kleinste([('y',3,True),('z',3,True)])==('y','z'))
check('Keine zulaessige Verbindung',kleinste([])==())
check('Original Ping-Pong',ping.antwort(ping.verarbeite(ping.verstehe('ping')))=='pong')
with TemporaryDirectory() as td:
 p=Path(td)/'probe.jsonl'; b=Bestand(p); vor=p.read_bytes()
 check('Wurzel zuerst',b.zeilen==[{'art':'wurzel','kennung':'DENNIS'}])
 s='Lerne: Sprachprobe | ordnet zu | Auftrag';q='Synthetische Probe'
 check('Vor Lernen unbekannt',b.zuordnung('Sprachprobe heute')==())
 check('Nein behaelt Bestand exakt',b.lernen(s,q,'E1',ja=False)=='NEIN' and p.read_bytes()==vor)
 check('Unvollstaendig bleibt offen',b.lernen('Lerne: A | | B',q,'E0',ja=True)=='OFFEN')
 check('Expliziter Original-UBU-Vorschlag',b.vorschlag(s)=={'von':'Sprachprobe','wort':'ordnet zu','wert':'Auftrag'})
 check('Simuliertes Ja fuegt an',b.lernen(s,q,'E1',ja=True)=='NEU')
 check('Nach Lernen Zuordnung wiederverwendbar',b.zuordnung('Sprachprobe heute')==('Auftrag',))
 check('Hin und Rueckweg',b.blitz('Sprachprobe')==b.blitz('Auftrag') and len(b.blitz('Auftrag'))==1)
 check('Herkunft und Ereignis',b.meldung('E1')=={'kennung':'E1','quelle':q,'rueckweg':('Sprachprobe','E1','Auftrag')})
 alt=p.read_bytes();check('Gleiche Kennung bleibt ruhig',b.lernen(s,q,'E1',ja=True)=='RUHE' and p.read_bytes()==alt)
 check('Kennungskonflikt bleibt offen',b.lernen('Lerne: Sprachprobe | ordnet zu | Beleg',q,'E1',ja=True)=='KONFLIKT' and p.read_bytes()==alt)
 check('Neue Beziehung bei gleichem Status',b.lernen('Lerne: Zweitprobe | ordnet zu | Beleg',q,'E2',ja=True)=='NEU' and b.meldung('E2') is not None)
 check('Fruehere Bytes bleiben erhalten',p.read_bytes().startswith(alt))
 b=Bestand(p)
 check('Neustart beide Lernbezuege',b.zuordnung('Sprachprobe heute')==('Auftrag',) and b.zuordnung('Zweitprobe heute')==('Beleg',))
 check('Unbekannt bleibt unbekannt',b.zuordnung('Fremdprobe heute')==())
 check('Teilwort kein Treffer',b.zuordnung('SprachprobeX heute')==())
 check('Alternative nicht ueberschreiben',b.lernen('Lerne: Sprachprobe | ordnet zu | Anfrage',q,'E3',ja=True)=='NEU' and b.zuordnung('Sprachprobe heute')==('Anfrage','Auftrag'))
print(f'{n}/{n} Testbeobachtungen bestanden. Synthetisch; kein Adam, keine neuronale Rechnung, keine Chiffre, kein Live-Drive.')

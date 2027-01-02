"""Portable local test-node CLI. Python 3.10+ and SQLite stdlib.
No network, no Android permissions, no production data, no silent approval.
"""
import argparse,json,sys
from pathlib import Path
from GroDenKiKreislauf09122026 import Knoten


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ordner',type=Path,required=True,help='new dedicated test directory')
    p.add_argument('--knoten',required=True)
    sub=p.add_subparsers(dest='aktion',required=True)
    sub.add_parser('start')
    x=sub.add_parser('empfangen');x.add_argument('datei',type=Path)
    x=sub.add_parser('vorlegen');x.add_argument('kennung')
    x=sub.add_parser('annehmen');x.add_argument('kennung');x.add_argument('--ja',action='store_true')
    x=sub.add_parser('suchen');x.add_argument('wort')
    x=sub.add_parser('weg');x.add_argument('von');x.add_argument('nach');x.add_argument('--fachlich',action='store_true')
    x=sub.add_parser('status');x.add_argument('kennung')
    x=sub.add_parser('export');x.add_argument('kennung');x.add_argument('ziel');x.add_argument('datei',type=Path);x.add_argument('punkte',nargs='+');x.add_argument('--ja',action='store_true')
    a=p.parse_args();d=a.ordner
    marker=d/'GroDenKiTestknoten.json'
    if a.aktion=='start':
        d.mkdir(parents=True,exist_ok=True)
        if not marker.exists():
            if any(d.iterdir()):raise ValueError('Kein leerer Testordner')
            with marker.open('x',encoding='utf-8') as f:json.dump({'typ':'GroDenKi-Sandkasten','knoten':a.knoten},f)
    if not marker.is_file() or json.loads(marker.read_text())!={'typ':'GroDenKi-Sandkasten','knoten':a.knoten}:raise ValueError('Testknoten nicht eingerichtet oder Identität abweichend')
    k=Knoten(d,a.knoten)
    try:
        if a.aktion=='start':r={'knoten':a.knoten,'wurzel':'DENNIS','objekte':len(k.speicher.alle())}
        elif a.aktion=='empfangen':r=k.empfangen(a.datei.read_text(encoding='utf-8'))
        elif a.aktion=='vorlegen':r=k.post.vorlegen(a.kennung)
        elif a.aktion=='annehmen':r=k.uebernehmen(a.kennung,freigabe=a.ja)
        elif a.aktion=='suchen':r=k.speicher.suche(a.wort)
        elif a.aktion=='weg':r=k.speicher.weg(a.von,a.nach,fachlich=a.fachlich)
        elif a.aktion=='status':r=k.post.status(a.kennung)
        elif a.aktion=='export':
            roh=k.ausgabe(a.kennung,a.punkte,a.ziel,freigabe=a.ja)
            with a.datei.open('x',encoding='utf-8') as f:f.write(roh)
            r={'datei':str(a.datei),'kennung':a.kennung,'anzahl':len(a.punkte)}
        print(json.dumps(r,ensure_ascii=False,indent=2))
    finally:k.close()

if __name__=='__main__':
    try:main()
    except (ValueError,PermissionError,OSError) as exc:print('STOPP: '+str(exc),file=sys.stderr);sys.exit(1)

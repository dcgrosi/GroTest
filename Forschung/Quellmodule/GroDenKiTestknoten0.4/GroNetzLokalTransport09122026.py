"""GroNetz local transport probe 0.4. Only loopback, synthetic data.
HTTP ingress receives only; it cannot approve, read the whole memory or execute code.
CLI operator approves separately. No production authentication, no public port.
"""
import argparse, json, sqlite3, tempfile, subprocess, sys, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from GroDenKiKreislauf09122026 import Knoten, nachricht
from GroNetzHandyPoststelle09122026 import jsontext

class Dienst(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def antwort(self, code, value):
        data=jsontext(value).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=='/bereit': self.antwort(200,{'knoten':self.server.knoten.name,'wurzel':'DENNIS'})
        else:self.antwort(404,{'status':'unbekannt'})
    def do_POST(self):
        if self.path!='/empfang':self.antwort(404,{'status':'unbekannt'});return
        try:
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError('JSON erwartet')
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=256000:raise ValueError('Nachrichtengröße')
            self.connection.settimeout(3)
            roh=self.rfile.read(n).decode('utf-8'); r=self.server.knoten.empfangen(roh)
            self.antwort(200,r)
        except (ValueError,UnicodeError,sqlite3.Error,TimeoutError):self.antwort(400,{'status':'abgewiesen'})

def server(ordner,name,port):
    k=Knoten(ordner,name)
    try:
        with HTTPServer(('127.0.0.1',port),Dienst) as s:
            s.knoten=k
            print(s.server_address[1],flush=True)
            s.serve_forever()
    finally:k.close()

def sende(port,roh):
    # fixed loopback address: cannot be redirected by input to another host
    req=Request(f'http://127.0.0.1:{port}/empfang',data=roh.encode(),headers={'Content-Type':'application/json'},method='POST')
    with urlopen(req,timeout=4) as r:return json.load(r)

def tests():
    n=0
    def check(label,cond):
        nonlocal n
        if not cond: raise AssertionError(label)
        n+=1;print('PASS | '+label)
    def e(k,t):return {'kennung':k,'art':'EINTRAG','inhalt':t,'quelle':'synthetisch','status':'offen'}
    def b(k,x,y,t):return dict(e(k,t),art='BEZIEHUNG',a=x,b=y,rueckbezug='Rückbezug')
    def start(p,name):
        proc=subprocess.Popen([sys.executable,__file__,'--server',str(p),name,'0'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try: return proc,int(proc.stdout.readline().strip())
        except: proc.terminate();proc.wait();raise
    def stop(proc):proc.terminate();proc.wait(timeout=5)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); a=Knoten(p/'A','A-TEST')
        seed=nachricht('SEED','A-TEST','A-TEST',[e('A1','Testpunkt A'),e('A2','Testpunkt B'),b('AB','A1','A2','Testverbindung')]);a.empfangen(seed);a.uebernehmen('SEED',freigabe=True)
        roh=a.ausgabe('A-B',['A1','A2','AB'],'B-TEST',freigabe=True)
        proc,port=start(p/'B','B-TEST')
        try:
            with urlopen(f'http://127.0.0.1:{port}/bereit',timeout=3) as r:bereit=json.load(r)
            check('01 unabhängiger Prozess erreichbar',bereit=={'knoten':'B-TEST','wurzel':'DENNIS'})
            ack=sende(port,roh);check('02 realer HTTP-Empfang aus A-Speicher',ack['kennung']=='A-B' and ack['bescheid']=='EMPFANG' and not ack['annahme'])
            k=Knoten(p/'B','B-TEST');check('03 HTTP kann nicht selbst übernehmen',len(k.speicher.alle())==1);k.close()
            check('04 erneute HTTP-Zustellung idempotent',not sende(port,roh)['neu'])
            try:sende(port,nachricht('FALSCH','A-TEST','C-TEST',[e('X','falscher Empfänger')]))
            except HTTPError as ex:check('05 falscher Empfänger abgewiesen',ex.code==400)
            else:raise AssertionError('falscher Empfänger')
        finally:stop(proc)
        try:sende(port,roh)
        except URLError:check('06 Verbindungsabbruch erkannt',True)
        else:raise AssertionError('erwarteter Abbruch')
        k=Knoten(p/'B','B-TEST');check('07 lokaler Empfang nach Prozessende erhalten',k.post.status('A-B')==['EMPFANG']);check('08 lokale Annahme und Import',k.uebernehmen('A-B',freigabe=True)['neu']==3)
        neu=nachricht('B-SEED','B-TEST','B-TEST',[e('B1','neuer Testpunkt B'),b('B-AB','B1','AB','Beziehung zu Beziehung')]);k.empfangen(neu);k.uebernehmen('B-SEED',freigabe=True)
        zurueck=k.ausgabe('B-A',['B1','B-AB'],'A-TEST',freigabe=True);k.close();a.close()
        proc,port=start(p/'A','A-TEST')
        try:check('09 echter HTTP-Rückweg nur Zuwachs',sende(port,zurueck)['kennung']=='B-A')
        finally:stop(proc)
        a=Knoten(p/'A','A-TEST');check('10 neuer Bezug am ursprünglichen Knoten importiert',a.uebernehmen('B-A',freigabe=True)['neu']==2);check('11 Bezug auf bestehende Beziehung',a.speicher.objekt('B-AB')['b']=='AB');check('12 Wurzelbezug erhalten',a.speicher.pruefe());a.close()
        proc,port=start(p/'B','B-TEST')
        try:check('13 Wiederanlauf und verspätete Zustellung',sende(port,roh)['annahme'] is True)
        finally:stop(proc)
    print(f'{n} PASS / 0 FAIL')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--test',action='store_true');p.add_argument('--server',nargs=3,metavar=('ORDNER','NAME','PORT'));a=p.parse_args()
    if a.test:tests()
    elif a.server:server(a.server[0],a.server[1],int(a.server[2]))
    else:p.print_help()

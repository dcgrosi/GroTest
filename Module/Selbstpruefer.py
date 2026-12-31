#!/usr/bin/env python3
"""Manuell gestarteter, lesender Selbstprüfer des öffentlichen Modulordners.

Keine Netzwerkanfragen außer der ausdrücklich begrenzten lokalen Loopback-Testprobe,
keine Installation, keine GitHub-API, keine automatische Reparatur oder Folgefreigabe.
Die Dateiliste und die Prüfsummen sind nur gegenüber einem vertrauenswürdigen
GitHub-Stand aussagekräftig; sie sind keine unabhängige Signatur.
"""
from __future__ import annotations
import hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
MANIFEST="Pruefmanifest.json"
M="Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09/"
Z="Modulwerkstatt/Anschlussprobe/Zwillingsuebersetzung/"
X="Modulwerkstatt/Anschlussprobe/Mischmodul/"
TESTS=(
 (M+"GroDenKiBeziehungsSuchkern.py",("--test",),20,"lines"),
 (M+"werkstatt.py",(),23,"lines"),
 (M+"pruefe09.py",(),30,"lines"),
 (M+"pruefadapter_probe.py",(),33,"lines"),
 (M+"winzling_pruefadapter_probe.py",(),10,"lines"),
 (M+"GroNetzHandyPoststelle09122026.py",("--test",),16,"lines"),
 (M+"GroDenKiKreislauf09122026.py",("--test",),27,"lines"),
 (M+"GroNetzLokalTransport09122026.py",("--test",),13,"lines"),
 ("Einzelmodule/test_einzelmodule.py",(),12,"lines"),
 (Z+"test_zwillingsuebersetzung.mjs",(),45,"json"),
 (Z+"test_spiegelansicht.mjs",(),32,"json"),
 (Z+"test_sprachwahl.mjs",(),41,"json"),
 (X+"test_gemischte_nachricht.py",(),18,"json"),
 ("test_selbstpruefer.py",(),5,"lines"),
)

def stop(msg): raise RuntimeError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def valid_rel(s):
    if not isinstance(s,str) or not s or "\\" in s or ":" in s:
        return False
    p=Path(s)
    return not p.is_absolute() and p.as_posix()==s and all(x not in ("",".","..") and not x.startswith(".") for x in p.parts)

def dateien_pruefen():
    mp=ROOT/MANIFEST
    if mp.is_symlink() or not mp.is_file(): stop("Manifest fehlt oder ist Verknüpfung")
    d=json.loads(mp.read_text(encoding="utf-8"))
    if d.get("schema")!="GroTeck-Modulmanifest-1" or not isinstance(d.get("dateien"),list):
        stop("Manifestformat")
    erwartet={}
    for e in d["dateien"]:
        if not isinstance(e,dict) or set(e)!={"pfad","sha256"} or not valid_rel(e["pfad"]) or not re.fullmatch(r"[a-f0-9]{64}",str(e["sha256"])) or e["pfad"] in erwartet or e["pfad"]==MANIFEST:
            stop("Ungueltige Manifestzeile")
        erwartet[e["pfad"]]=e["sha256"]
    if not erwartet or "Selbstpruefer.py" not in erwartet or "Oeffentlichkeitspruefer.py" not in erwartet or any(t[0] not in erwartet for t in TESTS):
        stop("Prüfbestand unvollständig")
    vorhanden=set()
    for f in ROOT.rglob("*"):
        if f.is_symlink(): stop("Unerwartete Verknüpfung: "+f.relative_to(ROOT).as_posix())
        if f.is_file(): vorhanden.add(f.relative_to(ROOT).as_posix())
    if vorhanden!=set(erwartet)|{MANIFEST}:
        stop("Dateiliste weicht ab; keine Tests gestartet")
    for rel,w in erwartet.items():
        p=ROOT/rel
        if ROOT not in p.resolve().parents or sha(p)!=w:
            stop("Abweichende Prüfsumme: "+rel)
    print(f"PASS | {len(erwartet)} Dateien stimmen mit dem Manifest überein")
    return erwartet

def oeffentlichkeit_pruefen():
    # Erst nach der Dateiprüfung importieren; keine unmanifestierten Plugins.
    import Oeffentlichkeitspruefer as scanner
    findings=scanner.scan_tree(ROOT)
    orcid="0d1f4fe4173f"
    def bekannter_pruefmarker(f):
        if f.get("severity") in ("critical","high"):
            return False
        if f.get("rule")=="GERMAN_PHONE" and f.get("fingerprint")==orcid:
            return True
        return f.get("path")=="Oeffentlichkeitspruefer.py" and f.get("rule")=="PERSONAL_HOME_PATH" and f.get("fingerprint") in {"a541acfac2e6","b9f44d4003eb"}
    hinweise=[f for f in findings if not bekannter_pruefmarker(f)]
    if hinweise:
        stop("Offene Öffentlichkeits-Hinweise: "+str(len(hinweise))+". Manuell prüfen; keine Tests gestartet.")
    # Zusätzliche Suche nach privaten Quellverweisen; keine Klartextwerte ausgeben.
    link=re.compile(r"https://(?:docs|drive)\.google\.com/|https://(?:app\.)?notion\.(?:com|so)/|https://github\.com/dcgrosi/(?:GroTeck|Denki|Winzling|LunaApp|Anzeige|Module|GroWissen|wifi-GroTeck|GroHausBiografie|GroIdeen|GroSingendeDisplays|Die-Deutsche-KI|Gro)(?:[/)\s]|$)")
    # Die Regeldefinition in diesem Selbstprüfer ist keine tatsächliche Linkreferenz.
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.name in ("Selbstpruefer.py",): continue
        if p.suffix.lower() not in (".py",".gro",".mjs",".md",".txt",".json"): continue
        if link.search(p.read_text(encoding="utf-8-sig")):
            stop("Privater Verweis-Kandidat: "+p.relative_to(ROOT).as_posix())
    print("PASS | Öffentlichkeitsprüfer: keine offenen Treffer; ORCID und Scanner-Regelmuster erkannt")

def lauf():
    dateien_pruefen()
    oeffentlichkeit_pruefen()
    node=shutil.which("node")
    if not node: stop("Node.js fehlt; nichts automatisch installieren")
    env={k:os.environ[k] for k in ("PATH","SYSTEMROOT","WINDIR","HOME","TMPDIR","TEMP","TMP","LANG","LC_ALL") if k in os.environ}
    env["PYTHONDONTWRITEBYTECODE"]="1"
    gesamt=0
    for rel,args,anzahl,form in TESTS:
        p=ROOT/rel
        exe=node if p.suffix==".mjs" else sys.executable
        r=subprocess.run([exe,str(p),*args],cwd=p.parent,env=env,text=True,capture_output=True,timeout=90,check=False)
        if r.returncode!=0: stop("Test fehlgeschlagen: "+rel+" (Exit "+str(r.returncode)+")")
        if form=="json":
            try: t=json.loads(r.stdout)
            except ValueError: stop("Testbericht unlesbar: "+rel)
            n=t.get("anzahl")
        else: n=sum(l.startswith("PASS |") for l in r.stdout.splitlines())
        if n!=anzahl: stop("Prüfpunktzahl abweichend: "+rel)
        gesamt+=n
        print("PASS | "+p.name+" "+str(n)+"/"+str(anzahl))
    print("PASS | "+str(gesamt)+" begrenzte Prüfpunkte; keine automatische Änderung oder Veröffentlichung")
    return gesamt

if __name__=="__main__":
    try: lauf()
    except (RuntimeError,ValueError,OSError,subprocess.TimeoutExpired) as e:
        print("STOPP | "+str(e),file=sys.stderr)
        sys.exit(1)

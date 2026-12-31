"""GT-MISCHMODUL-3012 · isolierter Modulbaukasten-Anschluss.
Keine Eingabe wird als Programm ausgeführt; Formelrechner verwendet ausschließlich
einen kleinen AST-Operatorvorrat. Originale bleiben unverändert.
"""
from pathlib import Path
import ast, re, sys, json, importlib.util, subprocess, operator
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[2]
W=ROOT/"Quellmodule/GroDenKiModulwerkstatt09"
U=ROOT/"Quellmodule/GroTeck-Uebersetzerprobe"
sys.path.insert(0,str(W))
from werkstatt import ModulModul, mod
from pruefmodul_anschluss import Vertrag, ROOT as REPO, quell_hash

def laden(name,p):
    spec=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
FORM=laden("misch_form",U/"luna-form-0-3-2026-11-16.py")
GRO=laden("misch_gro",U/"grocode-uebersetzer-v3.py")
SP=ROOT/"Anschlussprobe/Zwillingsuebersetzung/sprachwahl.mjs"

def abschnitte(text):
    if not isinstance(text,str) or len(text)>12000:raise ValueError("Textgrenze")
    teile=[]
    def add(a,b,art,rest=None,sprache=None):
        if a==b:return
        teile.append(dict(start=a,ende=b,original=text[a:b],art=art,nutztext=text[a:b] if rest is None else rest,sprache=sprache))
    def frei(a,b):
        for line in re.finditer(r"[^\n]*\n|[^\n]+$",text[a:b]):
            x=a+line.start();y=a+line.end();s=text[x:y]
            # Das Einrücken und die ganze Originalzeile bleiben erhalten.
            if not s.strip():add(x,y,"LEER");continue
            if re.fullmatch(r"\s*[0-9()+*/^ .\-]+=[0-9()+*/^ .\-]+\s*",s):add(x,y,"MATHE",s.strip());continue
            if re.match(r"\s*(?:def |class |import |from |const |let |function |DRUCKE|FUNKTION|WENN|SOLANGE)\b",s) or re.fullmatch(r"\s*[a-zA-Z_]\w*\s*=\s*\S+\s*",s):add(x,y,"UNKLAR");continue
            pos=x
            for field in re.finditer(r"(?<!\\)\$([^$\n]+)\$",s):
                # Nur mit eindeutigem mathematischem Marker, keine Währungsheuristik.
                if not re.search(r"[+=*/^<>−]",field.group(1)):continue
                l=x+field.start();r=x+field.end();add(pos,l,"TEXT");add(l,r,"MATHE",field.group(1));pos=r
            add(pos,y,"TEXT")
    mark=re.compile(r"(?ms)^"+chr(96)*3+r"([A-Za-z0-9_-]*)[ \t]*\r?\n(.*?)^"+chr(96)*3+r"[ \t]*(?:\r?\n|$)")
    p=0
    for m in mark.finditer(text):
        frei(p,m.start())
        tag=m.group(1).lower()
        if tag in {"math","mathe","latex"}:add(m.start(),m.end(),"MATHE",m.group(2).strip(),tag)
        elif tag in {"python","py","grocode","gro","lean","javascript","js","rust","c","cpp","sql","json"}:add(m.start(),m.end(),"CODE",m.group(2),tag)
        elif tag in {"text","de","en","zh","fr","ar"}:add(m.start(),m.end(),"TEXT",m.group(2),tag if tag!="text" else None)
        else:add(m.start(),m.end(),"UNKLAR",m.group(2),tag)
        p=m.end()
    frei(p,len(text))
    assert "".join(t["original"] for t in teile)==text
    return teile

def textmod(d):
    t=d["TEXT"];s=t["nutztext"];f=FORM.parse_sentence(s)
    # Vorhandener Sprachwähler: Nur bestätigte/angegebene Metadaten; kein erfundener Detektor.
    script="import {erkenne} from "+json.dumps(SP.as_uri())+";let raw='';for await(const x of process.stdin)raw+=x;let e=JSON.parse(raw);console.log(JSON.stringify(await erkenne(e.text,e.meta?{bestaetigteSprache:e.meta}:{})));"
    proc=subprocess.run(["node","--input-type=module","-e",script],input=json.dumps({"text":s,"meta":t.get("sprache")}),text=True,capture_output=True,timeout=10,check=True)
    lang=json.loads(proc.stdout)
    return dict(art="TEXT",sprache=lang.get("sprache"),sprachstatus=lang["status"],form={"subject":f["subject"],"object":f["object"],"polarity":f["polarity"]} if f else None,status="FORM_KANDIDAT" if f else "BEDEUTUNG_OFFEN")

def zahl(n,depth=0):
    if depth>16:raise ValueError("Tiefe")
    if isinstance(n,ast.Constant) and type(n.value) is int and abs(n.value)<=10**9:v=Fraction(n.value)
    elif isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):v=zahl(n.operand,depth+1)*(1 if isinstance(n.op,ast.UAdd) else -1)
    elif isinstance(n,ast.BinOp):
        a,b=zahl(n.left,depth+1),zahl(n.right,depth+1)
        if isinstance(n.op,ast.Pow):
            if b.denominator!=1 or not 0<=b<=12:raise ValueError("Potenzgrenze")
            v=a**int(b)
        else:
            ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
            f=ops.get(type(n.op))
            if not f:raise ValueError("Operator")
            v=f(a,b)
    else:raise ValueError("Nur feste Zahlen")
    if abs(v.numerator)>10**18 or v.denominator>10**18:raise ValueError("Wertgrenze")
    return v
def mathemod(d):
    s=d["MATHE"]["nutztext"].strip().replace("^","**").replace("−","-")
    try:
        if len(s)>160 or s.count("=")!=1:raise ValueError("Gleichung erforderlich")
        a,b=(zahl(ast.parse(x.strip(),mode="eval").body) for x in s.split("="))
        return dict(art="MATHE",status="GLEICH" if a==b else "GEGENBEISPIEL",links=str(a),rechts=str(b),zahlenraum="Q")
    except (ValueError,SyntaxError,ZeroDivisionError,RecursionError):return dict(art="MATHE",status="LUECKE",grund="Keine sichere konkrete Zahlengleichung; fachlicher Beweisweg erforderlich.")

def codemod(d):
    t=d["CODE"];s=t["nutztext"];tag=t["sprache"]
    try:
        if len(s)>4000:raise ValueError("Codegrenze")
        if tag in {"py","python"}:
            ast.parse(s,mode="exec");return dict(art="CODE",sprache="python",status="SYNTAX_OK",ausgefuehrt=False)
        if tag in {"gro","grocode"}:
            u=GRO.uebersetze(s);ast.parse(u,mode="exec");return dict(art="CODE",sprache="grocode",status="UEBERSETZT_SYNTAX_OK",ausgefuehrt=False)
        return dict(art="CODE",sprache=tag,status="PRUEFER_OFFEN",ausgefuehrt=False)
    except (ValueError,SyntaxError,GRO.GroFehler,RecursionError):return dict(art="CODE",sprache=tag,status="SYNTAX_LUECKE",ausgefuehrt=False)
def offene(d):return dict(art="UNKLAR",status="LUECKE",grund="Mehrdeutige Grenze oder Sprache.",ausgefuehrt=False)
def leer(d):return dict(art="LEER",status="ERHALTEN")

def verbund():
    return ModulModul([mod("FORM_SPRACHWAHL",["TEXT"],"ERGEBNIS","Text prüfen",textmod),mod("MATHE_ZAHLPROBE",["MATHE"],"ERGEBNIS","Feste Gleichung prüfen",mathemod),mod("GROCODE_PARSER",["CODE"],"ERGEBNIS","Statisch prüfen",codemod),mod("LUECKE",["UNKLAR"],"ERGEBNIS","Nicht raten",offene),mod("LEER_ORIGINAL",["LEER"],"ERGEBNIS","Leerzeichen erhalten",leer),mod("FREMD_CODE_AUSFUEHRUNG",["CODE"],"ERGEBNIS","Nicht freigegeben",lambda _:None,False)])
def prueflauf(text,erwartet):
    """Erwartete Ausgaben werden von der Gegenprobe unabhängig vorgegeben.
    Ohne vollständiges Soll wird kein Modul ausgeführt.
    """
    t=abschnitte(text)
    if len(t)!=len(erwartet):raise ValueError("SOLL-Anzahl")
    m=verbund()
    names={"TEXT":"FORM_SPRACHWAHL","MATHE":"MATHE_ZAHLPROBE","CODE":"GROCODE_PARSER","UNKLAR":"LUECKE","LEER":"LEER_ORIGINAL"}
    source=str(Path(__file__).resolve().relative_to(REPO))
    rollen={"FORM_SPRACHWAHL":(str((U/"luna-form-0-3-2026-11-16.py").relative_to(REPO)),str(SP.relative_to(REPO))),"GROCODE_PARSER":(str((U/"grocode-uebersetzer-v3.py").relative_to(REPO)),)}
    vertr={k.name:Vertrag(k.name,"GT-MISCHMODUL-3012",quell_hash(k.arbeit),k.eingang,k.ausgang,k.erlaubt,(source,*rollen.get(k.name,()))) for k in m.module}
    out=[]
    for teil,soll in zip(t,erwartet):
        name=names[teil["art"]]
        r=m.ausfuehren({"WURZEL":"DENNIS",teil["art"]:teil},"ERGEBNIS",vertraege=vertr,soll={name:soll})
        assert r["aktiv"]==[name] and "FREMD_CODE_AUSFUEHRUNG" in r["schlafen"]
        out.append(dict(teil=teil,entscheidung=r))
    assert "".join(x["teil"]["original"] for x in out)==text
    return out

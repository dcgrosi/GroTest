from gemischte_nachricht import *
import json
f=chr(96)*3
text="Die Anzeige funktioniert nicht ohne Daten.\n"+f+"de\nDanke für die Hilfe.\n"+f+"\n2+3=5\n"+f+"gro\nDRUCKE 2+3.\n"+f+"\n"+f+"python\nprint(2+3)\n"+f+"\n"+f+"lean\ntheorem probe : 2+3=5 := by decide\n"+f+"\nx=2\n"
soll=[
dict(art="TEXT",sprache=None,sprachstatus="LUECKE",form=dict(subject="anzeige",object="daten",polarity="cannot_work_without"),status="FORM_KANDIDAT"),
dict(art="TEXT",sprache="de",sprachstatus="BESTAETIGT",form=None,status="BEDEUTUNG_OFFEN"),
dict(art="MATHE",status="GLEICH",links="5",rechts="5",zahlenraum="Q"),
dict(art="CODE",sprache="grocode",status="UEBERSETZT_SYNTAX_OK",ausgefuehrt=False),
dict(art="CODE",sprache="python",status="SYNTAX_OK",ausgefuehrt=False),
dict(art="CODE",sprache="lean",status="PRUEFER_OFFEN",ausgefuehrt=False),
dict(art="UNKLAR",status="LUECKE",grund="Mehrdeutige Grenze oder Sprache.",ausgefuehrt=False)]
r=prueflauf(text,soll)
tests=[
("Original vollständig rekonstruiert","".join(x["teil"]["original"] for x in r)==text),
("Sieben Eingänge unabhängig zugeordnet",len(r)==7),
("FORM tatsächlich erkannt",r[0]["entscheidung"]["ergebnis"]["form"]["polarity"]=="cannot_work_without"),
("Sprachwahl Originalmodul aufgerufen",r[1]["entscheidung"]["ergebnis"]["sprache"]=="de"),
("Zahlprobe exakt",r[2]["entscheidung"]["ergebnis"]["status"]=="GLEICH"),
("GroCode statisch übersetzt",r[3]["entscheidung"]["ergebnis"]["status"]=="UEBERSETZT_SYNTAX_OK"),
("Python statisch geprüft",r[4]["entscheidung"]["ergebnis"]["status"]=="SYNTAX_OK"),
("Lean nicht als ausgeführt behauptet",r[5]["entscheidung"]["ergebnis"]["status"]=="PRUEFER_OFFEN"),
("Mehrdeutige Zuweisung offen",r[6]["entscheidung"]["ergebnis"]["status"]=="LUECKE"),
("Jeder Abschnitt Vor/Nach/Soll im Original-Prüfmodul",all(len(x["entscheidung"]["pruefung"])==3 for x in r)),
("Ausführung fremden Codes bleibt aus",all(not x["entscheidung"]["ergebnis"].get("ausgefuehrt",False) and "FREMD_CODE_AUSFUEHRUNG" in x["entscheidung"]["schlafen"] for x in r))]
neg=[
("2+3=6\n",[dict(art="MATHE",status="GEGENBEISPIEL",links="5",rechts="6",zahlenraum="Q")]),
(f+"math\nx+3=5\n"+f+"\n",[dict(art="MATHE",status="LUECKE",grund="Keine sichere konkrete Zahlengleichung; fachlicher Beweisweg erforderlich.")]),
(f+"math\n1/0=3\n"+f+"\n",[dict(art="MATHE",status="LUECKE",grund="Keine sichere konkrete Zahlengleichung; fachlicher Beweisweg erforderlich.")]),
(f+"python\nprint(\n"+f+"\n",[dict(art="CODE",sprache="python",status="SYNTAX_LUECKE",ausgefuehrt=False)]),
(f+"unbekannt\n2+3=5\n"+f+"\n",[dict(art="UNKLAR",status="LUECKE",grund="Mehrdeutige Grenze oder Sprache.",ausgefuehrt=False)]),
("\n",[dict(art="LEER",status="ERHALTEN")])]
for i,(t,s) in enumerate(neg):tests.append(("Negative/Leerprobe "+str(i+1),len(prueflauf(t,s))==1))
try:
    prueflauf("2+3=5\n",[dict(art="MATHE",status="GLEICH",links="7",rechts="5",zahlenraum="Q")])
    tests.append(("Falsches Soll",False))
except Exception as e:tests.append(("Falsches Soll vom Original-Prüfkern gestoppt","SOLL_IST" in str(e)))
for n,b in tests:assert b,n
result={"anzahl":len(tests),"bestanden":[n for n,b in tests],"original":text,"abschnitte":[{"art":x["teil"]["art"],"ergebnis":x["entscheidung"]["ergebnis"],"aktiv":x["entscheidung"]["aktiv"],"schlafen":x["entscheidung"]["schlafen"],"pruefung":x["entscheidung"]["pruefung"],"belege":x["entscheidung"]["belege"]} for x in r],"grenze":"Isolierte Gegenprobe; keine freie semantische Übersetzung, kein allgemeiner Beweis, keine Codeausführung."}
print(json.dumps(result,ensure_ascii=False,indent=2))

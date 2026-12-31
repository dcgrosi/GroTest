"""GROCODE — UEBERSETZER v3 (GroCode -> Python)
Idee und Grundregeln: Dennis C. Grosser (GroTeck). v1 mit Kimi, v2/v3 mit Claude.

Benutzung:
  python grocode.py programm.gro            -> fuehrt das Programm aus
  python grocode.py programm.gro --python   -> zeigt die Python-Uebersetzung
  python grocode.py                         -> Vorfuehrung mit Beispielen

Regeln in v2 (Kurzfassung):
  .  oder !     Satzende
  ,             "dazu": in Bedingungen = UND, nach dem Doppelpunkt = naechste Aktion
  :             es folgt (nach WENN, SONST, SOLANGE, FUNKTION, optional nach DRUCKE)
  wert⇒name     Zuweisung (Zuse-Richtung: der Wert fliesst in den Namen), auch =>
  0.19          Punkt zwischen zwei Ziffern = Dezimalpunkt (Regel A)
  „Text“        woertlich
  + - * /       rechnen, + haengt auch Text an
  = < > <= >= ≤ ≥   vergleichen
  UND ODER NICHT WAHR FALSCH NICHTS
  WENN bed:aktionen.SONST:aktionen.
  ( … )         Weiche in der Weiche: eigene Saetze mit eigenem Punkt
                WENN a:(WENN b:x.SONST:y.).SONST:z.
  SOLANGE bed:aktionen.
  FUNKTION name(a,b):aktionen,GIB wert.
  DRUCKE wert
  Leerzeichen und Zeilenumbrueche sind erlaubt, aber ohne Bedeutung.
  Name muss vorher angesagt sein (Z3). Namen mit FEST vorne sind nicht aenderbar.
"""

import sys
import keyword

SCHLUESSELWOERTER = ["FUNKTION", "SOLANGE", "DRUCKE", "FALSCH", "NICHTS", "NICHT",
                     "SONST", "WENN", "WAHR", "ODER", "GIB", "UND"]
RESERVIERT = {"FÜR": "FÜR", "BIS": "BIS", "VON": "VON"}
MAX_SCHRITTE = 100000


class GroFehler(Exception):
    def __init__(self, text, zeile=None):
        self.text, self.zeile = text, zeile
        super().__init__(f"Zeile {zeile}: {text}" if zeile else text)


# ---------------------------------------------------------------- zerlegen
class Tok:
    def __init__(self, art, wert, zeile):
        self.art, self.wert, self.zeile = art, wert, zeile

    def __repr__(self):
        return f"{self.art}:{self.wert}"


def ist_buchstabe(c):
    return c.isalpha() or c == "_"


def wort_zerlegen(wort, zeile):
    """Trennt Schluesselwort vom angehaengten Namen: WENNregen -> WENN, regen."""
    if wort in RESERVIERT:
        raise GroFehler(f"„{wort}“ ist reserviert und kommt erst in v3.", zeile)
    for kw in SCHLUESSELWOERTER:
        if wort == kw:
            return [Tok("KW", kw, zeile)]
        if wort.startswith(kw):
            rest = wort[len(kw):]
            if rest[0].islower() or (rest[0].isupper() and len(rest) > 1 and rest[1].islower()):
                return [Tok("KW", kw, zeile)] + wort_zerlegen(rest, zeile)
    return [Tok("NAME", wort, zeile)]


def zerlege(code):
    toks, i, zeile, n = [], 0, 1, len(code)
    klammern = 0
    while i < n:
        c = code[i]
        if c == "\n":
            zeile += 1; i += 1; continue
        if c.isspace():                      # auch unsichtbare Sonder-Leerzeichen
            i += 1; continue
        if c in "„\"":
            ende = "“" if c == "„" else "\""
            j = code.find(ende, i + 1)
            if j < 0:
                raise GroFehler("Text geöffnet, aber nie geschlossen (P2).", zeile)
            text = code[i + 1:j]
            toks.append(Tok("TEXT", text, zeile))
            zeile += text.count("\n"); i = j + 1; continue
        if c.isdigit():
            j = i
            while j < n and code[j].isdigit():
                j += 1
            if j + 1 < n and code[j] == "." and code[j + 1].isdigit():   # Regel A
                j += 1
                while j < n and code[j].isdigit():
                    j += 1
            if klammern == 0 and j + 1 < n and code[j] == "," and code[j + 1].isdigit():
                raise GroFehler(f"„{code[i:j+2]}…“: Komma ist keine Zahl (P6). Dezimalzahl mit Punkt schreiben.", zeile)
            toks.append(Tok("ZAHL", code[i:j], zeile)); i = j; continue
        if ist_buchstabe(c):
            j = i
            while j < n and (ist_buchstabe(code[j]) or code[j].isdigit()):
                j += 1
            toks += wort_zerlegen(code[i:j], zeile); i = j; continue
        zwei = code[i:i + 2]
        if zwei in ("=>", "<=", ">="):
            toks.append(Tok("SYM", {"=>": "⇒"}.get(zwei, zwei), zeile)); i += 2; continue
        if c in ".!":
            toks.append(Tok("ENDE", c, zeile)); i += 1; continue
        if c in "()":
            klammern += 1 if c == "(" else -1
        if c in "⇒<>=+-*/(),:":
            toks.append(Tok("SYM", c, zeile)); i += 1; continue
        if c in "≤≥":
            toks.append(Tok("SYM", "<=" if c == "≤" else ">=", zeile)); i += 1; continue
        if c == "→":
            raise GroFehler("„→“ ist kein Zuweisungszeichen. Bitte ⇒ benutzen.", zeile)
        raise GroFehler(f"Das Zeichen „{c}“ hat in v2 noch keine Bedeutung.", zeile)
    toks.append(Tok("EOF", None, zeile))
    return toks


# ---------------------------------------------------------------- uebersetzen
class Uebersetzer:
    def __init__(self, toks):
        self.t, self.p = toks, 0
        self.zeilen = []
        self.bereiche = [set()]          # angesagte Namen je Ebene
        self.funktionen = {}             # name -> anzahl parameter
        self.in_funktion = False

    # --- Hilfen
    def jetzt(self):
        return self.t[self.p]

    def ist(self, art, wert=None):
        tk = self.jetzt()
        return tk.art == art and (wert is None or tk.wert == wert)

    def nimm(self, art, wert=None, fehler=None):
        tk = self.jetzt()
        if not self.ist(art, wert):
            erwartet = wert or {"ENDE": "Punkt", "NAME": "Name"}.get(art, art)
            raise GroFehler(fehler or f"Hier fehlt „{erwartet}“, gefunden: „{tk.wert}“.", tk.zeile)
        self.p += 1
        return tk

    def schreibe(self, text, tiefe):
        self.zeilen.append("    " * tiefe + text)

    def angesagt(self, name):
        return any(name in b for b in self.bereiche)

    @staticmethod
    def py(name):
        return name + "_" if keyword.iskeyword(name) else name

    # --- Programm
    def programm(self):
        while not self.ist("EOF"):
            self.anweisung(0)
        return "\n".join(self.zeilen)

    def anweisung(self, tiefe):
        tk = self.jetzt()
        if self.ist("KW", "WENN"):
            self.p += 1
            bed = self.bedingung()
            self.nimm("SYM", ":", "Nach der WENN-Bedingung fehlt der Doppelpunkt.")
            self.schreibe(f"if {bed}:", tiefe)
            self.aktionen(tiefe + 1)
            self.nimm("ENDE", fehler="WENN-Satz ohne Punkt am Ende (P3).")
            if self.ist("KW", "SONST"):
                self.p += 1
                self.nimm("SYM", ":", "Nach SONST fehlt der Doppelpunkt.")
                self.schreibe("else:", tiefe)
                self.aktionen(tiefe + 1)
                self.nimm("ENDE", fehler="SONST-Satz ohne Punkt am Ende (P3).")
        elif self.ist("KW", "SONST"):
            raise GroFehler("SONST ohne WENN davor (P1: ohne zwei keine drei).", tk.zeile)
        elif self.ist("KW", "SOLANGE"):
            self.p += 1
            bed = self.bedingung()
            self.nimm("SYM", ":", "Nach der SOLANGE-Bedingung fehlt der Doppelpunkt.")
            self.schreibe(f"_s = 0", tiefe)
            self.schreibe(f"while {bed}:", tiefe)
            self.schreibe("_s += 1", tiefe + 1)
            self.schreibe(f"if _s > {MAX_SCHRITTE}: _halt({tk.zeile})", tiefe + 1)
            self.aktionen(tiefe + 1)
            self.nimm("ENDE", fehler="SOLANGE-Satz ohne Punkt am Ende (P3).")
        elif self.ist("KW", "FUNKTION"):
            self.funktion(tiefe)
        else:
            self.aktionen(tiefe)
            self.nimm("ENDE", fehler="Satz ohne Punkt am Ende (P3).")

    def funktion(self, tiefe):
        tk = self.nimm("KW", "FUNKTION")
        if self.in_funktion:
            raise GroFehler("FUNKTION in FUNKTION kommt erst in v3.", tk.zeile)
        name = self.nimm("NAME", fehler="Nach FUNKTION fehlt der Name.").wert
        if self.angesagt(name) or name in self.funktionen:
            raise GroFehler(f"„{name}“ gibt es schon (R5: nie überschreiben).", tk.zeile)
        params = []
        if self.ist("SYM", "("):
            self.p += 1
            while not self.ist("SYM", ")"):
                params.append(self.nimm("NAME", fehler="In der Klammer gehört ein Name.").wert)
                if not self.ist("SYM", ")"):
                    self.nimm("SYM", ",")
            self.p += 1
        self.nimm("SYM", ":", "Nach dem Funktionsnamen fehlt der Doppelpunkt.")
        self.funktionen[name] = len(params)
        self.schreibe(f"def {self.py(name)}({', '.join(self.py(x) for x in params)}):", tiefe)
        self.bereiche.append(set(params))
        self.in_funktion = True
        self.aktionen(tiefe + 1, funktion=True)
        self.in_funktion = False
        self.bereiche.pop()
        self.nimm("ENDE", fehler="FUNKTION ohne Punkt am Ende (P3).")

    def aktionen(self, tiefe, funktion=False):
        while True:
            tk = self.jetzt()
            if self.ist("KW", "GIB"):
                if not self.in_funktion:
                    raise GroFehler("GIB geht nur in einer FUNKTION.", tk.zeile)
                self.p += 1
                self.schreibe(f"return {self.ausdruck()}", tiefe)
                if not self.ist("ENDE"):
                    raise GroFehler("Nach GIB ist die FUNKTION zu Ende, hier muss der Punkt kommen.", tk.zeile)
                return
            self.aktion(tiefe)
            if self.ist("SYM", ","):
                self.p += 1
                continue
            return

    def aktion(self, tiefe):
        tk = self.jetzt()
        if self.ist("KW", "DRUCKE"):
            self.p += 1
            if self.ist("SYM", ":"):
                self.p += 1
            self.schreibe(f"print(_text({self.ausdruck()}))", tiefe)
            return
        if self.ist("SYM", "(") and self.ist_block():
            self.block(tiefe)
            return
        if tk.art == "KW" and tk.wert in ("WENN", "SOLANGE", "FUNKTION", "SONST"):
            raise GroFehler(f"{tk.wert} in einem anderen Satz bitte in Klammern setzen: ({tk.wert} … .)", tk.zeile)
        if tk.art == "ENDE":
            raise GroFehler("Hier fehlt eine Aktion vor dem Punkt.", tk.zeile)
        start = self.p
        wert = self.ausdruck()
        if self.ist("SYM", "⇒"):
            self.p += 1
            ziel = self.nimm("NAME", fehler="Nach ⇒ muss ein Name kommen.").wert
            if ziel.startswith("FEST") and self.angesagt(ziel):
                raise GroFehler(f"„{ziel}“ ist FEST und darf nicht geändert werden.", tk.zeile)
            if ziel in self.funktionen:
                raise GroFehler(f"„{ziel}“ ist eine FUNKTION, kein Ding.", tk.zeile)
            self.bereiche[-1].add(ziel)
            self.schreibe(f"{self.py(ziel)} = {wert}", tiefe)
            return
        erstes = self.t[start]
        if erstes.art == "NAME" and erstes.wert in self.funktionen:
            self.schreibe(wert, tiefe)
            return
        raise GroFehler("Dieser Ausdruck tut nichts. Fehlt ⇒name oder DRUCKE?", tk.zeile)

    # --- Verschachtelung: ( … ) mit eigenen Saetzen = eigene Weiche mit eigenem Zusammenlauf
    def ist_block(self):
        """Klammer ist ein Block, wenn darin auf gleicher Ebene ein Satzende steht."""
        tiefe, i = 0, self.p
        while self.t[i].art != "EOF":
            tk = self.t[i]
            if tk.art == "SYM" and tk.wert == "(":
                tiefe += 1
            elif tk.art == "SYM" and tk.wert == ")":
                tiefe -= 1
                if tiefe == 0:
                    return False
            elif tk.art == "ENDE" and tiefe == 1:
                return True
            i += 1
        return False

    def block(self, tiefe):
        auf = self.nimm("SYM", "(")
        vorher = len(self.zeilen)
        while not self.ist("SYM", ")"):
            if self.ist("EOF"):
                raise GroFehler("Klammer geöffnet, aber nie geschlossen (P2).", auf.zeile)
            self.anweisung(tiefe)
        self.p += 1
        if len(self.zeilen) == vorher:
            self.schreibe("pass", tiefe)

    # --- Ausdruecke
    def bedingung(self):
        teile = [self.ausdruck()]
        while self.ist("SYM", ","):
            self.p += 1
            teile.append(self.ausdruck())
        return " and ".join(f"({x})" for x in teile)

    def ausdruck(self):
        links = self.und()
        while self.ist("KW", "ODER"):
            self.p += 1
            links = f"({links} or {self.und()})"
        return links

    def und(self):
        links = self.nicht()
        while self.ist("KW", "UND"):
            self.p += 1
            links = f"({links} and {self.nicht()})"
        return links

    def nicht(self):
        if self.ist("KW", "NICHT"):
            self.p += 1
            return f"(not {self.nicht()})"
        return self.vergleich()

    def vergleich(self):
        links = self.summe()
        if self.jetzt().art == "SYM" and self.jetzt().wert in ("=", "<", ">", "<=", ">="):
            op = self.nimm("SYM").wert
            op = "==" if op == "=" else op
            links = f"({links} {op} {self.summe()})"
        return links

    def summe(self):
        links = self.produkt()
        while self.jetzt().art == "SYM" and self.jetzt().wert in "+-":
            op = self.nimm("SYM").wert
            rechts = self.produkt()
            links = f"_plus({links}, {rechts})" if op == "+" else f"({links} - {rechts})"
        return links

    def produkt(self):
        links = self.einzeln()
        while self.jetzt().art == "SYM" and self.jetzt().wert in "*/":
            op = self.nimm("SYM").wert
            rechts = self.einzeln()
            links = f"({links} * {rechts})" if op == "*" else f"_teile({links}, {rechts}, {self.jetzt().zeile})"
        return links

    def einzeln(self):
        tk = self.jetzt()
        if self.ist("SYM", "-"):
            self.p += 1
            return f"(-{self.einzeln()})"
        if tk.art == "ZAHL":
            self.p += 1
            return tk.wert
        if tk.art == "TEXT":
            self.p += 1
            return repr(tk.wert)
        if tk.art == "KW" and tk.wert in ("WAHR", "FALSCH", "NICHTS"):
            self.p += 1
            return {"WAHR": "True", "FALSCH": "False", "NICHTS": "None"}[tk.wert]
        if self.ist("SYM", "("):
            self.p += 1
            innen = self.bedingung()          # Komma in Klammern = dazu (UND)
            self.nimm("SYM", ")", "Klammer geöffnet, aber nicht geschlossen (P2).")
            return f"({innen})"
        if tk.art == "NAME":
            self.p += 1
            name = tk.wert
            if name in self.funktionen:
                args = []
                if self.ist("SYM", "("):
                    self.p += 1
                    while not self.ist("SYM", ")"):
                        args.append(self.ausdruck())
                        if not self.ist("SYM", ")"):
                            self.nimm("SYM", ",", "Zwischen zwei Werten in der Klammer fehlt das Komma.")
                    self.p += 1
                if len(args) != self.funktionen[name]:
                    raise GroFehler(f"„{name}“ braucht {self.funktionen[name]} Wert(e), bekommen: {len(args)}.", tk.zeile)
                return f"{self.py(name)}({', '.join(args)})"
            if not self.angesagt(name):
                raise GroFehler(f"„{name}“ ist nicht angesagt. Erst einen Wert geben (Z3), nicht raten.", tk.zeile)
            return self.py(name)
        raise GroFehler(f"Hier fehlt ein Wert, gefunden: „{tk.wert}“.", tk.zeile)


# ---------------------------------------------------------------- Laufzeit
VORSPANN = '''
def _text(x):
    if x is True: return "WAHR"
    if x is False: return "FALSCH"
    if x is None: return "NICHTS"
    if isinstance(x, float):
        return str(int(x)) if x.is_integer() else str(round(x, 10))
    return str(x)

def _plus(a, b):
    if isinstance(a, str) or isinstance(b, str):
        return _text(a) + _text(b)
    return a + b

def _teile(a, b, zeile):
    if b == 0:
        raise _Fehler("Teilen durch 0 geht nicht.", zeile)
    return a / b

def _halt(zeile):
    raise _Fehler("SOLANGE läuft zu lange (über %d Runden). Endlosschleife?", zeile)
'''


def uebersetze(code):
    return Uebersetzer(zerlege(code)).programm()


def ausfuehren(code):
    py = uebersetze(code)
    umgebung = {"_Fehler": GroFehler}
    exec(VORSPANN.replace("%d", str(MAX_SCHRITTE)), umgebung)
    try:
        exec(py, umgebung)
    except GroFehler:
        raise
    except TypeError:
        raise GroFehler("Falsche Art von Wert (z. B. Text mit Zahl verglichen).")
    except RecursionError:
        raise GroFehler("Eine FUNKTION ruft sich endlos selbst auf.")


BEISPIEL = """
WAHR⇒regen,WAHR⇒kalt.
WENN regen,kalt:DRUCKE„nimm Regenjacke“.SONST:DRUCKE„nimm Mantel“.

950⇒preisMitRabatt.
WENN preisMitRabatt>1000:DRUCKE„Mensch entscheidet“.SONST:DRUCKE„antworte selbst“.

0.19⇒FESTsteuersatz.
FUNKTION brutto(netto):netto*(1+FESTsteuersatz)⇒summe,GIB summe.
DRUCKE„Brutto: “+brutto(100)+„ €“.

1⇒zaehler.
SOLANGE zaehler<=3:DRUCKE„Runde “+zaehler,zaehler+1⇒zaehler.

FALSCH⇒kalt.
WENN regen:(WENN kalt:DRUCKE„Jacke“.SONST:DRUCKE„Schirm“.).SONST:DRUCKE„nichts“.
"""

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            with open(sys.argv[1], encoding="utf-8") as f:
                quelle = f.read()
            if "--python" in sys.argv:
                print(uebersetze(quelle))
            else:
                ausfuehren(quelle)
        else:
            print("— GroCode —")
            print(BEISPIEL.strip())
            print("\n— läuft —")
            ausfuehren(BEISPIEL)
    except GroFehler as e:
        print(f"FEHLER: {e}")
        sys.exit(1)

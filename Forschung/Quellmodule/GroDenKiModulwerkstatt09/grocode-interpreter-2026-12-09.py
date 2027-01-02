"""
╔══════════════════════════════════════════════════════════════╗
║  GROCODE — INTERPRETER                                       ║
║  Führt GroCode selbst aus. Kein Python-Text als Umweg.       ║
║                                                              ║
║  Idee, Grundregeln und System: Dennis C. Großer (GroTeck)    ║
║  Ausgearbeitet mit: Kimi und Claude                          ║
║  Sprache der Dichter und Denker.            ✌️               ║
╚══════════════════════════════════════════════════════════════╝

Neue Datei vom 09.12.2026. Die Übersetzer v2 und v3 bleiben unberührt (R5).
Die Sprache ist dieselbe wie in v3 (Weiche in der Weiche, FUNKTION, SOLANGE).

Benutzung:
python grocode-interpreter-2026-12-09.py programm.gro           → führt aus
python grocode-interpreter-2026-12-09.py programm.gro --zeige   → zeigt den Satzbaum
python grocode-interpreter-2026-12-09.py                        → Vorführung

Zeilen mit # vorne sind Notizen für Menschen. Der Computer überliest sie.

So arbeitet er:
1. zerlege   Text → Bausteine (Befehle, Namen, Zahlen, Texte, Zeichen)
2. lese      Bausteine → Satzbaum (Prüfung nach P1–P9 und Z3)
3. Läufer    geht den Satzbaum ab und tut, was dort steht

Der Berührungspunkt unten ist die einzige Stelle, an der Englisch steht.
"""

# ════════════════════════════════════════════════════════════════
# BERÜHRUNGSPUNKT — die einzige Stelle mit Englisch.
# Die Wirtssprache (hier Python) kommt einmal ins Deutsche, danach nur noch Deutsch.
# Nicht ersetzbar: def class return if elif else while for in not and or is
# try except finally raise pass continue und die Doppelunterstrich-Namen.
# ════════════════════════════════════════════════════════════════
import sys
import pprint

Ausnahme = Exception
ArtFehler = TypeError
DateiFehler = FileNotFoundError
TiefenFehler = RecursionError
Kommazahl = float
Ganzzahl = int
WAHRWERT, FALSCHWERT, NICHTSWERT = True, False, None
drucke = print
länge = len
als_text = str
ist_art = isinstance
runde = round
irgendein = any
zippe = zip
schön_drucken = pprint.pprint
Aufrufworte = sys.argv
beende = sys.exit
setze_tiefengrenze = sys.setrecursionlimit
direkt_gestartet = __name__ == "__main__"


def ist_buchstabe(z): return z.isalpha() or z == "_"
def ist_ziffer(z): return z.isdigit()
def ist_leer(z): return z.isspace()
def ist_klein(z): return z.islower()
def ist_groß(z): return z.isupper()
def beginnt_mit(text, anfang): return text.startswith(anfang)
def zähle(text, suche): return text.count(suche)
def verbinde(trenner, teile): return trenner.join(teile)
def ist_ganz(zahl): return zahl.is_integer()
def kürze(text): return text.strip()


def lies_datei(pfad):
    try:
        with open(pfad, encoding="utf-8-sig") as datei:
            return datei.read()
    except DateiFehler:
        raise GroFehler(f"Die Datei „{pfad}“ gibt es nicht.")

# ═══════════════════════ Ende Berührungspunkt ═══════════════════

SCHLÜSSELWÖRTER = ["FUNKTION", "SOLANGE", "GROTECK", "DRUCKE", "FALSCH", "NICHTS",
                   "NICHT", "SONST", "WENN", "WAHR", "ODER", "GIB", "UND"]
RESERVIERT = ["FÜR", "BIS", "VON"]
HÖCHSTE_RUNDEN = 100000
HÖCHSTE_TIEFE = 1000

# Wer öffnet, wer schließt (tolerant: auch andere Anführungszeichen vom Handy)
TEXTANFÄNGE = {"„": "“”\"", "“": "”\"", "\"": "\""}

SIEGEL = """╔════════════════════════════════════════════╗
║  GroCode — Programmieren auf Deutsch       ║
║  Erfunden von Dennis C. Großer (GroTeck)   ║
║  Ausgearbeitet mit Kimi und Claude         ║
║  Sprache der Dichter und Denker.           ║
╚════════════════════════════════════════════╝"""


class GroFehler(Ausnahme):
    def __init__(ich, text, zeile=NICHTSWERT):
        ich.text, ich.zeile = text, zeile
        Ausnahme.__init__(ich, f"Zeile {zeile}: {text}" if zeile else text)


class Rückgabe(Ausnahme):
    """Das Zeichen für GIB: trägt das Ergebnis aus der FUNKTION heraus."""
    def __init__(ich, wert):
        ich.wert = wert


class Baustein:
    def __init__(ich, art, wert, zeile):
        ich.art, ich.wert, ich.zeile = art, wert, zeile


def gefunden(baustein):
    return "Ende des Programms" if baustein.art == "SCHLUSS" else baustein.wert


# ───────────────────────────── 1. Zerlegen: Text → Bausteine

def wort_zerlegen(wort, zeile):
    # Trennt Befehl vom angehängten Namen: WENNregen → WENN, regen
    if wort in RESERVIERT:
        raise GroFehler(f"„{wort}“ ist reserviert und kommt später.", zeile)
    for befehl in SCHLÜSSELWÖRTER:
        if wort == befehl:
            return [Baustein("BEFEHL", befehl, zeile)]
        if beginnt_mit(wort, befehl):
            rest = wort[länge(befehl):]
            if ist_klein(rest[0]) or (ist_groß(rest[0]) and länge(rest) > 1 and ist_klein(rest[1])):
                return [Baustein("BEFEHL", befehl, zeile)] + wort_zerlegen(rest, zeile)
    return [Baustein("NAME", wort, zeile)]


def zerlege(quelle):
    bausteine, i, zeile, n = [], 0, 1, länge(quelle)
    klammern = 0
    while i < n:
        z = quelle[i]
        if z == "\n":
            zeile += 1
            i += 1
            continue
        if ist_leer(z):                      # auch unsichtbare Sonder-Leerzeichen
            i += 1
            continue
        if z == "#":                         # Notiz für Menschen bis Zeilenende
            while i < n and quelle[i] != "\n":
                i += 1
            continue
        if z in TEXTANFÄNGE:
            enden = TEXTANFÄNGE[z]
            j = i + 1
            while j < n and quelle[j] not in enden:
                j += 1
            if j >= n:
                raise GroFehler("Text geöffnet, aber nie geschlossen (P2).", zeile)
            text = quelle[i + 1:j]
            bausteine.append(Baustein("TEXT", text, zeile))
            zeile += zähle(text, "\n")
            i = j + 1
            continue
        if ist_ziffer(z):
            j = i
            while j < n and ist_ziffer(quelle[j]):
                j += 1
            if j + 1 < n and quelle[j] == "." and ist_ziffer(quelle[j + 1]):   # Punkt zwischen Ziffern
                j += 1
                while j < n and ist_ziffer(quelle[j]):
                    j += 1
            if klammern == 0 and j + 1 < n and quelle[j] == "," and ist_ziffer(quelle[j + 1]):
                raise GroFehler(f"„{quelle[i:j + 2]}…“: Komma ist keine Zahl (P6). "
                                "Dezimalzahl mit Punkt schreiben.", zeile)
            bausteine.append(Baustein("ZAHL", quelle[i:j], zeile))
            i = j
            continue
        if ist_buchstabe(z):
            j = i
            while j < n and (ist_buchstabe(quelle[j]) or ist_ziffer(quelle[j])):
                j += 1
            bausteine += wort_zerlegen(quelle[i:j], zeile)
            i = j
            continue
        zwei = quelle[i:i + 2]
        if zwei in ("=>", "<=", ">="):
            bausteine.append(Baustein("ZEICHEN", "⇒" if zwei == "=>" else zwei, zeile))
            i += 2
            continue
        if z in ".!":
            bausteine.append(Baustein("ENDE", z, zeile))
            i += 1
            continue
        if z in "()":
            klammern += 1 if z == "(" else -1
        if z in "⇒<>=+-*/(),:":
            bausteine.append(Baustein("ZEICHEN", z, zeile))
            i += 1
            continue
        if z in "≤≥":
            bausteine.append(Baustein("ZEICHEN", "<=" if z == "≤" else ">=", zeile))
            i += 1
            continue
        if z == "→":
            raise GroFehler("„→“ ist kein Zuweisungszeichen. Bitte ⇒ benutzen.", zeile)
        raise GroFehler(f"Das Zeichen „{z}“ hat noch keine Bedeutung.", zeile)
    bausteine.append(Baustein("SCHLUSS", NICHTSWERT, zeile))
    return bausteine


# ───────────────────────────── 2. Lesen: Bausteine → Satzbaum
#
# Der Satzbaum besteht aus Tupeln. Der erste Eintrag sagt, was es ist.
# Sätze:   ("wenn", bedingung, folge, sonst)   ("solange", bedingung, folge, zeile)
#          ("funktion", name, angaben, folge)  ("drucke", wert)  ("setze", name, wert)
#          ("gib", wert)  ("block", folge)  ("ausdruck", wert)  ("folge", liste)
#          ("siegel",)
# Werte:   ("zahl", w) ("text", w) ("konstante", w) ("name", name, zeile)
#          ("ruf", name, werte, zeile) ("und", a, b) ("oder", a, b) ("nicht", a)
#          ("vergleich", zeichen, a, b, zeile) ("plus"/"minus"/"mal"/"durch", a, b, zeile)
#          ("minusvorzeichen", a, zeile)

KONSTANTEN = {"WAHR": WAHRWERT, "FALSCH": FALSCHWERT, "NICHTS": NICHTSWERT}


class Leser:
    def __init__(ich, bausteine):
        ich.liste, ich.stelle = bausteine, 0
        ich.bereiche = [set()]          # angesagte Namen je Ebene (Z3)
        ich.funktionen = {}             # Name → Anzahl der Werte
        ich.in_funktion = FALSCHWERT

    # --- Hilfen
    def jetzt(ich):
        return ich.liste[ich.stelle]

    def ist(ich, art, wert=NICHTSWERT):
        b = ich.jetzt()
        return b.art == art and (wert is NICHTSWERT or b.wert == wert)

    def nimm(ich, art, wert=NICHTSWERT, fehler=NICHTSWERT):
        b = ich.jetzt()
        if not ich.ist(art, wert):
            erwartet = wert or ("Punkt" if art == "ENDE" else art)
            raise GroFehler(fehler or f"Hier fehlt „{erwartet}“, gefunden: „{gefunden(b)}“.", b.zeile)
        ich.stelle += 1
        return b

    def angesagt(ich, name):
        return irgendein(name in bereich for bereich in ich.bereiche)

    # --- Programm
    def programm(ich):
        sätze = []
        while not ich.ist("SCHLUSS"):
            sätze.append(ich.anweisung())
        return sätze

    def anweisung(ich):
        b = ich.jetzt()
        if ich.ist("BEFEHL", "WENN"):
            ich.stelle += 1
            bedingung = ich.bedingung()
            ich.nimm("ZEICHEN", ":", "Nach der WENN-Bedingung fehlt der Doppelpunkt.")
            folge = ich.aktionen()
            ich.nimm("ENDE", fehler="WENN-Satz ohne Punkt am Ende (P3).")
            sonst = NICHTSWERT
            if ich.ist("BEFEHL", "SONST"):
                ich.stelle += 1
                ich.nimm("ZEICHEN", ":", "Nach SONST fehlt der Doppelpunkt.")
                sonst = ich.aktionen()
                ich.nimm("ENDE", fehler="SONST-Satz ohne Punkt am Ende (P3).")
            return ("wenn", bedingung, folge, sonst)
        if ich.ist("BEFEHL", "SONST"):
            raise GroFehler("SONST ohne WENN davor (P1: ohne zwei keine drei).", b.zeile)
        if ich.ist("BEFEHL", "SOLANGE"):
            ich.stelle += 1
            bedingung = ich.bedingung()
            ich.nimm("ZEICHEN", ":", "Nach der SOLANGE-Bedingung fehlt der Doppelpunkt.")
            folge = ich.aktionen()
            ich.nimm("ENDE", fehler="SOLANGE-Satz ohne Punkt am Ende (P3).")
            return ("solange", bedingung, folge, b.zeile)
        if ich.ist("BEFEHL", "FUNKTION"):
            return ich.funktion()
        if ich.ist("BEFEHL", "GROTECK"):
            ich.stelle += 1
            ich.nimm("ENDE", fehler="GROTECK ohne Punkt am Ende (P3).")
            return ("siegel",)
        folge = ich.aktionen()
        ich.nimm("ENDE", fehler="Satz ohne Punkt am Ende (P3).")
        return ("folge", folge)

    def funktion(ich):
        b = ich.nimm("BEFEHL", "FUNKTION")
        if ich.in_funktion:
            raise GroFehler("FUNKTION in FUNKTION geht noch nicht.", b.zeile)
        name = ich.nimm("NAME", fehler="Nach FUNKTION fehlt der Name.").wert
        if ich.angesagt(name) or name in ich.funktionen:
            raise GroFehler(f"„{name}“ gibt es schon (R5: nie überschreiben).", b.zeile)
        angaben = []
        if ich.ist("ZEICHEN", "("):
            ich.stelle += 1
            while not ich.ist("ZEICHEN", ")"):
                angaben.append(ich.nimm("NAME", fehler="In der Klammer gehört ein Name.").wert)
                if not ich.ist("ZEICHEN", ")"):
                    ich.nimm("ZEICHEN", ",")
            ich.stelle += 1
        ich.nimm("ZEICHEN", ":", "Nach dem Funktionsnamen fehlt der Doppelpunkt.")
        ich.funktionen[name] = länge(angaben)       # vorher eintragen: Selbstaufruf erlaubt
        ich.bereiche.append(set(angaben))
        ich.in_funktion = WAHRWERT
        folge = ich.aktionen()
        ich.in_funktion = FALSCHWERT
        ich.bereiche.pop()
        ich.nimm("ENDE", fehler="FUNKTION ohne Punkt am Ende (P3).")
        return ("funktion", name, angaben, folge)

    def aktionen(ich):
        folge = []
        while WAHRWERT:
            b = ich.jetzt()
            if ich.ist("BEFEHL", "GIB"):
                if not ich.in_funktion:
                    raise GroFehler("GIB geht nur in einer FUNKTION.", b.zeile)
                ich.stelle += 1
                folge.append(("gib", ich.ausdruck()))
                if not ich.ist("ENDE"):
                    raise GroFehler("Nach GIB ist die FUNKTION zu Ende, hier muss der Punkt kommen.", b.zeile)
                return folge
            folge.append(ich.aktion())
            if ich.ist("ZEICHEN", ","):
                ich.stelle += 1
                continue
            return folge

    def aktion(ich):
        b = ich.jetzt()
        if ich.ist("BEFEHL", "DRUCKE"):
            ich.stelle += 1
            if ich.ist("ZEICHEN", ":"):
                ich.stelle += 1
            return ("drucke", ich.ausdruck())
        if ich.ist("ZEICHEN", "(") and ich.ist_block():
            return ich.block()
        if b.art == "BEFEHL" and b.wert in ("WENN", "SOLANGE", "FUNKTION", "SONST", "GROTECK"):
            raise GroFehler(f"{b.wert} in einem anderen Satz bitte in Klammern setzen: ({b.wert} … .)", b.zeile)
        if b.art == "ENDE":
            raise GroFehler("Hier fehlt eine Aktion vor dem Punkt.", b.zeile)
        anfang = ich.stelle
        wert = ich.ausdruck()
        if ich.ist("ZEICHEN", "⇒"):
            ich.stelle += 1
            ziel = ich.nimm("NAME", fehler="Nach ⇒ muss ein Name kommen.").wert
            if beginnt_mit(ziel, "FEST") and ich.angesagt(ziel):
                raise GroFehler(f"„{ziel}“ ist FEST und darf nicht geändert werden.", b.zeile)
            if ziel in ich.funktionen:
                raise GroFehler(f"„{ziel}“ ist eine FUNKTION, kein Ding.", b.zeile)
            ich.bereiche[-1].add(ziel)
            return ("setze", ziel, wert)
        erstes = ich.liste[anfang]
        if erstes.art == "NAME" and erstes.wert in ich.funktionen:
            return ("ausdruck", wert)
        raise GroFehler("Dieser Ausdruck tut nichts. Fehlt ⇒name oder DRUCKE?", b.zeile)

    # --- Weiche in der Weiche: ( … ) mit eigenen Sätzen und eigenem Zusammenlauf
    def ist_block(ich):
        # Eine Klammer ist eine Weiche, wenn darin auf gleicher Ebene ein Satzende steht.
        tiefe, i = 0, ich.stelle
        while ich.liste[i].art != "SCHLUSS":
            b = ich.liste[i]
            if b.art == "ZEICHEN" and b.wert == "(":
                tiefe += 1
            elif b.art == "ZEICHEN" and b.wert == ")":
                tiefe -= 1
                if tiefe == 0:
                    return FALSCHWERT
            elif b.art == "ENDE" and tiefe == 1:
                return WAHRWERT
            i += 1
        return FALSCHWERT

    def block(ich):
        auf = ich.nimm("ZEICHEN", "(")
        sätze = []
        while not ich.ist("ZEICHEN", ")"):
            if ich.ist("SCHLUSS"):
                raise GroFehler("Klammer geöffnet, aber nie geschlossen (P2).", auf.zeile)
            sätze.append(ich.anweisung())
        ich.stelle += 1
        return ("block", sätze)

    # --- Werte und Rechnungen
    def bedingung(ich):
        wert = ich.ausdruck()
        while ich.ist("ZEICHEN", ","):          # Komma in der Bedingung = dazu (UND)
            ich.stelle += 1
            wert = ("und", wert, ich.ausdruck())
        return wert

    def ausdruck(ich):
        links = ich.und()
        while ich.ist("BEFEHL", "ODER"):
            ich.stelle += 1
            links = ("oder", links, ich.und())
        return links

    def und(ich):
        links = ich.nicht()
        while ich.ist("BEFEHL", "UND"):
            ich.stelle += 1
            links = ("und", links, ich.nicht())
        return links

    def nicht(ich):
        if ich.ist("BEFEHL", "NICHT"):
            ich.stelle += 1
            return ("nicht", ich.nicht())
        return ich.vergleich()

    def vergleich(ich):
        links = ich.summe()
        if ich.jetzt().art == "ZEICHEN" and ich.jetzt().wert in ("=", "<", ">", "<=", ">="):
            zeichen = ich.nimm("ZEICHEN")
            links = ("vergleich", zeichen.wert, links, ich.summe(), zeichen.zeile)
        return links

    def summe(ich):
        links = ich.produkt()
        while ich.jetzt().art == "ZEICHEN" and ich.jetzt().wert in ("+", "-"):
            zeichen = ich.nimm("ZEICHEN")
            rechts = ich.produkt()
            links = ("plus" if zeichen.wert == "+" else "minus", links, rechts, zeichen.zeile)
        return links

    def produkt(ich):
        links = ich.einzeln()
        while ich.jetzt().art == "ZEICHEN" and ich.jetzt().wert in ("*", "/"):
            zeichen = ich.nimm("ZEICHEN")
            rechts = ich.einzeln()
            links = ("mal" if zeichen.wert == "*" else "durch", links, rechts, zeichen.zeile)
        return links

    def einzeln(ich):
        b = ich.jetzt()
        if ich.ist("ZEICHEN", "-"):
            ich.stelle += 1
            return ("minusvorzeichen", ich.einzeln(), b.zeile)
        if b.art == "ZAHL":
            ich.stelle += 1
            return ("zahl", Kommazahl(b.wert) if "." in b.wert else Ganzzahl(b.wert))
        if b.art == "TEXT":
            ich.stelle += 1
            return ("text", b.wert)
        if b.art == "BEFEHL" and b.wert in KONSTANTEN:
            ich.stelle += 1
            return ("konstante", KONSTANTEN[b.wert])
        if ich.ist("ZEICHEN", "("):
            ich.stelle += 1
            innen = ich.bedingung()             # Komma in Klammern = dazu (UND)
            ich.nimm("ZEICHEN", ")", "Klammer geöffnet, aber nicht geschlossen (P2).")
            return innen
        if b.art == "NAME":
            ich.stelle += 1
            name = b.wert
            if name in ich.funktionen:
                werte = []
                if ich.ist("ZEICHEN", "("):
                    ich.stelle += 1
                    while not ich.ist("ZEICHEN", ")"):
                        werte.append(ich.ausdruck())
                        if not ich.ist("ZEICHEN", ")"):
                            ich.nimm("ZEICHEN", ",", "Zwischen zwei Werten in der Klammer fehlt das Komma.")
                    ich.stelle += 1
                if länge(werte) != ich.funktionen[name]:
                    raise GroFehler(f"„{name}“ braucht {ich.funktionen[name]} Wert(e), "
                                    f"bekommen: {länge(werte)}.", b.zeile)
                return ("ruf", name, werte, b.zeile)
            if not ich.angesagt(name):
                raise GroFehler(f"„{name}“ ist nicht angesagt. Erst einen Wert geben (Z3), nicht raten.", b.zeile)
            return ("name", name, b.zeile)
        raise GroFehler(f"Hier fehlt ein Wert, gefunden: „{gefunden(b)}“.", b.zeile)


def lese(quelle):
    return Leser(zerlege(quelle)).programm()


# ───────────────────────────── 3. Laufen: Satzbaum abgehen

def als_gro_text(x):
    if x is WAHRWERT:
        return "WAHR"
    if x is FALSCHWERT:
        return "FALSCH"
    if x is NICHTSWERT:
        return "NICHTS"
    if ist_art(x, Kommazahl):
        return als_text(Ganzzahl(x)) if ist_ganz(x) else als_text(runde(x, 10))
    return als_text(x)


def gro_plus(a, b):
    if ist_art(a, als_text) or ist_art(b, als_text):
        return als_gro_text(a) + als_gro_text(b)
    return a + b


class Läufer:
    def __init__(ich):
        ich.welt = {}               # Werte außerhalb von Funktionen
        ich.funktionen = {}         # Name → (Angaben, Folge)
        ich.tiefe = 0

    def laufe(ich, sätze):
        ich.folge(sätze, ich.welt)

    def folge(ich, sätze, lokal):
        for satz in sätze:
            ich.führe_aus(satz, lokal)

    def führe_aus(ich, satz, lokal):
        art = satz[0]
        if art == "folge":
            ich.folge(satz[1], lokal)
        elif art == "drucke":
            drucke(als_gro_text(ich.wert(satz[1], lokal)))
        elif art == "setze":
            lokal[satz[1]] = ich.wert(satz[2], lokal)
        elif art == "ausdruck":
            ich.wert(satz[1], lokal)
        elif art == "wenn":
            if ich.wert(satz[1], lokal):
                ich.folge(satz[2], lokal)
            elif satz[3] is not NICHTSWERT:
                ich.folge(satz[3], lokal)
        elif art == "solange":
            runden = 0
            while ich.wert(satz[1], lokal):
                runden += 1
                if runden > HÖCHSTE_RUNDEN:
                    raise GroFehler(f"SOLANGE läuft zu lange (über {HÖCHSTE_RUNDEN} Runden). "
                                    "Endlosschleife?", satz[3])
                ich.folge(satz[2], lokal)
        elif art == "funktion":
            ich.funktionen[satz[1]] = (satz[2], satz[3])
        elif art == "gib":
            raise Rückgabe(ich.wert(satz[1], lokal))
        elif art == "block":
            ich.folge(satz[1], lokal)
        elif art == "siegel":
            drucke(SIEGEL)

    def hole(ich, name, lokal, zeile):
        if name in lokal:
            return lokal[name]
        if name in ich.welt:
            return ich.welt[name]
        raise GroFehler(f"„{name}“ hat an dieser Stelle noch keinen Wert.", zeile)

    def rufe(ich, name, werte, zeile):
        if name not in ich.funktionen:
            raise GroFehler(f"Die FUNKTION „{name}“ wurde noch nicht ausgeführt (nicht definiert).", zeile)
        if ich.tiefe >= HÖCHSTE_TIEFE:
            raise GroFehler("Eine FUNKTION ruft sich endlos selbst auf.", zeile)
        angaben, folge = ich.funktionen[name]
        lokal = dict(zippe(angaben, werte))
        ich.tiefe += 1
        try:
            ich.folge(folge, lokal)
        except Rückgabe as rückgabe:
            return rückgabe.wert
        finally:
            ich.tiefe -= 1
        return NICHTSWERT

    def wert(ich, knoten, lokal):
        art = knoten[0]
        if art in ("zahl", "text", "konstante"):
            return knoten[1]
        if art == "name":
            return ich.hole(knoten[1], lokal, knoten[2])
        if art == "ruf":
            werte = [ich.wert(a, lokal) for a in knoten[2]]
            return ich.rufe(knoten[1], werte, knoten[3])
        if art == "und":
            links = ich.wert(knoten[1], lokal)
            return ich.wert(knoten[2], lokal) if links else links
        if art == "oder":
            links = ich.wert(knoten[1], lokal)
            return links if links else ich.wert(knoten[2], lokal)
        if art == "nicht":
            return not ich.wert(knoten[1], lokal)
        if art == "vergleich":
            return ich.vergleiche(knoten[1], ich.wert(knoten[2], lokal), ich.wert(knoten[3], lokal), knoten[4])
        if art == "minusvorzeichen":
            return ich.rechne("minus", 0, ich.wert(knoten[1], lokal), knoten[2])
        return ich.rechne(art, ich.wert(knoten[1], lokal), ich.wert(knoten[2], lokal), knoten[3])

    def vergleiche(ich, zeichen, a, b, zeile):
        try:
            if zeichen == "=":
                return a == b
            if zeichen == "<":
                return a < b
            if zeichen == ">":
                return a > b
            if zeichen == "<=":
                return a <= b
            return a >= b
        except ArtFehler:
            raise GroFehler("Falsche Art von Wert (Text mit Zahl verglichen).", zeile)

    def rechne(ich, art, a, b, zeile):
        if art == "plus":
            try:
                return gro_plus(a, b)
            except ArtFehler:
                raise GroFehler("Falsche Art von Wert (Zahl mit Wahr/Nichts addiert).", zeile)
        if ist_art(a, als_text) or ist_art(b, als_text):
            raise GroFehler("Mit Text geht nur +. Rechnen braucht Zahlen.", zeile)
        try:
            if art == "minus":
                return a - b
            if art == "mal":
                return a * b
            if b == 0:
                raise GroFehler("Teilen durch 0 geht nicht.", zeile)
            return a / b
        except ArtFehler:
            raise GroFehler("Falsche Art von Wert (Rechnen mit Nichts).", zeile)


def ausführen(quelle):
    setze_tiefengrenze(30000)
    läufer = Läufer()
    try:
        läufer.laufe(lese(quelle))
    except TiefenFehler:
        raise GroFehler("Eine FUNKTION ruft sich endlos selbst auf.")
    except Rückgabe:
        raise GroFehler("GIB geht nur in einer FUNKTION.")


BEISPIEL = """
# Weiche mit Dazu in der Bedingung
WAHR⇒regen,WAHR⇒kalt.
WENN regen,kalt:DRUCKE„nimm Regenjacke“.SONST:DRUCKE„nimm Mantel“.

950⇒preisMitRabatt.
WENN preisMitRabatt>1000:DRUCKE„Mensch entscheidet“.SONST:DRUCKE„antworte selbst“.

0.19⇒FESTsteuersatz.
FUNKTION brutto(netto):netto*(1+FESTsteuersatz)⇒summe,GIB summe.
DRUCKE„Brutto: “+brutto(100)+„ €“.

1⇒zaehler.
SOLANGE zaehler<=3:DRUCKE„Runde “+zaehler,zaehler+1⇒zaehler.

# Weiche in der Weiche
FALSCH⇒kalt.
WENN regen:(WENN kalt:DRUCKE„Jacke“.SONST:DRUCKE„Schirm“.).SONST:DRUCKE„nichts“.

# Eine FUNKTION, die sich selbst ruft
FUNKTION fak(n):(WENN n<=1:GIB 1.SONST:GIB n*fak(n-1).).
DRUCKE„5! = “+fak(5).

GROTECK.
"""

if direkt_gestartet:
    try:
        if länge(Aufrufworte) > 1:
            quelle = lies_datei(Aufrufworte[1])
            if "--zeige" in Aufrufworte:
                schön_drucken(lese(quelle), width=100)
            else:
                ausführen(quelle)
        else:
            drucke("— GroCode —")
            drucke(kürze(BEISPIEL))
            drucke("\n— läuft —")
            ausführen(BEISPIEL)
    except GroFehler as fehler:
        drucke(f"FEHLER: {fehler}")
        beende(1)

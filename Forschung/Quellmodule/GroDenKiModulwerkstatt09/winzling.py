#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# DER WINZLING - STUFE 1 (die eigene KI, kleinste Stufe)
# Wächter-Bau vom 16.11.2026 nach Dennis' besiegeltem 9-Punkte-Katalog.
# Reines Python (Standardbibliothek), KEINE Zusatz-Pakete: laeuft ueberall.
#
# Aufbau nach Dennis' Architektur:
#   FUTTER (Dennis' Texte) -> KERN (lernt Wort- und Satzbau)
#   -> TÜR (speichert nur nach "ja") -> SPEICHER (anhaengen-only, Regel 5).
#
# Die Aufmerksamkeit im Kern arbeitet mit NACHFRAGE, ANGEBOT und
# LIEFERUNG als drei GETRENNTEN Wegen (die rechnerisch geprüfte Weise;
# Nachrechnung drüben vom 16.11.2026: alle Werte stimmten).
#
# EHRLICHE GRENZE (Katalog Punkt 2): Diese Stufe lernt Wort- und
# Satzbau-Statistik. KEINE klugen Antworten im Chat-Sinn.
# Der SPEICHER liegt AUSSERHALB der Gewichte (Katalog Punkt 4):
# Was von Dennis im Futter stand, liegt als DATEI im Futter-Ordner,
# nicht in den Gewichten. Die Gewichte sind nur Zahlen.
#
# Start (Dialog):   python winzling-stufe-1-2026-11-16.py
# Lern-Lauf:        python winzling-stufe-1-2026-11-16.py --lauf 120
# Bestand ansehen:  python winzling-stufe-1-2026-11-16.py --bestand
# Text erzeugen:    python winzling-stufe-1-2026-11-16.py --text
#
# Futter: Textdateien (.md/.txt) in den Ordner "Futter" neben dieses
# Skript legen. Dennis entscheidet, was der Winzling isst (TÜR-Prinzip
# schon beim Futter). Ohne Futter stellt sich der Winzling schlafend.

import argparse
import json
import math
import random
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
FUTTER_ORDNER = ORDNER / "Futter"
GEDAECHTNIS = ORDNER / "Gedaechtnis"
SPEICHER_DATEI = ORDNER / "winzling_speicher.sqlite3"

T_FENSTER = 16      # wie viele Zeichen der Winzling auf einmal ansieht
D_INNEN = 32        # Breite der inneren Darstellung
KOEPFE = 2          # Aufmerksamkeits-Koepfe
FFN_BREITE = 64     # Breite der Zwischenschicht
LERNRATE = 2e-3
SEED = 1


# ------------------------------------------------------------ Hilfs-Rechnen

def mm(a, b):
    """Matrix a (Zeilenzahl x n) mal Matrix b (n x Spaltenzahl)."""
    b_spalten = list(zip(*b))
    return [[sum(x * y for x, y in zip(zeile, spalte)) for spalte in b_spalten]
            for zeile in a]


def tm(a):
    """Matrix umdrehen (Transponieren)."""
    return [list(z) for z in zip(*a)]


def addto(ziel, wert):
    for i in range(len(ziel)):
        zi, wi = ziel[i], wert[i]
        for j in range(len(zi)):
            zi[j] += wi[j]


def colsum(m):
    """Summe je Spalte."""
    ergebnis = [0.0] * len(m[0])
    for zeile in m:
        for j, w in enumerate(zeile):
            ergebnis[j] += w
    return ergebnis


def softmax_zeile(werte):
    hoechster = max(werte)
    exp = [math.exp(w - hoechster) for w in werte]
    s = sum(exp)
    return [w / s for w in exp]


def kopie(m):
    return [list(z) for z in m]


# ------------------------------------------------------------------- Futter

def futter_holen():
    """Liest alle Texte aus dem Futter-Ordner. Herkunft wird mitgeführt."""
    if not FUTTER_ORDNER.exists():
        return "", []
    teile, herkunft = [], []
    for pfad in sorted(FUTTER_ORDNER.glob("*")):
        if pfad.suffix.lower() not in (".md", ".txt"):
            continue
        text = pfad.read_text(encoding="utf-8", errors="replace")
        teile.append(text)
        herkunft.append({"datei": pfad.name, "zeichen": len(text)})
    return "\n".join(teile), herkunft


# --------------------------------------------------------------------- Kern

class Kern:
    """Der kleine Rechenkern. Alle Gewichte sind nur Zahlen; Dennis'
    Texte liegen als DATEIEN im Futter-Ordner, nie in den Gewichten."""

    NAMEN = ("E", "P", "W_nachfrage", "W_angebot", "W_lieferung",
             "W_zwischen", "b_zwischen", "W_ausgang", "b_ausgang")

    def __init__(self, vokabular_groesse, seed=SEED):
        random.seed(seed)
        self.V = vokabular_groesse
        self.d = D_INNEN
        self.T = T_FENSTER
        self.H = KOEPFE
        self.hd = D_INNEN // KOEPFE
        self.ffn = FFN_BREITE

        def gauss_zeile(n, s):
            return [random.gauss(0.0, s) for _ in range(n)]

        def gauss_feld(zeilen, spalten, s):
            return [gauss_zeile(spalten, s) for _ in range(zeilen)]

        s = 0.08
        self.E = gauss_feld(self.V, self.d, s)          # Zeichen-Darstellung
        self.P = gauss_feld(self.T, self.d, 0.01)       # Platz-Darstellung
        # Drei GETRENNTE Wege der Aufmerksamkeit (Nachfrage/Angebot/Lieferung)
        self.W_nachfrage = gauss_feld(self.d, self.d, s)
        self.W_angebot = gauss_feld(self.d, self.d, s)
        self.W_lieferung = gauss_feld(self.d, self.d, s)
        self.W_zwischen = gauss_feld(self.d, self.ffn, s)
        self.b_zwischen = [[0.0] * self.ffn]
        self.W_ausgang = gauss_feld(self.ffn, self.d, s)
        self.b_ausgang = [[0.0] * self.d]
        self.adam = {}
        for name in self.NAMEN:
            feld = getattr(self, name)
            nullen = [[0.0] * len(zeile) for zeile in feld]
            self.adam[name] = (nullen,
                              [[0.0] * len(zeile) for zeile in feld])

    # ---- Adam-Schritt ----
    def adam_schritt(self, gradienten, schritt):
        b1, b2, eps = 0.9, 0.999, 1e-8
        for name in self.NAMEN:
            feld = getattr(self, name)
            grad = gradienten[name]
            moment, geschw = self.adam[name]
            korrektur1 = 1.0 - b1 ** schritt
            korrektur2 = 1.0 - b2 ** schritt
            for i in range(len(feld)):
                zi, gi, mi, vi = feld[i], grad[i], moment[i], geschw[i]
                for j in range(len(zi)):
                    g = gi[j]
                    mi[j] = b1 * mi[j] + (1 - b1) * g
                    vi[j] = b2 * vi[j] + (1 - b2) * g * g
                    zi[j] -= LERNRATE * (mi[j] / korrektur1) / (
                        math.sqrt(vi[j] / korrektur2) + eps)

    # ---- Vorwärts ----
    def vorwaerts(self, idx):
        T, d, hd, H = len(idx), self.d, self.hd, self.H
        x = [[self.E[i][k] + self.P[t][k] for k in range(d)]
             for t, i in enumerate(idx)]
        nachfrage = mm(x, self.W_nachfrage)
        angebot = mm(x, self.W_angebot)
        lieferung = mm(x, self.W_lieferung)
        aufmerksam = [[0.0] * d for _ in range(T)]
        verteilungen = []
        for h in range(H):
            q = [zeile[h * hd:(h + 1) * hd] for zeile in nachfrage]
            k = [zeile[h * hd:(h + 1) * hd] for zeile in angebot]
            v = [zeile[h * hd:(h + 1) * hd] for zeile in lieferung]
            massstab = math.sqrt(hd)
            punkte = []
            for t, qt in enumerate(q):
                zeile = []
                for s, ks in enumerate(k):
                    if s > t:
                        # Vorhang: Die Zukunft bleibt unsichtbar, sonst
                        # koennte der Winzling beim Lernen schummeln.
                        zeile.append(-1e9)
                    else:
                        zeile.append(sum(a * b for a, b in zip(qt, ks))
                                      / massstab)
                punkte.append(zeile)
            vert = [softmax_zeile(p) for p in punkte]
            verteilungen.append(vert)
            for t in range(T):
                ziel = aufmerksam[t]
                for s in range(T):
                    gewicht = vert[t][s]
                    if gewicht:
                        vs = v[s]
                        for j in range(hd):
                            ziel[h * hd + j] += gewicht * vs[j]
        x1 = [[x[t][k] + aufmerksam[t][k] for k in range(d)] for t in range(T)]
        zwischen_raw = mm(x1, self.W_zwischen)
        zwischen_raw = [[zwischen_raw[t][j] + self.b_zwischen[0][j]
                         for j in range(self.ffn)] for t in range(T)]
        zwischen = [[w if w > 0 else 0.0 for w in zeile] for zeile in zwischen_raw]
        ausgang = mm(zwischen, self.W_ausgang)
        ausgang = [[ausgang[t][k] + self.b_ausgang[0][k] for k in range(d)]
                   for t in range(T)]
        x2 = [[x1[t][k] + ausgang[t][k] for k in range(d)] for t in range(T)]
        logits = mm(x2, tm(self.E))
        probs = [softmax_zeile(zeile) for zeile in logits]
        puffer = {"x": x, "verteilungen": verteilungen, "x1": x1,
                  "zwischen_raw": zwischen_raw, "zwischen": zwischen,
                  "x2": x2, "aufmerksam": aufmerksam,
                  "nachfrage": nachfrage, "angebot": angebot,
                  "lieferung": lieferung}
        return probs, puffer

    # ---- Rückwärts (Gradienten von Hand, geprüft im Prüfprogramm) ----
    def rueckwaerts(self, idx, ziele, puffer, probs):
        T, d, hd, H = self.T, self.d, self.hd, self.H
        gradienten = {name: [[0.0] * len(getattr(self, name)[0])
                             for _ in range(len(getattr(self, name)))]
                      for name in self.NAMEN}
        # Ausgabe-Schicht (geteilte Zeichen-Darstellung E)
        dlogits = [[(probs[t][v] - (1.0 if v == ziele[t] else 0.0)) / T
                    for v in range(self.V)] for t in range(T)]
        dx2 = mm(dlogits, self.E)
        for t in range(T):
            for v in range(self.V):
                g = dlogits[t][v]
                if g:
                    x2t = puffer["x2"][t]
                    zeile = gradienten["E"][v]
                    for k in range(d):
                        zeile[k] += g * x2t[k]
        # Restpfade
        dx1 = [list(zeile) for zeile in dx2]   # Pfad ueber den Sprung (Residual)
        dz = mm(dx2, tm(self.W_ausgang))
        addto(gradienten["W_ausgang"], mm(tm(puffer["zwischen"]), dx2))
        gradienten["b_ausgang"][0] = [
            gradienten["b_ausgang"][0][j] + colsum(dx2)[j] for j in range(d)]
        dzwischen_raw = [[dz[t][j] if puffer["zwischen_raw"][t][j] > 0 else 0.0
                          for j in range(self.ffn)] for t in range(T)]
        addto(gradienten["W_zwischen"], mm(tm(puffer["x1"]), dzwischen_raw))
        gradienten["b_zwischen"][0] = [
            gradienten["b_zwischen"][0][j] + sum(dzwischen_raw[t][j] for t in range(T))
            for j in range(self.ffn)]
        dzx1 = mm(dzwischen_raw, tm(self.W_zwischen))
        for t in range(T):
            for k in range(d):
                dx1[t][k] += dzx1[t][k]
        # Aufmerksamkeit rückwärts, Kopf für Kopf
        dx = [[dx1[t][k] for k in range(d)] for t in range(T)]  # Residual zu x
        daufmerksam = dx1
        d_nachfrage = [[0.0] * d for _ in range(T)]
        d_angebot = [[0.0] * d for _ in range(T)]
        d_lieferung = [[0.0] * d for _ in range(T)]
        for h in range(H):
            vert = puffer["verteilungen"][h]
            v = [zeile[h * hd:(h + 1) * hd] for zeile in puffer["lieferung"]]
            q = [zeile[h * hd:(h + 1) * hd] for zeile in puffer["nachfrage"]]
            k = [zeile[h * hd:(h + 1) * hd] for zeile in puffer["angebot"]]
            da = [zeile[h * hd:(h + 1) * hd] for zeile in daufmerksam]
            dvert = mm(da, tm(v))          # (T,T)
            dv = mm(tm(vert), da)          # (T,hd)
            massstab = math.sqrt(hd)
            dpunkte = [[dvert[t][s] * vert[t][s] for s in range(T)] for t in range(T)]
            for t in range(T):
                r = sum(dpunkte[t])
                for s in range(T):
                    dpunkte[t][s] -= r * vert[t][s]
            dq = mm(dpunkte, k)            # ohne Skalierung
            dk = mm(tm(dpunkte), q)
            for t in range(T):
                for j in range(hd):
                    d_nachfrage[t][h * hd + j] += dq[t][j] / massstab
                    d_angebot[t][h * hd + j] += dk[t][j] / massstab
                    d_lieferung[t][h * hd + j] += dv[t][j]
        addto(gradienten["W_nachfrage"], mm(tm(puffer["x"]), d_nachfrage))
        addto(gradienten["W_angebot"], mm(tm(puffer["x"]), d_angebot))
        addto(gradienten["W_lieferung"], mm(tm(puffer["x"]), d_lieferung))
        # Der Weg zurueck durch die drei Projektionen zur Eingabe
        # (der numerische Pruefgriff hat dieses Stueck angemahnt:
        #  ohne ihn lernten E und P zu langsam, weil ein ganzes
        #  Stueck Rueckweg fehlte)
        for name, dz in (("W_nachfrage", d_nachfrage),
                         ("W_angebot", d_angebot),
                         ("W_lieferung", d_lieferung)):
            addto(dx, mm(dz, tm(getattr(self, name))))
        # Eingangs-Darstellung (E an den gewählten Stellen, P je Platz)
        for t in range(T):
            for k in range(d):
                gradienten["P"][t][k] += dx[t][k]
                gradienten["E"][idx[t]][k] += dx[t][k]
        return gradienten

    def verlust(self, probs, ziele):
        T = len(probs)
        return -sum(math.log(probs[t][ziele[t]] + 1e-12)
                    for t in range(T)) / T

    def parameter_zahl(self):
        def feld(n):
            return sum(len(z) for z in n)
        return (feld(self.E) + feld(self.P) + feld(self.W_nachfrage) +
                feld(self.W_angebot) + feld(self.W_lieferung) +
                feld(self.W_zwischen) + feld(self.b_zwischen) +
                feld(self.W_ausgang) + feld(self.b_ausgang))


# ------------------------------------------------------------------ Speicher

def speicher_oeffnen():
    db = sqlite3.connect(str(SPEICHER_DATEI))
    db.executescript("""
        CREATE TABLE IF NOT EXISTS laeufe (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            iterationen_gesamt INTEGER NOT NULL,
            verlust_start REAL NOT NULL,
            verlust_ende REAL NOT NULL,
            beispiel_text TEXT NOT NULL,
            futter_quellen TEXT NOT NULL,
            status TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS beziehungen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            erstellt_am TEXT NOT NULL,
            von TEXT NOT NULL,
            zu TEXT NOT NULL,
            richtung TEXT NOT NULL,
            quelle TEXT NOT NULL,
            entstanden_aus TEXT NOT NULL,
            status TEXT NOT NULL
        );
        CREATE TRIGGER IF NOT EXISTS laeufe_kein_update
        BEFORE UPDATE ON laeufe
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf laeufe ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS laeufe_kein_delete
        BEFORE DELETE ON laeufe
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf laeufe ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS beziehungen_kein_update
        BEFORE UPDATE ON beziehungen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: UPDATE auf beziehungen ist verboten (Regel 5).');
        END;
        CREATE TRIGGER IF NOT EXISTS beziehungen_kein_delete
        BEFORE DELETE ON beziehungen
        BEGIN
            SELECT RAISE(ABORT, 'Anhaengen-only: DELETE auf beziehungen ist verboten (Regel 5).');
        END;
    """)
    db.commit()
    return db


def jetzt():
    return datetime.now().astimezone().isoformat(timespec="seconds")


# -------------------------------------------------------------------- State

def standsdateien():
    GEDAECHTNIS.mkdir(exist_ok=True)
    nummern = []
    for pfad in GEDAECHTNIS.glob("stand-*.json"):
        try:
            nummern.append((int(pfad.stem.split("-")[1]), pfad))
        except (IndexError, ValueError):
            continue
    return sorted(nummern)


def stand_laden(kern, vokabular):
    """Laedt den neuesten Stand, wenn der Zeichensatz passt."""
    dateien = standsdateien()
    if not dateien:
        return 0
    nummer, pfad = dateien[-1]
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    if daten["vokabular"] != vokabular:
        raise SystemExit("Der gespeicherte Stand passt nicht zum heutigen "
                          "Futter (anderer Zeichensatz). Neuer Ordner oder "
                          "gleiches Futter noetig; nichts wird ueberschrieben.")
    for name in kern.NAMEN:
        setattr(kern, name, daten["parameter"][name])
    if not daten.get("vorhang"):
        raise SystemExit("Der gespeicherte Stand stammt aus der Zeit ohne "
                         "Vorhang und wird nicht weiterverwendet. "
                         "Nichts wird ueberschrieben.")
    kern.adam = {name: ([[0.0] * len(zeile) for zeile in getattr(kern, name)],
                        [[0.0] * len(zeile) for zeile in getattr(kern, name)])
                 for name in kern.NAMEN}
    return daten["iterationen"]


def stand_speichern(kern, vokabular, iterationen):
    GEDAECHTNIS.mkdir(exist_ok=True)
    nummer = (standsdateien()[-1][0] + 1) if standsdateien() else 1
    daten = {
        "stand": nummer,
        "erstellt_am": jetzt(),
        "iterationen": iterationen,
        "vokabular": vokabular,
        "vorhang": True,
        "parameter": {name: getattr(kern, name) for name in kern.NAMEN},
    }
    pfad = GEDAECHTNIS / f"stand-{nummer:04d}.json"
    pfad.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
    return pfad


# ------------------------------------------------------------- Lernen/Erzeugen

def beispiele(text, vokabular, anzahl, rnd, ids=None):
    leer = vokabular.index(" ")
    if ids is None:
        umschlag = {c: i for i, c in enumerate(vokabular)}
        ids = [umschlag.get(c, leer) for c in text]
    T = T_FENSTER
    for _ in range(anzahl):
        pos = rnd.randrange(0, max(1, len(ids) - T - 1))
        stück = ids[pos:pos + T + 1]
        if len(stück) < T + 1:
            stück = (stück + [leer] * (T + 1))[:T + 1]
        yield stück[:T], stück[1:T + 1]


def text_zeugen(kern, vokabular, rnd, anfang, laenge=180, temperatur=0.9):
    text_ids = [vokabular.index(c) if c in vokabular else vokabular.index(" ")
                for c in anfang[-T_FENSTER:]]
    zeichen = list(anfang)
    for _ in range(laenge):
        probs, _ = kern.vorwaerts(text_ids[-T_FENSTER:])
        letzte = probs[-1]
        if temperatur <= 0.01:
            wahl = max(range(len(letzte)), key=lambda i: letzte[i])
        else:
            gewichte = [w ** (1.0 / temperatur) for w in letzte]
            gesamt = sum(gewichte)
            r = rnd.random() * gesamt
            wahl, lauf = 0, 0.0
            for i, g in enumerate(gewichte):
                lauf += g
                if lauf >= r:
                    wahl = i
                    break
        text_ids.append(wahl)
        zeichen.append(vokabular[wahl])
    return "".join(zeichen)


def lauf(dauer, antworten=None):
    """Ein Lern-Lauf: trainiert bis 'dauer' Sekunden, zeigt das Ergebnis
    und haengt NACH DEM JA des Nutzers an (TÜR)."""
    quelle = list(antworten) if antworten is not None else None

    def frage(text):
        if quelle is None:
            return input(text).strip().lower()
        if not quelle:
            raise RuntimeError("Prueflauf: erwartete TUER-Antwort fehlt.")
        return quelle.pop(0).strip().lower()

    text, herkunft = futter_holen()
    if not text:
        raise SystemExit("Kein Futter gefunden. Textdateien in den Ordner "
                         "'Futter' legen - Dennis entscheidet, was der "
                         "Winzling isst.")
    vokabular = sorted(set(text))
    umschlag = {c: i for i, c in enumerate(vokabular)}
    ids = [umschlag.get(c, umschlag[" "]) for c in text]
    kern = Kern(len(vokabular))
    bisher = stand_laden(kern, vokabular)
    rnd = random.Random(SEED + 7)

    verlauf = []

    def ein_schritt():
        idx, ziele = next(beispiele(text, vokabular, 1, rnd, ids))
        probs, puffer = kern.vorwaerts(idx)
        verlust = kern.verlust(probs, ziele)
        gradienten = kern.rueckwaerts(idx, ziele, puffer, probs)
        kern.adam_schritt(gradienten, ein_schritt.n + 1)
        ein_schritt.n += 1
        return verlust

    ein_schritt.n = bisher

    if bisher == 0:
        rnd0 = random.Random(SEED)
        idx, ziele = next(beispiele(text, vokabular, 1, rnd0, ids))
        probs, _ = kern.vorwaerts(idx)
        verlust_start = kern.verlust(probs, ziele)
    else:
        verlust_start = None

    import time
    start = time.time()
    letzte_meldung = 0
    anfangs_proben = []
    while time.time() - start < dauer:
        verlust = ein_schritt()
        if len(anfangs_proben) < 25:
            anfangs_proben.append(verlust)
        if ein_schritt.n - letzte_meldung >= 25:
            verlauf.append((ein_schritt.n, round(verlust, 4)))
            letzte_meldung = ein_schritt.n
    verlust_ende = verlust
    if verlust_start is None:
        verlust_start = (sum(anfangs_proben) / len(anfangs_proben)
                         if anfangs_proben else verlust_ende)

    beispiel = text_zeugen(kern, vokabular, random.Random(SEED + 3),
                           anfang="Dennis ", laenge=160)
    quellen_text = "; ".join(h["datei"] + " (" + str(h["zeichen"]) + " Z)"
                             for h in herkunft)

    print(f"Iterationen gesamt: {ein_schritt.n}")
    print(f"Verlust: {verlust_start:.4f} -> {verlust_ende:.4f}")
    print("Verlauf:", ", ".join(f"{n}:{v}" for n, v in verlauf[-8:]))
    print(f"Parameter (nur Zahlen): {kern.parameter_zahl()}")
    print("Beispiel-Text nach dem Lauf:")
    print("-" * 40)
    print(beispiel)
    print("-" * 40)

    if frage("Diesen Lauf ins Gedächtnis anhaengen? (ja/nein): ") != "ja":
        print("Nicht angehaengt. Der Rechenstand bleibt nur im Arbeitsspeicher.")
        return
    stand_speichern(kern, vokabular, ein_schritt.n)
    db = speicher_oeffnen()
    cur = db.execute(
        "INSERT INTO laeufe (erstellt_am, iterationen_gesamt, verlust_start, "
        "verlust_ende, beispiel_text, futter_quellen, status) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (jetzt(), ein_schritt.n, verlust_start, verlust_ende,
         beispiel, quellen_text, "freigegeben"))
    db.commit()
    lauf_id = int(cur.lastrowid)
    print(f"Angehaengt als Lauf {lauf_id}. Fruehere Eintraege bleiben.")
    if frage("Beziehung anlegen: Winzling haengt ab von seinem Futter? (ja/nein): ") == "ja":
        db.execute(
            "INSERT INTO beziehungen (erstellt_am, von, zu, richtung, quelle, "
            "entstanden_aus, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (jetzt(), "winzling", "dennis-futter", "haengt_ab_von",
             "Stufe-1-Bau " + jetzt()[:10],
             "futter:" + "+".join(h["datei"] for h in herkunft),
             "freigegeben"))
        db.commit()
        print("Beziehung angehaengt: eigene Entitaet mit Herkunft zu allen "
              "Futter-Dateien.")
    db.close()


def bestand_zeigen():
    db = speicher_oeffnen()
    laeufe = db.execute("SELECT * FROM laeufe ORDER BY id").fetchall()
    if not laeufe:
        print("Gedaechtnis leer.")
    for r in laeufe:
        print(f'[{r[0]}] {r[1]} | Iterationen {r[2]} | Verlust {r[3]} -> {r[4]}'
              f' | Status {r[7]} | Futter: {r[6]}')
        print(f'    Beispiel: {r[5][:90]}...')
    bez = db.execute("SELECT * FROM beziehungen ORDER BY id").fetchall()
    if not bez:
        print("Noch keine Beziehungen.")
    for r in bez:
        print(f'[{r[0]}] {r[1]} | {r[2]} haengt ab von {r[3]} | entstanden_aus: {r[6]}')
    db.close()


def text_zeigen():
    text, _ = futter_holen()
    if not text:
        raise SystemExit("Kein Futter gefunden.")
    vokabular = sorted(set(text))
    kern = Kern(len(vokabular))
    stand_laden(kern, vokabular)
    rnd = random.Random(SEED + 5)
    print(text_zeugen(kern, vokabular, rnd, anfang="Dennis ", laenge=220))
    print()
    print("Ehrliche Grenze: Stufe 1 lernt Wort- und Satzbau, kein Verstehen.")


def main():
    parser = argparse.ArgumentParser(description="Der Winzling, Stufe 1")
    parser.add_argument("--lauf", type=int, default=None,
                        help="Lern-Lauf: Dauer in Sekunden")
    parser.add_argument("--bestand", action="store_true")
    parser.add_argument("--text", action="store_true")
    args = parser.parse_args()
    if args.lauf is not None:
        lauf(args.lauf)
    elif args.bestand:
        bestand_zeigen()
    elif args.text:
        text_zeigen()
    else:
        print("Der Winzling, Stufe 1. Befehle: --lauf SEKUNDEN | --bestand | --text")
        print("Futter liegt im Ordner 'Futter' neben diesem Skript.")


if __name__ == "__main__":
    main()
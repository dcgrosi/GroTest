"""Isolierte Gegenprobe: echtes ModulModul mit Prüfstation an jeder Grenze.
Nur synthetische Daten; keine Nutzerdaten, keine Speicherdateien, kein Netz.
"""
from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import werkstatt as basis
from pruefmodul_anschluss import PruefFehler, Pruefmodul, Vertrag, quell_hash, STANDARD_RUECKWEG

ROOT = Path(__file__).resolve().parents[3]


def geprueft_ausfuehren(engine, daten, gesucht, vertraege, pruefer=None):
    """Nutzt den vorhandenen Modulplan, führt aber jedes Modul nur nach Vor-
    und Nachprüfung aus. Der Nachweis von M1 liegt vor der Vorprüfung von M2.
    """
    pruefer = pruefer or Pruefmodul()
    if daten.get("WURZEL") != "DENNIS":
        raise ValueError("Wurzel fehlt")
    plan = engine.plan(daten, gesucht)
    if plan is None:
        return {"status": "LUECKE", "aktiv": [], "journal": pruefer.journal}
    werte = dict(daten)
    aktiv = []
    for modul in plan:
        vertrag = vertraege.get(modul.name)
        if vertrag is None:
            raise PruefFehler("VERTRAG_FEHLT:" + modul.name)
        pruefer.vor(modul, vertrag, werte)
        eingang = {k: werte[k] for k in modul.eingang}
        ergebnis = modul.arbeit(eingang)
        pruefer.nach(modul, vertrag, ergebnis)
        werte[modul.ausgang] = ergebnis
        aktiv.append(modul.name)
    return {
        "status": "FUND",
        "ergebnis": werte[gesucht],
        "aktiv": aktiv,
        "journal": pruefer.journal,
    }


def abruf(daten):
    return [{"kennung": "ZA", "begriff": daten["frage"]}]


def ausgabe(daten):
    return {"kennung": daten["treffer"][0]["kennung"], "antwort": "Fundstelle geprüft"}


def ausgabe_leer(daten):
    return None


def vertrag(modul, freigabe=True, quellpfade=None, rueckweg=None):
    if quellpfade is None:
        quellpfade = (Path(__file__).resolve().relative_to(ROOT).as_posix(),)
    return Vertrag(
        modulkennung=modul.name,
        version="probe-1",
        quell_sha256=quell_hash(modul.arbeit),
        eingang=modul.eingang,
        ausgang=modul.ausgang,
        freigabe=freigabe,
        quellpfade=tuple(quellpfade),
        rueckweg=STANDARD_RUECKWEG if rueckweg is None else rueckweg,
    )


def muss_stoppen(label, funktion, erwartet):
    try:
        funktion()
    except PruefFehler as fehler:
        assert str(fehler) == erwartet, (label, str(fehler), erwartet)
        print("PASS | STOPP " + label + " | " + erwartet, flush=True)
        return
    raise AssertionError(label + ": hätte stoppen müssen")


def typgrenzen():
    aufrufe = []

    def liefern(d):
        return d["wert"]

    def weiter(d):
        aufrufe.append("B")
        return d["mitte"]

    a = basis.mod("A", ["wert"], "mitte", "Typprüfung", liefern)
    b = basis.mod("B", ["mitte"], "ziel", "Folgeaufruf", weiter)
    kette = basis.ModulModul([a, b])
    plan = {"A": vertrag(a), "B": vertrag(b)}

    def lauf(ist, ziel):
        return kette.ausfuehren({"WURZEL": "DENNIS", "wert": ist}, "ziel",
                                vertraege=plan, soll={"A": ziel, "B": ziel})

    for ist, ziel in [
        ({"ok": 1}, {"ok": True}), ([0], [False]), ((1.0,), (1,)),
        ({(True,): "a"}, {(1,): "a"}), ({True}, {1}),
        (frozenset([False]), frozenset([0])), ([1], (1,)),
        ({"a": [{"b": (False,)}]}, {"a": [{"b": (0,)}]}),
    ]:
        muss_stoppen("Typgrenze " + repr(ist), lambda: lauf(ist, ziel), "SOLL_IST:A")
    assert not aufrufe
    ok = {"a": [True, (0,)], "b": {1, 2}}
    assert lauf(ok, dict(reversed(list(ok.items()))))["status"] == "FUND"
    assert aufrufe == ["B"]


def rueckweggrenzen():
    import tempfile
    m = basis.mod("ABRUF", ["frage"], "treffer", "Synthetische Rückwegprobe", abruf)
    daten = {"WURZEL": "DENNIS", "frage": "Probe"}
    for pfad, fehler in [
        ("Modulwerkstatt/NICHT-VORHANDEN-TEST-3112", "RUECKWEG_FEHLT"),
        ("Modulwerkstatt/Pruefprotokolle/Anschlussprobe", "RUECKWEG_FEHLT"),
        ("", "RUECKWEG"), (".", "RUECKWEG"),
        ("../Modulregister.md", "RUECKWEG"),
        ("/tmp", "RUECKWEG"),
        ("C:\\Windows", "RUECKWEG"),
        ("https://example.invalid", "RUECKWEG"),
        (".git", "RUECKWEG"),
        (123, "RUECKWEG"),
    ]:
        p = Pruefmodul()
        v = vertrag(m, rueckweg=pfad)
        muss_stoppen("Rückweg " + repr(pfad), lambda: p.vor(m, v, daten), fehler)
        assert not p.journal and not p.nachweise
    p=Pruefmodul()
    v=vertrag(m)
    p.vor(m,v,daten); p.nach(m,v,abruf(daten))
    assert p.nachweise[0]["rueckweg_ziel"]==STANDARD_RUECKWEG
    assert p.nachweise[1]["rueckweg_ziel"]==STANDARD_RUECKWEG
    print("PASS | Standardrückweg vor und nach Ausführung vorhanden", flush=True)
    p=Pruefmodul()
    p.vor(m,v,daten)
    muss_stoppen("geänderter Rückweg", lambda: p.nach(
        m, vertrag(m,rueckweg="Modulwerkstatt/Pruefmodul.txt"), abruf(daten)),
        "RUECKWEG_GEAENDERT")
    assert p.journal==["VOR:ABRUF"]
    with tempfile.TemporaryDirectory(prefix="rueckweg-probe-",dir=ROOT) as td:
        ziel=Path(td)/"test.txt"
        ziel.write_text("synthetisch",encoding="utf-8")
        v2=vertrag(m,rueckweg=ziel.relative_to(ROOT).as_posix())
        p=Pruefmodul();p.vor(m,v2,daten);ziel.unlink()
        muss_stoppen("Rückweg nach Vorprüfung gelöscht",lambda:p.nach(m,v2,abruf(daten)),"RUECKWEG_FEHLT")
        assert p.journal==["VOR:ABRUF"]
        with tempfile.TemporaryDirectory() as ausserhalb:
            extern=Path(ausserhalb)/"test.txt"; extern.write_text("synthetisch",encoding="utf-8")
            link=Path(td)/"extern"
            link.symlink_to(extern)
            p=Pruefmodul()
            muss_stoppen("Symlink außerhalb",lambda:p.vor(
                m,vertrag(m,rueckweg=link.relative_to(ROOT).as_posix()),daten),"RUECKWEG")
            assert not p.journal
    print("PASS | Rückweg-Neuprüfung vollständig", flush=True)


def pruefen():
    typgrenzen()
    rueckweggrenzen()
    m1 = basis.mod("ABRUF", ["frage"], "treffer", "Synthetischer Abruf", abruf)
    m2 = basis.mod("AUSGABE", ["treffer"], "antwort", "Synthetische Ausgabe", ausgabe)
    engine = basis.ModulModul([m1, m2])
    vertraege = {"ABRUF": vertrag(m1), "AUSGABE": vertrag(m2)}

    # Erfolgsfall: Das Prüfmodul liegt nach M1 und vor M2.
    p = Pruefmodul()
    r = geprueft_ausfuehren(engine, {"WURZEL": "DENNIS", "frage": "Zahnrad"},
                            "antwort", vertraege, p)
    assert r["status"] == "FUND"
    assert r["aktiv"] == ["ABRUF", "AUSGABE"]
    assert r["ergebnis"]["kennung"] == "ZA"
    assert p.journal == ["VOR:ABRUF", "NACH:ABRUF", "VOR:AUSGABE", "NACH:AUSGABE"]
    assert p.journal.index("NACH:ABRUF") < p.journal.index("VOR:AUSGABE")
    print("PASS | Modulfolge mit Prüfmodul an jeder Grenze", flush=True)

    # Direkter Ergebnisvergleich: Standard und geprüfter Weg mit exakt
    # denselben Modulen, Daten und Zielwerten.
    standard = engine.ausfuehren(
        {"WURZEL": "DENNIS", "frage": "Zahnrad"}, "antwort",
        vertraege=vertraege, soll={
            "ABRUF": [{"kennung": "ZA", "begriff": "Zahnrad"}],
            "AUSGABE": {"kennung": "ZA", "antwort": "Fundstelle geprüft"},
        },
    )
    assert standard["status"] == r["status"]
    assert standard["aktiv"] == r["aktiv"]
    assert standard["ergebnis"] == r["ergebnis"]
    print("PASS | Standard- und Prüfadapter liefern identisches Ergebnis", flush=True)
    print(json.dumps({
        "vergleich": "GLEICH",
        "standard": {
            "status": standard["status"],
            "aktiv": standard["aktiv"],
            "ergebnis": standard["ergebnis"],
        },
        "geprueft": {
            "status": r["status"],
            "aktiv": r["aktiv"],
            "ergebnis": r["ergebnis"],
        },
    }, ensure_ascii=False), flush=True)

    # Falsche Quellversion: kein Modul darf starten.
    falsche = dict(vertraege)
    falsche["ABRUF"] = Vertrag("ABRUF", "probe-1", "0" * 64,
                                m1.eingang, m1.ausgang, True)
    muss_stoppen("falsche Quell-SHA", lambda: geprueft_ausfuehren(
        engine, {"WURZEL": "DENNIS", "frage": "Zahnrad"}, "antwort", falsche),
        "QUELL_SHA256")

    # Fehlende Freigabe: GroCode-Durchlass stoppt vor der Ausführung.
    keine_freigabe = dict(vertraege)
    keine_freigabe["ABRUF"] = vertrag(m1, freigabe=False)
    muss_stoppen("fehlende Freigabe", lambda: geprueft_ausfuehren(
        engine, {"WURZEL": "DENNIS", "frage": "Zahnrad"}, "antwort", keine_freigabe),
        "FREIGABE")

    # Fehlender Eingang: kein Fachmodul wird gestartet.
    muss_stoppen("fehlender Eingang", lambda: Pruefmodul().vor(
        m1, vertraege["ABRUF"], {"WURZEL": "DENNIS"}),
        "EINGANG_FEHLT")

    # Leerer Ausgang: das zweite Modul darf nicht beginnen.
    m2leer = basis.mod("AUSGABE", ["treffer"], "antwort", "Leere Testausgabe", ausgabe_leer)
    engine_leer = basis.ModulModul([m1, m2leer])
    vertraege_leer = {"ABRUF": vertrag(m1), "AUSGABE": vertrag(m2leer)}
    p_leer = Pruefmodul()
    muss_stoppen("leerer Ausgang zwischen Modulen", lambda: geprueft_ausfuehren(
        engine_leer, {"WURZEL": "DENNIS", "frage": "Zahnrad"}, "antwort",
        vertraege_leer, p_leer), "AUSGANG_LEER")
    assert p_leer.journal == ["VOR:ABRUF", "NACH:ABRUF", "VOR:AUSGABE", "NACH:AUSGABE"][:3]
    print("PASS | Folge-Modul nach leerem Ausgang nicht ausgeführt", flush=True)

    # Wurzelpflicht: wie bei der vorhandenen Standardausführung.
    try:
        geprueft_ausfuehren(engine, {"frage": "Zahnrad"}, "antwort", vertraege)
        raise AssertionError("fehlende Wurzel hätte stoppen müssen")
    except ValueError as fehler:
        assert str(fehler) == "Wurzel fehlt"
        print("PASS | STOPP fehlende Wurzel | Wurzel fehlt", flush=True)

    # Ein Modul ohne Freigabe darf den GroCode-Durchlass nicht passieren.
    gesperrt = basis.mod("GESPERRT", ["frage"], "block", "Gesperrtes Testmodul", abruf, erlaubt=False)
    p_gesperrt = Pruefmodul()
    try:
        p_gesperrt.vor(gesperrt, vertrag(gesperrt), {"WURZEL": "DENNIS", "frage": "Zahnrad"})
        raise AssertionError("gesperrtes Modul hätte stoppen müssen")
    except PruefFehler as fehler:
        assert str(fehler) == "GROCODE_DURCHLASS:VORLEGEN"
        print("PASS | STOPP gesperrtes Modul | VORLEGEN", flush=True)

    # Falsche Modulkennung wird ebenfalls vor dem Start abgewiesen.
    identitaet = dict(vertraege)
    identitaet["ABRUF"] = Vertrag("FREMD", "probe-1", quell_hash(m1.arbeit),
                                   m1.eingang, m1.ausgang, True)
    muss_stoppen("falsche Modulkennung", lambda: geprueft_ausfuehren(
        engine, {"WURZEL": "DENNIS", "frage": "Zahnrad"}, "antwort", identitaet),
        "IDENTITAET")

    print(json.dumps({"status": "PASS", "pruefpunkte": 8, "rueckweg_neu": 14,
                      "modulfolge": r["aktiv"], "pruefjournal": p.journal},
                     ensure_ascii=False), flush=True)


if __name__ == "__main__":
    pruefen()

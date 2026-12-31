"""Technische Anschlussprobe des vorhandenen manuellen Prüfmoduls.
Die Regeln stammen aus Modulwerkstatt/Pruefmodul.txt. Diese Datei ist
eine Testumsetzung, keine Produktivfreigabe und kein Ersatz der Arbeitsbeschreibung.
"""
from __future__ import annotations

import hashlib
import inspect
import os
from dataclasses import dataclass
from pathlib import Path

import werkstatt as basis

ROOT = Path(__file__).resolve().parents[3]
POLICY = ROOT / "Modulwerkstatt" / "Pruefmodul.txt"
STANDARD_RUECKWEG = "Modulwerkstatt/Modulregister.md"
POLICY_REQUIRED = (
    "tatsächlichen Zustand",
    "erwarteten Zustand",
    "Original-ID",
    "Prüfsumme",
    "Rückweg",
    "keine eigenmächtige Korrektur",
)


class PruefFehler(RuntimeError):
    pass


def quell_hash(funktion):
    return hashlib.sha256(inspect.getsource(funktion).encode("utf-8")).hexdigest()


def datei_hash(pfad: Path) -> str:
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


@dataclass(frozen=True)
class Vertrag:
    modulkennung: str
    version: str
    quell_sha256: str
    eingang: frozenset[str]
    ausgang: str
    freigabe: bool
    quellpfade: tuple[str, ...] = ()
    rueckweg: str = STANDARD_RUECKWEG


class Pruefmodul:
    """Prüft Quelle, Identität, Schnittstelle und Vor-/Nachzustand."""
    def __init__(self):
        if not POLICY.is_file():
            raise PruefFehler("PRUEFMODUL_BESCHREIBUNG_FEHLT")
        self.policy_sha256 = datei_hash(POLICY)
        policy = POLICY.read_text(encoding="utf-8-sig")
        fehlend = [wort for wort in POLICY_REQUIRED if wort not in policy]
        if fehlend:
            raise PruefFehler("PRUEFMODUL_REGEL_FEHLT:" + ",".join(fehlend))
        self.commit = os.environ.get("GITHUB_SHA", "lokal-ungebunden")
        self.repository = os.environ.get("GITHUB_REPOSITORY", "dcgrosi/GroTest")
        self.journal = []
        self.nachweise = []
        self._vorher = {}
        self._rueckwege = {}

    def _quellen(self, vertrag):
        if not vertrag.quellpfade:
            raise PruefFehler("QUELLDATEI_FEHLT")
        belege = {}
        for relativ in vertrag.quellpfade:
            pfad = (ROOT / relativ).resolve()
            if ROOT.resolve() not in pfad.parents or not pfad.is_file():
                raise PruefFehler("QUELLORT:" + relativ)
            belege[relativ] = datei_hash(pfad)
        return belege

    def _rueckweg(self, vertrag):
        """Nur vorhandene, interne, nicht versteckte Datei-/Ordnerziele."""
        wert = vertrag.rueckweg
        if (type(wert) is not str or not wert or wert != wert.strip()
                or "\\" in wert or ":" in wert or "\x00" in wert):
            raise PruefFehler("RUECKWEG")
        relativ = Path(wert)
        if relativ.is_absolute() or not relativ.parts or any(
                teil.startswith(".") for teil in wert.split("/")):
            raise PruefFehler("RUECKWEG")
        try:
            ziel = (ROOT / relativ).resolve(strict=True)
        except (OSError, RuntimeError, ValueError):
            raise PruefFehler("RUECKWEG_FEHLT") from None
        wurzel = ROOT.resolve()
        if (wurzel not in ziel.parents or
                any(teil.startswith(".") for teil in ziel.relative_to(wurzel).parts)
                or not (ziel.is_file() or ziel.is_dir())):
            raise PruefFehler("RUECKWEG")
        return (wert, ziel.relative_to(wurzel).as_posix())

    def vor(self, modul, vertrag, werte):
        if vertrag.modulkennung != modul.name:
            raise PruefFehler("IDENTITAET")
        if not vertrag.version:
            raise PruefFehler("VERSION_FEHLT")
        if vertrag.quell_sha256 != quell_hash(modul.arbeit):
            raise PruefFehler("QUELL_SHA256")
        if vertrag.eingang != modul.eingang or vertrag.ausgang != modul.ausgang:
            raise PruefFehler("SCHNITTSTELLE")
        if type(vertrag.freigabe) is not bool or not vertrag.freigabe:
            raise PruefFehler("FREIGABE")
        rueckweg = self._rueckweg(vertrag)
        if not vertrag.eingang.issubset(werte):
            raise PruefFehler("EINGANG_FEHLT")
        quellen = self._quellen(vertrag)
        if datei_hash(POLICY) != self.policy_sha256:
            raise PruefFehler("PRUEFMODUL_QUELLE_GEAENDERT")
        wurzel = werte.get("WURZEL") == "DENNIS"
        durchlass = basis.durchlass(
            wurzel, True, True, vertrag.freigabe and modul.erlaubt, True
        )
        if durchlass != "WEITER":
            raise PruefFehler("GROCODE_DURCHLASS:" + durchlass)
        self._vorher[modul.name] = quellen
        self._rueckwege[modul.name] = rueckweg
        self.nachweise.append({
            "modul": modul.name,
            "phase": "VOR",
            "repository": self.repository,
            "commit": self.commit,
            "version": vertrag.version,
            "quellen_sha256": quellen,
            "pruefmodul_sha256": self.policy_sha256,
            "rueckweg": vertrag.rueckweg,
            "rueckweg_ziel": rueckweg[1],
        })
        self.journal.append("VOR:" + modul.name)

    def nach(self, modul, vertrag, ergebnis):
        if vertrag.ausgang != modul.ausgang:
            raise PruefFehler("AUSGANGSVERTRAG")
        if ergebnis is None:
            raise PruefFehler("AUSGANG_LEER")
        rueckweg = self._rueckweg(vertrag)
        if rueckweg != self._rueckwege.get(modul.name):
            raise PruefFehler("RUECKWEG_GEAENDERT")
        aktuell = self._quellen(vertrag)
        if aktuell != self._vorher.get(modul.name):
            raise PruefFehler("QUELLE_WAEHREND_LAUF_GEAENDERT")
        if datei_hash(POLICY) != self.policy_sha256:
            raise PruefFehler("PRUEFMODUL_QUELLE_GEAENDERT")
        self.nachweise.append({
            "modul": modul.name,
            "phase": "NACH",
            "quellen_sha256": aktuell,
            "ergebnis_typ": type(ergebnis).__name__,
            "ergebnis_vorhanden": True,
            "rueckweg_ziel": rueckweg[1],
        })
        self.journal.append("NACH:" + modul.name)

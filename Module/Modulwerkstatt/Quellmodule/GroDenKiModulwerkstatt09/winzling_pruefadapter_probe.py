"""Echte Winzling-Anschlussprobe für den Prüfadapter.
Verwendet den vorhandenen werkstatt.lernprobe()-Weg und ausschließlich
synthetisches Futter in einer temporären SQLite-Datei. Keine Nutzerdaten,
keine dauerhaften Gewichte, keine Änderung an Originalmodulen.
"""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import werkstatt as basis
import pruefadapter_probe as adapter


def check(name: str, condition: bool) -> None:
    if not condition:
        raise AssertionError(name)
    print("PASS | " + name, flush=True)


def pruefen() -> None:
    with tempfile.TemporaryDirectory(prefix="winzling-pruefadapter-") as tmp:
        puffer = basis.Lernpuffer(Path(tmp) / "synthetisches-lernen.sqlite")
        futter = (
            "frage Zahnrad suchen ZA fund antwort ABRUF Winzling "
            "Unterschied Bezug Ordnung "
        ) * 12
        check(
            "synthetisches Futter nur mit ausdrücklicher Testfreigabe angenommen",
            puffer.anbieten(
                "W-ADAPTER-01", futter, "synthetische CI-Gegenprobe",
                ja=True, synthetisch=True
            ),
        )
        check("keine zweite Futterannahme bei gleicher Kennung",
              not puffer.anbieten(
                  "W-ADAPTER-01", futter, "synthetische CI-Gegenprobe",
                  ja=True, synthetisch=True
              ))

        def winzling_lernen(daten):
            if daten["freigabeFutter"] is not True:
                raise ValueError("TUER")
            return basis.lernprobe(puffer, schritte=24)

        winzling = basis.mod(
            "WINZLING",
            ["freigabeFutter", "futter"],
            "lernstand",
            "Vorhandener Winzling-Lernweg über werkstatt.lernprobe",
            winzling_lernen,
        )
        engine = basis.ModulModul([winzling])
        vertraege = {"WINZLING": adapter.vertrag(
            winzling,
            quellpfade=(
                "Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09/werkstatt.py",
                "Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09/winzling.py",
                "Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09/pruefmodul_anschluss.py",
            ),
            rueckweg="Modulwerkstatt/Modulregister.md",
        )}
        daten = {
            "WURZEL": "DENNIS",
            "freigabeFutter": True,
            "futter": puffer.text(),
        }

        # Gleicher Original-Lernweg, identische Eingaben, temporärer Puffer.
        standard = engine.ausfuehren(
            daten, "lernstand", vertraege=vertraege,
            soll={"WINZLING": lambda x: (
                x["status"] == "RAM-KANDIDAT" and basis.typgleich(x["schritte"], 24)
                and x["gewichte_gespeichert"] is False
                and all(type(x[k]) in (int, float) for k in ("vorher", "nachher"))
                and math.isfinite(x["vorher"]) and math.isfinite(x["nachher"])
                and 0 <= x["nachher"] < x["vorher"])})
        pruefer = adapter.Pruefmodul()
        geprueft = adapter.geprueft_ausfuehren(
            engine, daten, "lernstand", vertraege, pruefer
        )
        check("echter Winzling-Lernweg im Standardpfad ausgeführt",
              standard["aktiv"] == ["WINZLING"])
        check("echter Winzling-Lernweg im geprüften Pfad ausgeführt",
              geprueft["aktiv"] == ["WINZLING"])
        check("Standard- und Prüfadapter-Ergebnis identisch",
              standard["ergebnis"] == geprueft["ergebnis"])
        messung = geprueft["ergebnis"]
        check("Winzling meldet RAM-Kandidat",
              messung["status"] == "RAM-KANDIDAT")
        check("Gewichte bleiben ungespeichert",
              messung["gewichte_gespeichert"] is False)
        check("Lernmessung ist endlich und Verlust sinkt",
              math.isfinite(messung["vorher"])
              and math.isfinite(messung["nachher"])
              and messung["nachher"] < messung["vorher"])
        check("Prüfstation liegt vor und nach Winzling",
              pruefer.journal == ["VOR:WINZLING", "NACH:WINZLING"])

        # Keine Freigabe im Eingang: der Winzling darf nicht lernen.
        gesperrt = dict(daten)
        gesperrt["freigabeFutter"] = False
        p_gesperrt = adapter.Pruefmodul()
        try:
            adapter.geprueft_ausfuehren(
                engine, gesperrt, "lernstand", vertraege, p_gesperrt
            )
        except ValueError as fehler:
            check("fehlende Futterfreigabe stoppt vor dem Lernlauf",
                  str(fehler) == "TUER"
                  and p_gesperrt.journal == ["VOR:WINZLING"])
        else:
            raise AssertionError("fehlende Futterfreigabe hätte stoppen müssen")

        # Der temporäre Puffer wird geschlossen; es gibt keinen Gewichtsstand.
        puffer.schliessen()
        print(
            "ERGEBNIS | WINZLING-ANSCHLUSSPROBE PASS | "
            f"vorher={messung['vorher']:.10f} | "
            f"nachher={messung['nachher']:.10f} | "
            "RAM-only | keine Gewichtsdatei",
            flush=True,
        )


if __name__ == "__main__":
    pruefen()

"""GroTeck M05. Manuell starten, nur bestätigte Restklassen ausgeben."""
import json
from pathlib import Path
import tempfile

def pruefen(kandidaten, ziel):
    # Die Eingabe besteht ausschließlich aus Restklassen, nie aus Programmcode.
    ziel.unlink(missing_ok=True)
    if type(kandidaten) is not list:
        raise ValueError("Liste erforderlich")
    if any(type(r) is not int or not 0 <= r < 18 for r in kandidaten):
        raise ValueError("Rest außerhalb des Bereichs")
    if len(set(kandidaten)) != len(kandidaten):
        raise ValueError("Doppelter Rest")
    soll = {r for r in range(18) if r % 2 == 1 and (r % 3 == 1 or r % 9 == 0)}
    rueckweg = {r for r in range(18) if r % 6 == 1 or r == 9}
    if set(kandidaten) != soll or soll != rueckweg:
        raise ValueError("Gegenprobe fehlgeschlagen")
    ziel.write_text(json.dumps(sorted(soll)) + "\n", encoding="utf-8")

def selbsttest():
    with tempfile.TemporaryDirectory() as ordner:
        ziel = Path(ordner) / "probe.json"
        gut = [1, 7, 9, 13]
        fehler = [list(range(1,18,2)), gut+[3], gut[:-1], gut+[1],
                  gut+[19], [True,7,9,13], [], None]
        for falsch in fehler:
            pruefen(gut, ziel)
            try:
                pruefen(falsch, ziel)
            except ValueError:
                if ziel.exists():
                    raise RuntimeError("Veraltete Ausgabe")
            else:
                raise RuntimeError("Fehler unerkannt")
        print("8 Gegenproben abgewiesen")

if __name__ == "__main__":
    hier = Path(__file__).resolve().parent
    ziel = hier / "geprueft.json"
    ziel.unlink(missing_ok=True)
    selbsttest()
    pruefen(json.loads((hier / "vorschlag.json").read_text(encoding="utf-8")), ziel)
    print("18 Klassen verglichen. Ausgabe", ziel.read_text().strip())

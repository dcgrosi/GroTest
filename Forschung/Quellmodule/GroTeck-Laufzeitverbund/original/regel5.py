# Originalauszug stufe5.py, ohne Modellpfad
import stufe3
def regel_pfad(db, frage):
    art, wort = stufe3.erkenne(db, frage)
    if art is None:
        return None
    soll = [r[0] for r in db.execute(
        "SELECT feld FROM pflichtfelder WHERE vorgangsart = ? ORDER BY position, id",
        (art,)).fetchall()]
    return f"Regel-Pfad: Stichwort '{wort}' -> Vorgangsart '{art}'. Die Tuer fragt: " + \
        ", ".join(f + "?" for f in soll)



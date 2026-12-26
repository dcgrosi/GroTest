"""26.12.2026 · GT-BIO-QUER-08 · GroTeck · GroTest"""
from io import BytesIO
from itertools import product
from random import Random

from PIL import Image, ImageDraw
import sehen
from lernen import start, spiegel, weitere, kontrast, soll

farben = ['#b52e48', '#198553', '#255aad']


def zeichnen(paar, art, rng, form):
    bild = Image.new('RGB', (240, 104), '#fffaf1')
    stift = ImageDraw.Draw(bild)
    stift.line((119, 0, 119, 103), '#ddd7cc', 2)
    for seite, n in enumerate(paar):
        orte = [(x, y) for x in (22, 60, 98) for y in (26, 78)]
        rng.shuffle(orte)
        for i in range(n):
            x, y = orte[i]
            x += rng.randint(-3, 3)
            y += rng.randint(-5, 5)
            r = rng.randint(8, 13)
            farbe = rng.choice(farben)
            if art in ('Kontakt bunt', 'Kontakt einfarbig'):
                x, y, r = 30 + 21 * i, 52, 10
                farbe = farben[i % 3] if art == 'Kontakt bunt' else farben[0]
            x += seite * 120
            if form == 0:
                stift.ellipse((x-r, y-r, x+r, y+r), farbe)
            elif form == 1:
                stift.rectangle((x-r, y-r, x+r, y+r), farbe)
            else:
                stift.polygon([(x-r,y), (x,y-r), (x+r,y), (x,y+r)], farbe)
    if art == 'Störpunkte':
        for _ in range(60):
            stift.point((rng.randrange(240), rng.randrange(104)), '#202020')
    datei = BytesIO()
    bild.save(datei, format='PNG')
    return datei.getvalue()


def pruefen():
    rng = Random(2608)
    regeln = sehen.modell()
    bekannt = {x for x, _ in start + spiegel + weitere + kontrast}
    faelle = [x for x in product(range(5), repeat=4) if x not in bekannt]
    print('Bedingung | Paare | alle vier Zahlen richtig | Beziehung richtig | beides richtig')
    for art in ('Abstand', 'Störpunkte', 'Kontakt bunt', 'Kontakt einfarbig'):
        werte = [[0, 0, 0], [0, 0, 0]]
        for j, x in enumerate(faelle):
            vor = zeichnen(x[:2], art, rng, j % 3)
            nach = zeichnen(x[2:], art, rng, j % 3)
            for farbe in (False, True):
                zahlen, name = sehen.auswerten(BytesIO(vor), BytesIO(nach), regeln, farbe)
                a, b = zahlen == x, name == soll(*x)
                for k, ok in enumerate((a, b, a and b)):
                    werte[int(farbe)][k] += int(ok)
        for modus, wert in zip(('Flächen', 'Farbkanäle'), werte):
            print(art, modus, len(faelle), *wert, sep=' | ')


if __name__ == '__main__':
    pruefen()
# GroTest · GroTeck · GT-BIO-QUER-08 · 26.12.2026

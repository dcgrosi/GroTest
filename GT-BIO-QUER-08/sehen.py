"""26.12.2026 · GT-BIO-QUER-08 · GroTeck · GroTest"""
import argparse
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'GT-BIO-QUER-07'))
import lernen


def zaehlen(datei, farben=True):
    """Eingabe ist nur ein Bild. Die linke und rechte Hälfte bilden zwei Felder."""
    with Image.open(datei) as bild:
        rgb = np.asarray(ImageOps.exif_transpose(bild).convert('RGB'), dtype=np.int16)
    vorn = rgb.mean(axis=2) < 190
    # Dunkle Objekte nach dominierendem Farbkanal trennen.
    kanal = rgb.argmax(axis=2) if farben else np.zeros_like(vorn, dtype=int)
    mitte = rgb.shape[1] / 2
    mengen = [0, 0]
    for k in range(3 if farben else 1):
        etikett, n = ndimage.label(vorn & (kanal == k), structure=np.ones((3, 3)))
        groessen = np.bincount(etikett.ravel())
        for i, (_, spalten) in enumerate(ndimage.find_objects(etikett), 1):
            if groessen[i] >= 16:
                rechts = (spalten.start + spalten.stop) / 2 >= mitte
                mengen[int(rechts)] += 1
    return tuple(mengen)


def modell():
    return lernen.suchen(lernen.start + lernen.spiegel + lernen.weitere + lernen.kontrast)


def auswerten(vor, nach, regeln, farben=True):
    zahlen = zaehlen(vor, farben) + zaehlen(nach, farben)
    return zahlen, lernen.vorhersage(lernen.szene('●', zahlen), regeln)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Zwei Bilder mit heller Fläche vergleichen')
    parser.add_argument('vorher')
    parser.add_argument('nachher')
    parser.add_argument('--ohne-farbe', action='store_true')
    args = parser.parse_args()
    x, name = auswerten(args.vorher, args.nachher, modell(), not args.ohne_farbe)
    print(f'Links / rechts: {x[:2]} → {x[2:]} · Gesamt: {sum(x[:2])} → {sum(x[2:])} · {name}')
# GroTest · GroTeck · GT-BIO-QUER-08 · 26.12.2026

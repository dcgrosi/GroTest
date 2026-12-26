"""26.12.2026 · GT-BIO-QUER-07 · GroTeck · GroTest"""
from itertools import product
from lernen import start, spiegel, weitere, kontrast, suchen, szene, vorhersage


def pruefen():
    daten = start + spiegel + weitere + kontrast
    modelle = suchen(daten)
    if len(modelle) != 1:
        raise AssertionError('Mehrdeutige Auswahl')
    # Unabhängige Berechnung über zwei Ortsänderungen, ohne soll().
    for a, b, c, d in product(range(11), repeat=4):
        links, rechts = c - a, d - b
        if links == rechts == 0:
            name = 'gleich'
        elif links * rechts < 0:
            name = 'umlegen' if abs(links) == abs(rechts) else 'gemischt'
        else:
            name = 'hinzufügen' if max(links, rechts) > 0 else 'wegnehmen'
        x = (a, b, c, d)
        antwort = vorhersage(szene('●', x), modelle)
        if antwort != name:
            raise AssertionError((x, antwort, name))
    print('14 641 Zustände inklusive der 16 Lehrbeispiele bestätigt.')


if __name__ == '__main__':
    pruefen()
# GroTest · GroTeck · GT-BIO-QUER-07 · 26.12.2026

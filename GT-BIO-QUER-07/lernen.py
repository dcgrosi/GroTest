"""26.12.2026 · GT-BIO-QUER-07 · GroTeck · GroTest"""
from itertools import combinations, product
from collections import Counter

# Die vier Eingaben sind Gruppen von Symbolen in zeitlicher Reihenfolge.
def szene(zeichen, zahlen):
    return tuple(zeichen * n for n in zahlen)


def signatur(gruppen, form):
    wert = sum(len(g) * w for g, w in zip(gruppen, form, strict=True))
    return (wert > 0) - (wert < 0)


def schluessel(gruppen, formen):
    return tuple(signatur(gruppen, f) for f in formen)


def suchen(beispiele):
    # Umgekehrtes Vorzeichen liefert dieselbe Trennung. Erste Nichtnull positiv.
    vorrat = [f for f in product((-1, 0, 1), repeat=4)
              if next((x for x in f if x), 0) == 1]
    daten = [(szene('🍬', x), y) for x, y in beispiele]
    for breite in range(1, 5):
        modelle = []
        for formen in combinations(vorrat, breite):
            tabelle = {}
            for gruppen, name in daten:
                key = schluessel(gruppen, formen)
                if key in tabelle and tabelle[key] != name:
                    break
                tabelle[key] = name
            else:
                modelle.append((formen, tabelle))
        if modelle:
            return modelle
    raise ValueError('Keine passende Auswahl gefunden')


def vorhersage(gruppen, modelle):
    stimmen = {t.get(schluessel(gruppen, f), '?') for f, t in modelle}
    return stimmen.pop() if len(stimmen) == 1 else '?'


start = [
    ((3, 0, 2, 1), 'umlegen'),
    ((3, 0, 2, 0), 'wegnehmen'),
    ((3, 0, 4, 0), 'hinzufügen'),
]
spiegel = [((0, 3, 1, 2), 'umlegen')]
weitere = [
    ((0, 3, 0, 2), 'wegnehmen'), ((0, 3, 0, 4), 'hinzufügen'),
    ((1, 2, 1, 2), 'gleich'), ((2, 1, 2, 1), 'gleich'),
    ((2, 1, 1, 3), 'gemischt'), ((1, 2, 3, 1), 'gemischt'),
    ((2, 1, 0, 2), 'gemischt'), ((1, 2, 2, 0), 'gemischt'),
    ((2, 1, 1, 0), 'wegnehmen'), ((1, 0, 2, 1), 'hinzufügen'),
]


# Nach Sichtung der ersten Läufe aus kleinen Szenen (0 bis 3) ausgewählt.
kontrast = [((3, 0, 1, 1), 'gemischt'), ((0, 1, 1, 0), 'umlegen')]


# Nur zur Auswertung. Die Suche erhält weder diese Funktion noch Prüffälle.
def soll(a, b, c, d):
    if (a, b) == (c, d):
        return 'gleich'
    if a + b == c + d:
        return 'umlegen'
    if c <= a and d <= b:
        return 'wegnehmen'
    if c >= a and d >= b:
        return 'hinzufügen'
    return 'gemischt'


def messen(modelle, faelle, symbol):
    zaehler = Counter()
    for x in faelle:
        antwort = vorhersage(szene(symbol, x), modelle)
        richtig = soll(*x)
        zaehler['offen' if antwort == '?' else
                'richtig' if antwort == richtig else 'falsch'] += 1
    print(sum(zaehler.values()), 'Fälle:',
          zaehler['richtig'], 'richtig,', zaehler['falsch'], 'falsch,',
          zaehler['offen'], 'offen')


def pruefen():
    alle = start + spiegel + weitere + kontrast
    bekannt = {x for x, _ in alle}
    for titel, daten in [('Start', start), ('Spiegel', start + spiegel),
                         ('Erweitert', start + spiegel + weitere), ('Kontrast', alle)]:
        modelle = suchen(daten)
        print(titel, '· Beispiele', len(daten), '· passende Minimalsätze', len(modelle),
              '· Vergleiche je Satz', len(modelle[0][0]))
        if len(modelle) == 1:
            print('Gewichte', modelle[0][0])
        for x in [(0, 2, 1, 1), (2, 2, 2, 2), (3, 0, 2, 1)]:
            print(x, vorhersage(szene('🔩', x), modelle))
        messen(modelle, (x for x in product(range(7), repeat=4) if x not in bekannt), '🍎')
    print('Größere Mengen · mindestens eine Gruppe über sechs')
    messen(modelle, (x for x in product(range(11), repeat=4) if max(x) > 6), '🔩')


if __name__ == '__main__':
    pruefen()
# GroTest · GroTeck · GT-BIO-QUER-07 · 26.12.2026

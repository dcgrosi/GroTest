26.12.2026 · GT-BIO-QUER-08 · GroTeck · GroTest

# Drei Punkte. Einer wandert nach rechts. Was sieht das Programm?

Dennis C. Großer · Lernidee und Bonbonbeispiel  
ChatGPT · Bildauswertung, Versuchsaufbau und Messung

| Vorher | Nachher |
|---|---|
| ![Drei bunte Punkte links](bunt-vor.png) | ![Zwei links und einer rechts](bunt-nach.png) |
| ![Drei rote Punkte links](rot-vor.png) | ![Zwei rote links und einer rechts](rot-nach.png) |

**Oben erkennt das Programm das Umlegen. Unten meldet es fälschlich „hinzufügen“.** Die drei roten Punkte berühren sich. Das Programm zählt anfangs nur eine zusammenhängende Fläche. Danach sieht es zwei Flächen. Aus seiner Sicht kam eine dazu.

## Wie die Bilder zur Antwort führen

Die Testbilder sind künstlich erzeugte PNGs mit Kreisen, Quadraten oder Rauten auf hellem Grund. Die Zählfunktion erhält nur Bilddaten. Sie trennt dunkle Pixel vom Hintergrund und zählt zusammenhängende Flächen ab 16 Pixeln. Die Mitte des umschließenden Rechtecks entscheidet über links und rechts. Die zweite Variante trennt vor dem Zählen zusätzlich nach stärkstem Farbkanal.

[Die Suche aus Runde 07](../GT-BIO-QUER-07/README.md) wählt anhand der bisherigen 16 Beispiele die Vergleiche aus. Sie bekommt anschließend die vier ermittelten Anzahlen als Punktgruppen. Die Bildverarbeitung ist von Hand programmiert. Das Programm lernt weder die Tischmitte noch die Bedeutung eines Gegenstands aus Fotos.

## Messung

Pro Bedingung 609 Bildpaare. Jede Gruppe enthält null bis vier Formen. Von 625 möglichen Kombinationen entfallen die 16 Lehrbeispiele. Beide Verfahren sehen dieselben Dateien. Die Bedingungen wiederholen dieselben Mengenaufgaben mit anderer Darstellung. In den Kontaktreihen berühren sich benachbarte Formen innerhalb jeder Gruppe, sofern mehrere vorhanden sind.

| Bedingung | Nur Flächen korrekt gezählt | Mit Farbtrennung korrekt gezählt | Mit Farbtrennung Beziehung richtig |
|---|---:|---:|---:|
| Abstand | 609 | 609 | 609 |
| Abstand und 60 Störpixel pro Bild | 609 | 609 | 609 |
| Kontakt, wechselnde Farben | 15 | 609 | 609 |
| Kontakt, gleiche Farbe | 15 | 15 | 236 |

Für eine korrekte Zählung müssen alle vier Anzahlen stimmen. Bei einfarbigem Kontakt waren **221 Bezeichnungen trotz falscher Zählung richtig**. Wer nur das letzte Wort prüft, übersieht diese Fehler. Alle 15 korrekt gezählten Fälle dieser Reihe hatten höchstens ein Objekt je Gruppe.

Die Ergebnisse gelten für diese Testbilder. Ein mehrfarbiger Gegenstand könnte als mehrere Flächen erscheinen. Schatten und unruhige Hintergründe wurden nicht geprüft. Als nächstes lässt sich prüfen, ob die Kontur hilft und wann ein einziges langes Rechteck und zwei bündig aneinanderliegende Quadrate im Bild ununterscheidbar sind.

## Selbst ausprobieren

Das Repository mit beiden benachbarten Ordnern 07 und 08 herunterladen. Im Ordner 08 mit Python 3.12 in einer eigenen Umgebung ausführen.

```sh
python3 -m pip install -r requirements.txt
python3 sehen.py bunt-vor.png bunt-nach.png
python3 sehen.py bunt-vor.png bunt-nach.png --ohne-farbe
python3 sehen.py rot-vor.png rot-nach.png
python3 pruefen.py
```

Eigene Bilder können die beiden Dateinamen ersetzen. Am besten mit einfarbigen, getrennten Formen auf weißem Grund beginnen. Die Bildmitte trennt die Seiten. Die Auswertung läuft lokal.

[Bildauswertung](sehen.py) · [Testbilder und Prüfung](pruefen.py) · [Messwerte beider Verfahren](ergebnis.txt) · [Startzettel](../README.md)

GroTest · GroTeck · GT-BIO-QUER-08 · 26.12.2026

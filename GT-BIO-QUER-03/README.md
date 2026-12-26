26.12.2026 · GT-BIO-QUER-03 · ChatGPT · GroTeck · GroTest

# Wann findet die Suche das richtige Fachpaar?

Dennis C. Großer · Fragestellung und Fachregister aus GroTeck. ChatGPT · Umsetzung, Auswertung und Wiederholung.

**Bei zwei ausgeschriebenen Fachnamen reichte die Titelsuche für 351 von 351 richtigen Ersttreffern.** Fehlte ein Fachname, war im Vergleich die Volltextsuche stärker. Eine nachträglich entwickelte Auswahlregel kombinierte diese Verfahren. Sie fand insgesamt 46 zusätzliche Registerzeilen auf Platz eins gegenüber der Volltextsuche. Bei Fragen ohne Fachnamen blieb die Trefferzahl bei 90 von 351.

[Zum Startzettel](../README.md) · [Fachlicher Ursprung im Wissenschaftskreuznetz](https://github.com/dcgrosi/GroTeckMathe/blob/ae4e69afdbc9d56329cd45dd5215933a9cfc32b2/Wissenschaftsraetsel.md)

## Messung

Jedes der 351 Fachpaare wurde viermal abgefragt. Für jede Frage gab es genau eine vorgegebene Zielzeile. Ein Treffer bedeutet, dass die Suche diese Zeile findet. Die Richtigkeit der dortigen fachlichen Aussage wurde nicht bewertet.

| Verfahren | Platz 1 | Unter den ersten 3 |
|---|---:|---:|
| A · Volltext | 731 | 792 |
| B · Volltext mit Fachbonus | 767 | 840 |
| C · Nur Titel | 404 | 434 |
| D · Nachträgliche Auswahl | 777 | 838 |

A, B und C standen vor der Messung fest. B gewann gegenüber A 45 Ersttreffer und verlor neun. Netto sind das 36 zusätzliche Treffer oder 2,56 Prozentpunkte. D wurde nach Sichtung dieser Fehler entwickelt. Der Zuwachs von 3,28 Prozentpunkten bei D ist explorativ. Für eine Auswahl aus drei Vorschlägen lag B knapp vor D.

### Richtige Ersttreffer je 351 Fragen

| Fachnamen in der Frage | A | B | C | D |
|---|---:|---:|---:|---:|
| Beide | 305 | 350 | 351 | 351 |
| Nur der erste | 178 | 174 | 29 | 178 |
| Nur der zweite | 158 | 153 | 23 | 158 |
| Keiner | 90 | 90 | 1 | 90 |

**Beispiel.** „Was verbindet Biologie mit Kognitionswissenschaft?“ Die Zielzeile 116 zu neuronaler Rückmeldung und Gedächtnismodellen stieg von Rang 48 bei A auf Rang 1 bei B. Die Umschreibung „lebende Systeme“ mit „Gedächtnis und Wahrnehmung“ landete bei A und B auf Rang 345. Eine fachlich plausible Umschreibung kann mehrere Zeilen meinen.

## So funktioniert die Prüfung

- A nutzt TF-IDF mit L2-Normierung und Kosinusähnlichkeit auf den sichtbaren Einträgen. Auch A sieht Fachnamen und Bezüge. Bei Gleichstand gewinnt die niedrigere Registerzeile.
- B addiert pro vollständig erkanntem Fachnamen des Eintrags einen Punkt. Der Bonus kann den gesamten Ähnlichkeitswert überwiegen. Alle neun verlorenen Ersttreffer betrafen „Philosophie / Wissenschaftstheorie“. Der darin enthaltene kürzere Name „Wissenschaftstheorie“ wurde doppelt gewertet und begünstigte Zeile 289.
- C berechnet die Ähnlichkeit nur anhand der Titel.
- D wertet längere Namen zuerst und zählt überlappende Treffer nur einmal. Bei zwei getrennten Namensfunden wählt D die Titelsuche, sonst den Volltext. In der umgestellten Frage „Welchen Bezug gibt es zwischen Y und X?“ fand A 734 und D 780 richtige Ersttreffer. Dieselben Paare und Umschreibungen wurden wiederverwendet.

## Selbst nachrechnen

In diesem Unterordner mit Python 3.12.16 und einer eigenen Python-Umgebung ausführen. Nach Installation der Pakete funktioniert die Prüfung offline.

```sh
python -m pip install -r requirements.txt
python pruefen.py
```

Der Prüfer berechnet die Rangfolgen vor dem Einlesen der Sollwerte. Er meldet Abweichungen und beendet sich dann mit Fehlerstatus.

- [fragen.json](fragen.json) enthält die 27 Fachnamen, ihre festen Umschreibungen und das Wörterbuch für die Fragen.
- [merkmale.tsv](merkmale.tsv) enthält Zeilennummern, zwei ab null gezählte Fachindizes und die beim Volltextabruf verwendeten Wortkennungen. Gleiche Wörter erhalten gleiche Kennungen in alphabetischer Reihenfolge. Die Originaltexte und internen Ablagepfade bleiben im privaten Archiv. Die Merkmale erlauben die Wiederholung der Rangberechnung. Für eine unabhängige Prüfung der Textextraktion wäre das Originalregister nötig.
- [soll.csv](soll.csv) speichert für A, B und C den Rang der Zielzeile, für D und die umgestellten Fragen die jeweils zuerst gefundene Zeilennummer.
- [pruefen.py](pruefen.py) prüft alle 1.404 Fälle und die Gesamtzahlen für die ersten drei Plätze. [SHA256SUMS](SHA256SUMS) enthält die Prüfsummen der Rechendateien.

## Grenzen und Wiederholung

Die Originalausführung ergab im Median über sieben Läufe pro 1.404 Fragen 35,43 ms für A, 86,07 ms für B und 13,69 ms für C. In der lokalen Wiederholung waren es 31,95, 74,75 und 11,84 ms. Beide privaten Ergebnistabellen stimmten bytegenau überein. Die öffentliche Prüffassung vergleicht Ränge, keine Laufzeiten. Die Wiederholung erfolgte in derselben Umgebung.

Die festen Schablonen hängen über die Fachpaare zusammen. Der Versuch misst Quellenabruf auf diesem Register. Aussagen über Sprachmodelle, DenKi, menschliches Lernen, Energiebedarf oder Tokenkosten bleiben offen. Eine nächste Prüfung braucht unabhängige, frei formulierte Fragen und vorab festgelegte zulässige Antworten.

26.12.2026 · Lokal wiederholt und geprüft · ChatGPT · GroTeck · GroTest

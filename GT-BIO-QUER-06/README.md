26.12.2026 · GT-BIO-QUER-06 · GroTeck · GroTest

# Was bleibt, wenn ich ein Bonbon verschiebe?

Dennis C. Großer · Lernidee und Beispiele aus dem 4. und 21. November 2026  
ChatGPT · technische Umsetzung und Prüfung

**Drei Bonbons liegen links auf dem Tisch.** Schiebe eins nach rechts. Links liegen jetzt zwei. Nimm stattdessen eins vom Tisch. Wieder liegen links zwei. Woran erkennst du den Unterschied?

| Versuch | Links | Rechts | Auf dem Tisch |
|---|---|---|---|
| Anfang | 🍬🍬🍬 | – | 3 |
| Umlegen | 🍬🍬 | 🍬 | 2 + 1 = 3 |
| Wegnehmen | 🍬🍬 | – | 2 + 0 = 2 |

Wer nur links zählt, kann beide Fälle verwechseln. Die zweite Gruppe und die Gesamtmenge machen den Unterschied sichtbar.

## Selbst probieren

[zeigen.html](zeigen.html) über die Download-Schaltfläche herunterladen und im Browser öffnen. Die Datei funktioniert offline. Wechsle zu Schrauben und wiederhole beide Versuche. Probiere danach eine andere Startmenge. Unter „Wie kommt die Antwort zustande?“ steht das Ergebnis der automatischen Prüfung.

## Was prüft das Programm?

Ausgangspunkt ist Dennis’ Idee, durch Zeigen und Vergleichen Beziehungen zu lernen. Beim früheren Quellenabruf hing der Treffer unter anderem am Wort Bonbons. Hier lautet die engere Frage, ob drei beschriftete Beispiele ausreichen, um Mengenänderungen bei anderen Symbolen zuzuordnen.

Die Eingabe enthält zwei Gruppen vor und nach der Handlung. Das Programm zählt Symbole. Für links, rechts und insgesamt ermittelt es jeweils weniger, gleich oder mehr. Es speichert diese drei Merkmale für jedes Bonbonbeispiel zusammen mit dem Namen der Handlung. Beim Vergleich erhält es nur die beiden Zustände. Fehlt das Muster, meldet es „Kein passendes Beispiel“.

## Prüfstand vom 26. Dezember 2026

**30 von 30 festgelegten Fällen bestanden** im JavaScript-Lauf mit Node.js 24. Für Äpfel, Schrauben und Punkte jeweils sieben Zuordnungen und drei Gegenproben. Darunter sind die Aufteilungen von sechs in drei plus drei und vier plus zwei. Unveränderte Gruppen, eine gemischte Änderung und Umlegen in Gegenrichtung bleiben ohne Zuordnung. Letzteres zeigt die Grenze der drei Beispiele.

Die 72 Kombinationen aus vier Symbolen, sechs Startmengen und drei Tasten lieferten mit nachgebildeten Bedienelementen die erwarteten Gruppen, Summen und Bezeichnungen. Die Darstellung auf einem Handy ist noch ungeprüft.

Die Merkmale sind vorgegeben. Die Probe belegt weder Bilderkennung noch selbstständige Entdeckung der Merkmale oder menschliches Lernen. Die Fälle wurden bei der Entwicklung festgelegt. Die Ergebnisse sind mit Trefferquoten einer Textsuche nicht direkt vergleichbar.

**Nächste Gegenprobe** – Kann das Verfahren die Gegenrichtung aus einem zusätzlichen Beispiel übernehmen, ohne die bisherigen Antworten zu verlieren?

[Zurück zum Startzettel](../README.md) · [Frühere Prüfung zum Quellenabruf](../GT-BIO-QUER-03/README.md)

GroTest · GroTeck · GT-BIO-QUER-06 · 26.12.2026

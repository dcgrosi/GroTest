26.12.2026 · GT-BIO-QUER-07 · GroTeck · GroTest

# Welche Vergleiche findet das Programm selbst?

Dennis C. Großer · Lernidee und Bonbonbeispiel  
ChatGPT · Versuchsaufbau, Programmierung und Auswertung

**Zeig die Gegenrichtung.** In [Runde 06](../GT-BIO-QUER-06/README.md) blieb das Verschieben von rechts nach links offen. Hier bekommt das Programm zuerst drei Beispiele mit Bonbons. Dann kommt ein viertes hinzu. Aus drei rechts werden eins links und zwei rechts.

| Vorher | Nachher | Nach 4 Beispielen | Nach 16 |
|---|---|---|---|
| – / 🔩🔩 | 🔩 / 🔩 | umlegen | umlegen |
| 🔩🔩 / 🔩🔩 | 🔩🔩 / 🔩🔩 | umlegen | gleich |
| 🔩🔩🔩 / – | 🔩🔩 / 🔩 | umlegen | umlegen |

Der Schrägstrich trennt links und rechts. Nach vier Beispielen hat das Programm einen passenden Vergleich gefunden. Es vergleicht die Gesamtzahl vorher und nachher. Dabei übersieht es, ob überhaupt etwas den Platz gewechselt hat.

## Was wurde vorgegeben?

Die Eingabe besteht aus vier Symbolgruppen. Ihre Größen stehen für links und rechts vorher, dann links und rechts nachher. Das Programm kann zählen, Größen addieren, abziehen oder auslassen und das Vorzeichen prüfen. Daraus bildet es 40 verschiedene Vergleiche, wenn man umgekehrte Vorzeichen nur einmal zählt.

Die Suche probiert zuerst einzelne Vergleiche, dann Paare und bei Bedarf größere Gruppen. Sie behält alle kleinsten Kombinationen, die den beschrifteten Beispielen widerspruchsfrei einen Namen zuordnen. Bei Uneinigkeit oder unbekannten Mustern bleibt die Antwort offen. Jede Stufe berechnet die Auswahl aus allen bis dahin vorgeführten Beispielen neu.

## Was kam heraus?

Je Stufe dieselben 2.385 Apfelaufgaben mit 0 bis 6 je Gruppe, ohne sämtliche 16 Lehrbeispiele. Die ersten beiden Stufen kennen nur drei Namen. Ab Stufe drei kommen „gleich“ und „gemischt“ hinzu. Die Tabelle zeigt deshalb auch den Effekt des erweiterten Wortschatzes.

| Beispiele | Kleinste passende Kombinationen | Richtig | Falsch | Offen |
|---:|---:|---:|---:|---:|
| 3 | 3 | 831 | 400 | 1.154 |
| 4 | 1 | 1.643 | 742 | 0 |
| 14 | 12 | 176 | 0 | 2.209 |
| 16 | 1 | 2.385 | 0 | 0 |

Nach Sichtung der ersten Läufe wurden gezielt zwei kleine Gegenbeispiele ausgewählt, an denen konkurrierende Erklärungen scheiterten. Einmal werden aus drei links je eins links und rechts. Einmal wechselt das einzige Bonbon von rechts nach links. Die Tabelle wurde anschließend mit einheitlichem Ausschluss aller 16 Beispiele neu berechnet.

**Übrig blieben die Änderungen rechts, links und insgesamt.** Genau diese drei Vergleiche hatte Runde 06 von Hand vorgegeben. Die neue Suche wählte sie selbst aus dem festgelegten Vorrat aus.

Im anschließenden Test mit Schrauben stimmten **12.240 von 12.240** Antworten mit der Sollregel überein. Alle vier Gruppengrößen lagen zwischen 0 und 10, mindestens eine über 6. Eine zweite Berechnung mit Punkten prüfte denselben Bereich einschließlich kleiner Mengen und Lehrbeispiele. Sie zählt nicht als zusätzliche Stichprobe.

## Grenzen

Die Namen beschreiben sichtbare Nettoänderungen. Bei unveränderten Mengen könnte jemand Dinge ausgetauscht haben. Gegenläufige Änderungen mit ungleichen Beträgen heißen „gemischt“. Das Programm liest getrennte Symbolgruppen, keine Fotos. Andere Symbole ändern die Zählung nicht. Die künstlichen Fälle prüfen die Umsetzung einer definierten Aufgabe. Offen bleibt, ob ein System selbst die Gruppen, das Zählen und die passenden Rechenoperationen aus Bildern ableiten kann.

## Nachprüfen

Mit Python ab 3.10 im Ordner ausführen, ohne Zusatzpakete.

```sh
python3 lernen.py
python3 gegenprobe.py
```

[Programm und Beispiele](lernen.py) · [Messausgabe](ergebnis.txt) · [Zweite Berechnung](gegenprobe.py) · [Zurück zum Startzettel](../README.md)

GroTest · GroTeck · GT-BIO-QUER-07 · 26.12.2026

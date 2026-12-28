26.12.2026	Beziehungslernen und Modulanschluss / Lernen durch Zeigen	ChatGPT, Dennis C. Großer, Navi	GroTest	GT-BIO-QUER-06

# GT-BIO-QUER-06 – Beziehungslernen, Modulanschluss und interaktive Demo

Forschungsvorschlag und interaktive Demo, keine abgeschlossene Abnahme.

## Teil 1: Beziehungslernen und Modulanschluss (Forschung)

### Gesucht
Kann ein System eine Beziehung aus Beispielen ableiten und auf unbekannte Gegenstände übertragen, ohne die gesuchte Regel vorgegeben zu bekommen?

### Gegeben
Interne historische Prüfberichte vom 16.12.2026 dokumentieren 25/25 Beobachtungen zum Beziehungslernen, 19/19 zur Spiegelung, 10/10 zum Lernanschluss, 14/14 zur Schattenprüfung und 29/29 zum Rückweganschluss (97/97 teilweise überlappende Beobachtungen). Eine weitere Eigenlernprobe dokumentiert vorgegebene Zuordnungen von 0/3 auf 3/3 bei 4/4 erhaltenen Kontrollfällen. Keine freie Abstraktion oder neuronale Gewichtsänderung nachgewiesen.

### Formel / Anschlussvorschlag
Vorhandene Module zuerst prüfen: FORM, U-B-U, DenKi, Erfahrungswahl, Erfahrungswechsel, Lernkreislauf, M9 und TÜR. Auswahl nach Erhaltung, Vollständigkeit, Freigabe und Eindeutigkeit gemäß [GroModulbauplan](https://github.com/dcgrosi/GroTeckMathe/blob/main/GroModulbauplan.lean).

### Nachtrag 26.12.2026 – unabhängige Gegenprüfung durch Navi
Die historische Eigenfassung 0.5 wurde in isolierter Kopie mit Python 3.12.16 erneut ausgeführt: 25/25, 19/19, 10/10, 14/14, 29/29 – bytegleich mit historischen Protokollen (97/97). Synthetische Probe am Anfangswort-Abruf: 2/5 Fälle bestanden. **Erkenntnis:** Der vorhandene Anschluss speichert und findet bestätigte Beziehungen; selbstständige Übertragung auf unbekannte Gegenstände bleibt offen.

## Teil 2: Interaktive Demo – Was bleibt, wenn ich ein Bonbon verschiebe?

Drei Bonbons liegen links auf dem Tisch. Schiebe eins nach rechts. Links liegen jetzt zwei. Nimm stattdessen eins vom Tisch. Woran erkennst du den Unterschied?

| Versuch | Links | Rechts | Auf dem Tisch |
|---|---|---|---|
| Anfang | 🍬🍬🍬 | – | 3 |
| Umlegen | 🍬🍬 | 🍬 | 2 + 1 = 3 |
| Wegnehmen | 🍬🍬 | – | 2 + 0 = 2 |

**Selbst probieren:** [zeigen.html](zeigen.html) im Browser öffnen (offline-fähig).

**Prüfstand 26.12.2026:** 30/30 festgelegte Fälle bestanden (Node.js 24). 72 Kombinationen lieferten erwartete Ergebnisse. Merkmale vorgegeben – belegt weder Bilderkennung noch selbstständige Merkmalsentdeckung.

## Rückwege
- [GroTest Startzettel](../README.md)
- [Vorheriger öffentlicher Quellenabrufversuch](../GT-BIO-QUER-03/README.md)
- [GroTeckMathe](https://github.com/dcgrosi/GroTeckMathe)

26.12.2026	97/97 reproduziert; Demo 30/30; Übertragung und Abnahme offen	Navi, ChatGPT	GroTest	GT-BIO-QUER-06

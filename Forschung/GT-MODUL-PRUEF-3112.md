# Wie weit komme ich mit Reden? – Modularer Softwareprüfer: öffentliche Testausgabe und Prüfgrenzen

Forschungsbericht GT-MODUL-PRUEF-3112 (Entwurf zur Freigabe)
31. Dezember 2026

Forschungsimpuls und Auftraggeber: Dennis Christian Großer, ORCID 0009-0001-0727-9505, GroTeck Hausmeisterservice / KiBi Spezial. Ausarbeitung, Umsetzung der Testausgabe, Gegenproben und Dokumentation mit ChatGPT-Unterstützung.

## Forschungsfrage und Gegenstand

Wie weit kommt ein Mensch mit natürlicher Gesprächsführung, wenn KI, vorhandene Programme und nachvollziehbare Übergaben zusammenwirken? Diese Fallbeobachtung untersucht die Ausgabe ausgewählter, vorher einzeln geprüfter Funktionsbausteine in einem öffentlichen Testordner und einen gemeinsamen lokalen Prüfer. Sie ergänzt den veröffentlichten fachübergreifenden Praxistest (DOI 10.5281/zenodo.25793452) und den modularen Arbeitsrahmen (DOI 10.5281/zenodo.25754389).

## Festgehaltener öffentlicher Stand

GitHub-Repository dcgrosi/GroTest, Commit 972f3f4b4dbdb78b9bd1d4a35483f7fbfa802603, Ordner Module.
40 Dateien: 39 im SHA-256-Manifest erfasste Dateien plus Manifest. Die 40 Dateien wurden nach der Veröffentlichung zurückgelesen. Der Selbstprüfer kontrolliert die Dateiliste und die Prüfsummen, prüft danach die festgelegten Öffentlichkeitsregeln und führt erst dann die 14 festen lokalen Testprogramme aus. Er lädt nichts nach, repariert oder veröffentlicht nicht automatisch. Das Manifest ist keine unabhängige kryptografische Beglaubigung.

## Dokumentierter Prüflauf

| Teilprüfung | Bestandene Prüfpunkte |
|---|---:|
| BeziehungsSuchkern | 20/20 |
| Werkstatt/Modul-Modul | 23/23 |
| GroCode/La-Ola | 30/30 |
| Prüfadapter | 33/33 |
| Winzling-Prüfanschluss | 10/10 |
| Lokale Poststelle | 16/16 |
| Zwei-Knoten-Kreislauf | 27/27 |
| Lokaler Loopback-Transport | 13/13 |
| Einzelmodule | 12/12 |
| Zwillingsübersetzung, Ausgangsprüfung | 45/45 |
| Spiegelansicht | 32/32 |
| Sprachwahl (Testdoppel) | 41/41 |
| Mischmodul Sprache/Formel/Code | 18/18 |
| Selbstprüfer-Negativproben | 5/5 |

Summe: 325 begrenzte Prüfpunkte einschließlich fünf Negativproben. Die 17 Python-Syntaxprüfungen im Originalprotokoll sind zusätzlich ausgewiesen und nicht nochmals addiert. Die Negativproben simulieren manipulierte, fehlende oder zusätzliche Dateien, Symlinks und Pfadflucht. In den dokumentierten Proben stoppt der Prüfer vor Start der fachlichen Tests. Die Proben erfolgten lokal mit synthetischen Testdaten, nicht auf einem kostenpflichtigen GitHub-Runner.

## Nachvollziehbarkeit und Grenzen

Die Ergebnisse beziehen sich auf die dokumentierten, begrenzten Modelle und den oben fixierten Quellstand. Sie sind weder 325 unabhängige mathematische Beweise noch ein vollständiges Sicherheitsgutachten. Kein produktiver Netzbetrieb, keine automatische Veröffentlichung, keine externe fachliche Begutachtung und keine allgemeine Lösung eines Millennium-Problems werden behauptet. Die historische Originalprüfung wird hier dokumentiert, nicht als heute erneut ausgeführter externer Prüflauf dargestellt. Menschliche Arbeitszeit, zusätzliche Handlungsfreiheit und tatsächliche Ersparnis müssen gesondert gemessen werden.

Dieses Arbeitspapier enthält ausschließlich öffentliche Forschungsnachweise und verweist auf die vorhandenen Quellen, statt Quellcode, Gewichte, private Daten oder Betriebsbelege zu kopieren. Eine eventuelle Lizenz des Berichts ändert keine Rechte an den verlinkten Programmen.

## Öffentliche Quellen

- Autorenprofil: https://orcid.org/0009-0001-0727-9505
- Projektübersicht: https://github.com/dcgrosi/dcgrosi/blob/main/Projekte.md
- Fixierte Testausgabe: https://github.com/dcgrosi/GroTest/tree/972f3f4b4dbdb78b9bd1d4a35483f7fbfa802603/Module
- Prüfprotokoll: https://github.com/dcgrosi/GroTest/blob/972f3f4b4dbdb78b9bd1d4a35483f7fbfa802603/Module/Pruefstand.md
- Selbstprüfer: https://github.com/dcgrosi/GroTest/blob/972f3f4b4dbdb78b9bd1d4a35483f7fbfa802603/Module/Selbstpruefer.py
- Manifest: https://github.com/dcgrosi/GroTest/blob/972f3f4b4dbdb78b9bd1d4a35483f7fbfa802603/Module/Pruefmanifest.json
- Ergänzter Praxisbericht: https://doi.org/10.5281/zenodo.25793452
- Grundbericht: https://doi.org/10.5281/zenodo.25754389

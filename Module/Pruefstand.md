# Prüfstand – öffentliche Testausgabe

31.12.2026 · [ORCID Dennis Christian Großer](https://orcid.org/0009-0001-0727-9505).

Die bereinigte Kopie wurde auf einer getrennten Testumgebung mit ausschließlich synthetischen Daten ausgeführt. Kein GitHub-Runner, kein Internetdienst, keine Kunden-/Kontodaten. Die folgenden Prüfläufe endeten erfolgreich.

| Lokale Prüfung | Ergebnis |
|---|---:|
| BeziehungsSuchkern | 20/20 |
| Werkstatt/Modul-Modul | 23/23 |
| GroCode/La-Ola | 30/30 (inkl. 32 Durchlass- und 64 Graphfälle) |
| Prüfadapter | 33/33 |
| Winzling-Prüfanschluss | 10/10 |
| Lokale Poststelle | 16/16 |
| Zwei-Knoten-Kreislauf | 27/27 |
| Lokaler Loopback-Transport | 13/13 |
| Einzelmodule (Datum, U-B-U, Fragen, Goldener Blitz) | 12/12 |
| Python-Quellsyntax | 17/17 |

184 Prüfpunkte in neun getrennten, begrenzten Funktionsproben, zusätzlich 17 Syntaxprüfungen. Nicht 184 fachlich unabhängige Beweise. Winzling verarbeitet nur synthetisches Futter im RAM, Gewichte nicht gespeichert. Kein Produktiv- oder vollständiger Sicherheitstest.

Wiederholung im Ordner `Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09`:

```sh
python3 GroDenKiBeziehungsSuchkern.py --test
python3 werkstatt.py
python3 pruefe09.py
python3 pruefadapter_probe.py
python3 winzling_pruefadapter_probe.py
python3 GroNetzHandyPoststelle09122026.py --test
python3 GroDenKiKreislauf09122026.py --test
python3 GroNetzLokalTransport09122026.py --test
```

[Zurück zur Modulübersicht](README.md).

## Ergänzung – Sprach- und Mischmodule

| Lokale JavaScript/Python-Probe | Ergebnis |
|---|---:|
| Zwillingsübersetzung, Ausgangsprüfung | 45/45 |
| Spiegelansicht | 32/32 |
| Automatische Sprachwahl (Testdoppel) | 41/41 |
| Mischmodul Sprache/Formel/Code | 18/18 |

136 weitere Prüfpunkte, zusammen 320 begrenzte Prüfpunkte in beiden Ausgaben. Keine tatsächliche Übersetzungsmodell- oder Gerätefreigabe, kein Versand, fremden Code nicht ausführen.

```sh
cd Modulwerkstatt/Anschlussprobe/Zwillingsuebersetzung
node test_zwillingsuebersetzung.mjs
node test_spiegelansicht.mjs
node test_sprachwahl.mjs
cd ../Mischmodul
python3 test_gemischte_nachricht.py
```

## Gemeinsamer Selbstprüfer

[Selbstpruefer.py](Selbstpruefer.py) · [Pruefmanifest.json](Pruefmanifest.json) · [Öffentlichkeitsprüfer](Oeffentlichkeitspruefer.py). Eine Dateiabweichung stoppt vor jedem Test. Die Signaturen sind keine externe Beglaubigung. Der Lauf ist bewusst lokal und manuell; nach einer begründeten Änderung muss der neue Stand separat geprüft und erneut abgeglichen werden.

Der Selbstprüfer wird selbst in fünf temporären Negativproben geprüft: manipulierte oder fehlende Datei, zusätzliche Datei, Symlink, Pfadflucht. In jeder Probe stoppt er vor Start der fachlichen Tests. Auf Plattformen ohne Symlink-Berechtigung meldet dieser Test eine Lücke, keine künstliche Freigabe. 320 fachliche/strukturelle Prüfpunkte plus 5 Selbstprüfer-Negativproben = 325 begrenzte Prüfpunkte bei vollständigem Lauf.

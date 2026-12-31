# GroTeck – Öffentliche Module

31.12.2026 · Dennis Christian Großer · [ORCID 0009-0001-0727-9505](https://orcid.org/0009-0001-0727-9505) · [GroTeck Hausmeisterservice](https://groteck.de/) / KiBi Spezial.

**Gesucht:** nachvollziehbare, einzeln kombinierbare Funktionsbausteine. **Gegeben:** vorhandene GroTeck-Originalmodule, bereinigte öffentliche Testkopien, ausschließlich synthetische Gegenproben. Kein vollständiges Produkt, keine automatische Freigabe und keine private Datenbasis. Weitere Module werden erst nach Prüfung ergänzt.

## Bausteine

- [Modulregister](Modulwerkstatt/Modulregister.md) – Funktionen und Rückwege.
- [Zusammengehörige Testmodule](Modulwerkstatt/Quellmodule/GroDenKiModulwerkstatt09) – GroCode, Modulwahl, Suchwahl, Suchkern, La-Ola, Modul-Modul, Winzling, Prüfanschluss, Poststelle und lokale Knoten.
- [Zwillingsübersetzung, automatische Sprachwahl und Spiegelansicht](Modulwerkstatt/Anschlussprobe/Zwillingsuebersetzung) – lokal strukturierte Sprachprüfung, keine Versandfunktion.
- [Mischmodul](Modulwerkstatt/Anschlussprobe/Mischmodul) – Sprache, Formeln und Code statisch unterscheiden, Original erhalten.
- [Einzelmodule](Einzelmodule) – Goldener Blitz, U-B-U-Lernvorschlag, Datumsleser, Auftragsfragen.
- [Prüfmodul](Modulwerkstatt/Pruefmodul.txt) · [Postmodul](Modulwerkstatt/Postmodul.txt) – bereinigte, manuelle Arbeitsbeschreibungen.
- [Prüfstand](Pruefstand.md) · [Urheberschaft](../URHEBERSCHAFT.md) · [Forschungs-ID](../FORSCHUNGS-ID.md).

## Gesamten Ordner selbst prüfen

```sh
python3 Selbstpruefer.py
```

Der manuell gestartete Prüfer überprüft Datei-Liste und SHA-256, dann die Öffentlichkeitsregeln und erst danach 14 feste lokale Testprogramme einschließlich eigener Negativproben. Er stoppt bei Abweichung, fehlendem Node.js oder Fehler; er lädt nichts nach, ändert keine Dateien und startet keine GitHub-Actions. Prüfsummen gelten gegenüber dem vertrauenswürdigen GitHub-Stand, nicht als unabhängige Signatur. Keine automatische Reparatur oder Veröffentlichung.

## Benutzung

Python 3.10+ und Node.js für die Sprach-/Mischmodule; keine Zusatzpakete für diese isolierte Testausgabe. In einem eigenen Testordner ohne persönliche Futter-, Konto- oder Kundendaten ausprobieren. Der Winzling-Kern enthält weder persönliche Texte noch gespeicherte Gewichte. Die Knotenproben verwenden temporäre SQLite-Dateien; der HTTP-Transport bindet ausschließlich an 127.0.0.1, **keine produktive Authentifizierung oder Freigabe ins Internet**. Die feste Testwurzel DENNIS ist keine Sicherheitsauthentifizierung. Der Goldene Blitz braucht einen ausdrücklich gewählten Testjournalpfad. Der separate historische GroCode-Übersetzer ist kein Sandbox-Sicherheitsdienst: nur eigene geprüfte Programme ausführen. Das Mischmodul übersetzt/prüft statisch und führt eingegangenen Code nicht aus.

## Herkunft und Rechte

GroTeck-Entwicklung von Dennis Christian Großer mit den in den Quellen genannten KI-Beiträgen; Originale und Urheberschaft bleiben erhalten. Ausgewählte Funktionsquellen öffentlich zur Einsicht bereitgestellt; keine pauschale Lizenz für alle Quellcodes beansprucht oder hinzugefügt. Externe Rechte und Freigaben gelten je Baustein. Originale bleiben unverändert in ihrer getrennten Ablage. Keine internen Links, Originalarchive, persönlichen Testdaten, gespeicherten Zustände oder frühere Git-Historie übernommen.

[Zurück zu GroTest](../README.md) · [Öffentliches Forschungsprofil](https://github.com/dcgrosi)

31.12.2026 · GroTeck Hausmeisterservice / KiBi Spezial · öffentliche Testausgabe · Dennis Christian Großer.

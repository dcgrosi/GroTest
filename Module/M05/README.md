# GroTest · M05 · Restklassen mit Rückweg

Dennis Christian Großer · GroTeck · 01.01.2027 · Ausarbeitung und Tests mit KI

## Was erhalten bleibt

Für natürliche Zahlen r sind diese beiden Bedingungen gleichwertig.

- r ist ungerade und erfüllt zusätzlich r ≡ 1 (mod 3) oder 9 teilt r, wobei die Ungeradheit für beide Alternativen gilt.
- r ≡ 1 (mod 6) oder r ≡ 9 (mod 18).

Alle beteiligten Moduln teilen 18. Darum genügt ein Umlauf von 0 bis 17. Beide Seiten liefern genau 1, 7, 9, 13. Durch Addition von 18 bleibt jede Bedingung erhalten. Bei r = 3 scheitern beide Seiten trotz Ungeradheit. Die Zusatzbedingung muss separat belegt werden. Keine Rangvorhersage und kein BSD-Beweis.

## Bedienung

Im Repository mit Python ab 3.9 `python3 Module/M05/pruefen.py` starten. Einmaliger lokaler Lauf ohne Netzwerk. Der Prüfer liest ausschließlich eine Liste von Zahlen aus vorschlag.json. Er vergleicht beide Rechenwege und verlangt die vollständige Menge ohne Doppelungen. Erst dann entsteht geprueft.json. Vor jedem Lauf wird eine alte Ausgabe entfernt. Nur bei Exitcode 0 die neu erzeugte Ausgabe verwenden. Die Übernahme entscheidet Dennis.

Im Erstlauf wurden alle 18 Klassen verglichen und acht absichtlich falsche Eingaben abgewiesen. Ein zusätzlicher Versuch mit der 3 in der Eingabedatei stoppte die Ausgabe. Die Prüfung deckt ausschließlich diese Regel ab. Sie prüft weder Lean-Code noch beliebige Software.

## Herkunft und Rückweg

- [GroTeckMathe M05](https://github.com/dcgrosi/GroTeckMathe/blob/35952427a7b86874864812785838e5349aa713a4/GroTeckRaetsel/M05/README.md) · Dennis Christian Großer
- [Mathematischer Anlass](https://github.com/umpolungfish/MillenniumAnkh/blob/fd2e059dbfa53cd732b68b2c23670535010a1af9/Primitives/BSD_2adic.lean) · MillenniumAnkh, umpolungfish, Lando⊗⊙perator laut README · bsd_rank_3adic und bsd_touchard
- Eigene Python-Umsetzung der bedingten Restklassenrechnung ohne Übernahme von Fremdcode. [Zurück zum Baukasten](../README.md)

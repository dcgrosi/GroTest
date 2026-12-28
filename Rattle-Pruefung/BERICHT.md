# Prüfbericht: GroCode-Rechenkern unter Rattle/AnTT

Datum: 24.12.2026 (zweiter Prüfbereich, nach GroCode-Browserprobe)
Geprüft mit: Rattle + AnTT (anthropics/rattle, Forschungs-Vorschau vom 17.12.2026) und Lean 4.37.1
Orte: [antt/grocode/](antt/grocode), [lean/](lean), [rattle/grocode/](rattle/grocode), [probe/](probe)

## Worum es geht

Rattle ist eine neue Programmiersprache von Anthropic: Rust-ähnlich, aber der
Compiler nimmt erst Code an, wenn ein Beweis-Assistent (AnTT) die Verträge
(`requires`/`ensures`) der Funktionen geprüft hat — bis hinunter in die Bytes
des Maschinencodes. Sie ist für eine Zeit gebaut, in der KI den meisten Code
schreibt.

Hier wird geprüft, wie weit Rattle mit dem eigenen Code kommt: mit dem
Rechenkern von **GroCode**, der deutschsprachigen Programmiersprache
(siehe [GroTeckMathe/GroCode](https://github.com/dcgrosi/GroTeckMathe)).
Der Kern ist die Auswertung der Zahlenausdrücke — `zahl, plus, minus, mal,
durch, minusvorzeichen` aus `Läufer.wert`/`Läufer.rechne` im
Original-Interpreter.

## Ergebnis in einem Satz

Der GroCode-Rechenkern ist jetzt **maschinengeprüft** (in Lean, 11 Sätze, 0
Fehler) und als Rattle-Bauplan samt AnTT-Modell vorbereitet; der
Rattle-Compiler selbst ließ sich in der Prüfumgebung nicht bauen — zu wenig
Speicher.

## Was maschinengeprüft ist (Lean, [lean/GroCode-Rechenkern.lean](lean/GroCode-Rechenkern.lean))

`lean GroCode-Rechenkern.lean` endet mit Rückkehrwert 0 und ohne Meldung —
jeder Satz ist vom Beweis-Prüfer von Lean akzeptiert:

| Satz | Aussage |
|---|---|
| `probe_2_plus_3` | `DRUCKE 2+3.` ergibt 5 (die Browserprobe vom 24.12.2026) |
| `probe_punkt_vor_strich` | `2+3*4` ergibt 14, nicht 20 |
| `plus_vertauschbar` | a + b = b + a, für alle Satzteile |
| `mal_vertauschbar` | a * b = b * a |
| `plus_klammern` | (a + b) + c = a + (b + c) |
| `mal_klammern` | (a * b) * c = a * (b * c) |
| `mal_verteilt` | a * (b + c) = a * b + a * c |
| `vorz_clippt` | Grenze: im Modell gibt `0 - 5` = 0 (GroCode selbst: -5) |
| `durch_null_modell` | Grenze: im Modell teilt x durch 0 zu 0 (GroCode selbst: Abbruch) |

Dazu die Laufproben mit dem unveränderten Original-Interpreter
([probe/](probe)): `GroProbe.gro` gibt 5, 14, „antworte selbst", 5! = 120 und
endet mit dem Siegel; `GroFehler-Null.gro` bricht mit „FEHLER: Zeile 2:
Teilen durch 0 geht nicht." ab. Modell und Original stimmen überall überein,
wo das Modell etwas sagt.

## Was mit Rattle daraus geworden ist

- [antt/grocode/](antt/grocode) — derselbe Kern als AnTT-Modell (Satzbaum
  `GroA`, Auswertung `wert`, dieselben Sätze). **Noch nicht von AnTT geprüft**
  (siehe Grenzen), aber 1:1 das, was Rattle-Verträge anbinden würden.
- [rattle/grocode/](rattle/grocode) — Bauplan der Rattle-Fassung
  (`src/lib.rt` mit `ensures`-Verträgen im Stil des Rattle-Beispiels
  `exprc`, `specs/Twins.antt` als Zwillings-Modell). **Nicht kompiliert.**
  Der Vertrag von `eval` sagt bereits: Ergebnis ≡ Modell; der Vertrag von
  `probe_2_plus_3` sagt bereits: Ergebnis ist 5.

## Grenzen (ehrlich)

1. **Rattle-Compiler nicht gebaut.** Der Bau (Bootstrap) verlangt laut
   README 4–6 Stunden auf 12 Kernen mit 32 GiB; die Prüfumgebung hielt nur
   rund 4 GiB (cgroup-Limit) bei 5 Kernen. Auch der Zwischenschritt — der
   AnTT-Prüfer — braucht zum Bauen rund 9 GiB: Der Bau von `antt-elab` wurde
   in vier Anläufen (Optimierung Stufe 3, 1 und 0, je ein Rust-Prozess)
   jedes Mal vom Speicherkiller beendet (SIGKILL). Die AnTT-Sätze sind
   deshalb **ungeprüft** und im Bitvektor-Teil von `Twins.antt` stehen
   Namens-Ansätze, die erst mit laufendem Compiler auszuverhandeln sind.
2. **Nur der Zahlkern.** Das Zerlegen des Texts (Bausteine, P1–P9, Z3) und
   die Wirkungen (DRUCKE, WENN, SOLANGE, FUNKTION, GIB) sind nicht
   formalisiert. Kommazahlen und Textrechnen (`„a“+„b“`) fehlen im Modell.
3. **Kein Weg bis zum Maschinencode.** Rattles Kernversprechen — Beweis bis
   in die Bytes des x86-Programms — bleibt hier offen, weil der Compiler
   fehlt. Die Lean-Prüfung beweist das Modell, nicht ein laufendes Programm.
4. Nachprufen: Lean zeigt Sätze ohne Zauberei (`rfl`, Gesetze von Nat);
   kein Zufallsgenerator, keine Zusatzpakete, gleiche Werkzeug-Version wie
   in GroTeckMathe (lean-toolchain liegt bei).

## Nächster Schritt (Vorschlag)

AnTT-Prüfer und Rattle-Compiler auf einer Maschine mit 32 GiB bauen (oder
beim AnTT-Bau `opt-level=0` und viel Swap geben), dann `antt check src` im
Ordner [antt/grocode/](antt/grocode) nachholen und den Bauplan
[rattle/grocode/](rattle/grocode) kompilieren. Erst dann steht der
Rechenkern unter Rattles vollem Versprechen: bewiesen bis in die Bytes.

/- GroCode-Rechenkern: der Zahlkern von GroCode als Beweis.
   Maschinelle Prüfung in Lean, Stil wie die anderen GroTeck-Prüfungen:
   Kompiliert mit Lean 4.37.1, nur Kern, keine Zusatzpakete.

   Formalisiert ist die Teilmenge von GroCode, die Zahlen rechnet:
   ZAHL, + - * /, Minus davor, Klammern. Sie entspricht im Original-Interpreter
   (grocode-interpreter-2026-12-09.py) den Satzbaum-Knoten
   zahl, plus, minus, mal, durch, minusvorzeichen
   und ihrer Auswertung in Läufer.wert / Läufer.rechne.

   Modell-Vereinbarungen (siehe Prüfbericht BERICHT.md):
   - Werte sind natürliche Zahlen (Nat). Komma- und Textwerte gehören nicht zum Kern.
   - Es gibt keine negativen Zahlen: Minus stoppt bei 0 (Satz vorz_clippt zeigt das).
   - Teilen durch 0 ergibt im Modell 0 (Satz durch_null_modell).
     GroCode selbst bricht mit „Teilen durch 0 geht nicht." ab. -/

inductive GroA where
  | gz : Nat → GroA
  | gplus : GroA → GroA → GroA
  | gminus : GroA → GroA → GroA
  | gmal : GroA → GroA → GroA
  | gdurch : GroA → GroA → GroA
  | gvorz : GroA → GroA

-- Der Wert eines Satzteils, wie „wert" im Läufer von GroCode
def wert : GroA → Nat
  | .gz n => n
  | .gplus a b => wert a + wert b
  | .gminus a b => wert a - wert b
  | .gmal a b => wert a * wert b
  | .gdurch a b => wert a / wert b
  | .gvorz a => 0 - wert a

-- ─── Maschinengeprüfte Sätze ──────────────────────────────────────

-- Die erste Browserprobe vom 24.12.2026: DRUCKE 2+3. ergibt 5
theorem probe_2_plus_3 :
    wert (.gplus (.gz 2) (.gz 3)) = 5 := rfl

-- Punkt vor Strich: 2 + 3 * 4 ergibt 14, nicht 20
theorem probe_punkt_vor_strich :
    wert (.gplus (.gz 2) (.gmal (.gz 3) (.gz 4))) = 14 := rfl

-- Plus vertauscht die Seiten: a + b = b + a
theorem plus_vertauschbar (a b : GroA) :
    wert (.gplus a b) = wert (.gplus b a) := Nat.add_comm _ _

-- Mal vertauscht die Seiten: a * b = b * a
theorem mal_vertauschbar (a b : GroA) :
    wert (.gmal a b) = wert (.gmal b a) := Nat.mul_comm _ _

-- Klammern beim Plus: (a + b) + c = a + (b + c)
theorem plus_klammern (a b c : GroA) :
    wert (.gplus (.gplus a b) c) = wert (.gplus a (.gplus b c)) := Nat.add_assoc _ _ _

-- Mal verteilt sich aufs Plus: a * (b + c) = a * b + a * c
theorem mal_verteilt (a b c : GroA) :
    wert (.gmal a (.gplus b c)) = wert (.gplus (.gmal a b) (.gmal a c)) :=
  Nat.left_distrib _ _ _

-- Klammern beim Mal: (a * b) * c = a * (b * c)
theorem mal_klammern (a b c : GroA) :
    wert (.gmal (.gmal a b) c) = wert (.gmal a (.gmal b c)) := Nat.mul_assoc _ _ _

-- ─── Gezeigte Grenzen des Modells ─────────────────────────────────

-- Ohne negative Zahlen stoppt Minus bei 0: „0 - 5" ergibt 0, nicht -5.
-- Im Original-Interpreter von GroCode wären -5 möglich (Python-Zahlen).
theorem vorz_clippt :
    wert (.gvorz (.gz 5)) = 0 := rfl

-- Im Modell teilt x durch 0 zu 0. GroCode selbst bricht ab
-- („Teilen durch 0 geht nicht.", siehe Fehler-Ausgabe.txt).
theorem durch_null_modell :
    wert (.gdurch (.gz 7) (.gz 0)) = 0 := rfl

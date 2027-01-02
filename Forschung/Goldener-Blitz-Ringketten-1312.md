# Goldener Blitz – Ringketten und Rückweg

Dennis Christian Großer / GroTeck · ORCID 0009-0001-0727-9505

Fachlicher Auszug aus der Forschungsnotiz vom 13.12.2026, mit KI-Unterstützung. Öffentliche Freigabe 02.01.2027. Eigener Text unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Externe Werke und Software sind nicht mitlizenziert. Historische Prüfbefunde, keine neue formale Abnahme.

## 2   Gesucht · Gegeben · Formel

Gesucht ist eine feste Abfolge, die von jedem aktiven Platz den unmittelbaren Vorgänger erreicht, ohne den Startwert einzeln abzufragen.

Gegeben sind q, die wiederholte Quersumme positiver ganzer Zahlen, und der Schritt U(x) = q(x + 6). Der vollständige Verlauf lautet

6 → 3 → 9 → 6

5 → 2 → 8 → 5

7 → 4 → 1 → 7

\[M\] Modellannahme der KI für acht aktive Plätze. Die 1 wird beim Durchlaufen als Übergang erfasst. Der nächste aktive Platz nach 4 ist deshalb 7. Dieser zusammengefasste Schritt heißt T und kostet hier eine Einheit. Die Spiegelung S(x) = 11 − x vertauscht 2 und 9, 3 und 8, 4 und 7 sowie 5 und 6.

\[P\] Mit der 1 haben alle drei Ringe Länge 3. Ohne die 1 als aktiven Platz sind die Längen 3, 3 und 2. Die kleinste gemeinsame Rückkehrzeit aller acht Startwerte ist 6. Ein einzelner Startwert kehrt schon nach 2 oder 3 Schritten zurück.

## 3   Universalformel am konkreten Fall

Aus dem Nachtrag vom 11.12. stammen C = F(A,B) und C\* ∈ argmin\{K(C \| A,B) für C ∈ Z(A,B)\}. Das Zeichen ∈ lässt mehrere gleich gute Lösungen zu.

\[M\] A ist die Vorwärtsregel T, B die Spiegelung S. F setzt die Schritte zusammen. Z enthält alle festen Folgen aus T und S, die für jeden Startwert einen Vorwärtsschritt rückgängig machen. K zählt ausgeführte Schritte mit gleichem Gewicht. Die Auswahl von Z und K gilt nur für diese Probe.

\[P\] Ergebnis  C\* = STS = T⁻¹ = T⁵. Nur vorwärts braucht der gemeinsame Rückweg fünf Schritte. Mit Spiegelung genügen drei.

```javascript
Start x     2   3   4   5   6   7   8   9
T(x)        8   9   7   2   3   4   5   6
STS(x)      5   6   7   8   9   4   2   3
T(STS(x))   2   3   4   5   6   7   8   9
```

Beispiel  6 → 5 → 2 → 9 durch S, T, S. Von 9 führt T zurück zu 6.

Minimalitätsprüfung  Alle 15 Folgen der Längen 0 bis 3 wurden an sämtlichen acht Plätzen verglichen. Nur STS erfüllt die Bedingung. Bei variablen Startwertregeln reicht auf dem Zweiering T und auf den Dreierringen T². Für eine andere Kostenregel ist die Auswahl neu zu prüfen.

## 4   Was der Mathe-Ordner beiträgt

\[P\] Die Rechnung vom 11.12. lässt sich reproduzieren. Mit a₀ = 2, a₁ = 3 und aₙ₊₂ = aₙ₊₁ + aₙ hat die reduzierte Hauptkette q(aₙ) Periode 24. Das Startpaar (2,3) erscheint erstmals nach 24 Schritten wieder. Die reduzierte Produktkette q(aₙ·aₙ₊₁) hat Periode 12. Für die Querbeziehung q(a₂ₙ + aₙ·aₙ₊₁) ergibt sich ebenfalls Periode 12.

Querwerte  8, 2, 8, 3, 2, 2, 5, 3, 5, 2, 2, 3.

Die Übersicht nennt außerdem eine Q-Folge der Länge 6. Ihre Gleichsetzung mit der Querbeziehung ist nicht belegt. Gleich getaktete, unabhängige Abläufe mit Perioden 24, 12 und 6 kehren gemeinsam nach 24 Schritten zurück. Wechselwirkungen können den Ablauf ändern.

Die Quotienten der ungekürzten Additionskette nähern sich dem Goldenen Schnitt. Der periodische Acht-Zustände-Test allein leitet dieses Verhältnis nicht her. Auch können 3 und 12 beide zur Quersumme 3 werden. Der Rückweg im Ring rekonstruiert daher keine verlorene Originalzahl. Für die Herkunft müssen Originalwert und Weg erhalten bleiben.

## 5   Sieben Prüfpfade

Historische KI-Arbeitsübersetzungen aus der Notiz vom 09.12. Die folgenden Grenzen der Übertragung sind die heutige Gegenprüfung.

P vs. NP · Finden / Überprüfen. Die Umkehr einer festen Permutation liefert noch keinen Algorithmus, der etwa SAT für beliebige Eingabelängen in Polynomialzeit entscheidet.

Riemann · Bezug mathematischer Strukturen. Eine Spiegelung lässt auch Punktepaare abseits der Achse zu. Zu beweisen bleibt der Realteil ½ für jede nichttriviale Nullstelle.

Navier–Stokes · Veränderung durch wirkende Beziehungen. Endliche Zyklen liefern keine globale Glattheitsabschätzung für die dreidimensionale Strömung.

Yang–Mills · Zustandsunterschied / Verbindung. Ein diskreter Abstand ersetzt weder die Konstruktion der Theorie auf ℝ⁴ noch den Nachweis der positiven Masselücke.

Hodge · Erkennen / Darstellen. Für rationale Hodge-Klassen fehlt die verlangte Darstellung durch algebraische Zyklen.

Birch und Swinnerton-Dyer · Zwei Betrachtungsrichtungen. Offen bleibt die Gleichheit von Rang und Verschwindungsordnung der L-Funktion bei 1.

Poincaré · Eigenschaften / Gesamtstruktur. Ein geschlossener Weg allein zeigt keine Zusammenziehbarkeit aller Schleifen. Der bewiesene Satz dient als Kontrolle.

## 6   Gegenprobe mit zwei Modulen

\[P\] Alle 64 Paare wurden geprüft. Unabhängig mit W(x,y) = (T(x),T(y)) gibt es 64 verschiedene Ausgänge. Die Spiegelung beider Plätze kehrt W in allen 64 Fällen um. Als bewusst verlustbehafteter Vergleich liefert W(x,y) = (T(x),T(x)) nur acht verschiedene Ausgänge. So führen (2,3) und (2,4) beide nach (8,8). Diese Vergleichsregel stammt von der KI.

\[M\] Zwei Module mit je acht Plätzen ergeben 64 geordnete Zustandspaare. Vor jeder Kopplung die konkrete Wechselwirkung W festlegen. Prüfen, ob zwei Eingänge denselben Ausgang liefern. Dann ist der Rückweg aus dem Ausgang allein unmöglich. Bei eindeutiger Umkehr zusätzlich prüfen, ob die paarweise Spiegelung W wirklich umkehrt. Keine Kopplungsregel als Aussage von Dennis voraussetzen.


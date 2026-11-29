# Exercise 7.4: AI-Assisted Test Design — A Critical Comparison

## Verwendetes KI-Werkzeug und Prompt

* **Werkzeug:** Claude (Anthropic), Modell Claude Opus 5.5, über claude.ai
* **Datum:** 29.11.2026

**Exakter Prompt:**

> Schau dir dass repo an, Erstelle dann Äquivalenzklasse und Entscheidungstabellenzeile so wie in exercise 7.4 verwendet, benutzt dabei wie beschrieben die Funktion aus 7.1 bzw. 7.2. Gib mir dann alles was ich für 7.4 und auch von dir erstellt werden darf.

Als Anhang wurden mitgegeben: das komplette Repository als ZIP (`SWT-Projekt-Lab-7.zip`) und die Aufgabenseite zu Lab 7 (`07-test-design-techniques.html`).



## Rohe KI-Ausgabe

> Die folgende Ausgabe ist unverändert übernommen.

### Äquivalenzklassen

**Parameter 1: Zutatenname** (FR-02, FR-14)

|Parameter|Class ID|Class Type|Partition Description|Representative Test Value|
|-|-|-|-|-|
|Zutatenname|AI-EC-N1|Valid|1 bis 60 Zeichen, Name kommt im Rezept noch nicht vor|`"Tomate"`|
|Zutatenname|AI-EC-N2|Invalid|leer bzw. Feld fehlt (0 Zeichen)|`""`|
|Zutatenname|AI-EC-N3|Invalid|mehr als 60 Zeichen|61 × `"A"`|
|Zutatenname|AI-EC-N4|Invalid|Name kommt im Rezept bereits vor, gleiche Schreibweise|`"Tomate"`, wenn `"Tomate"` schon vorhanden ist|
|Zutatenname|AI-EC-N5|Invalid|Name kommt im Rezept bereits vor, andere Groß-/Kleinschreibung|`"tomate"`, wenn `"Tomate"` schon vorhanden ist|
|Zutatenname|AI-EC-N6|Invalid (Annahme)|besteht nur aus Leerzeichen|`"   "`|

**Parameter 2: Menge** (FR-02, FR-14)

|Parameter|Class ID|Class Type|Partition Description|Representative Test Value|
|-|-|-|-|-|
|Menge|AI-EC-M1|Valid|ganze Zahl mit 0 < Menge ≤ 99999|`250`|
|Menge|AI-EC-M2|Valid|Dezimalzahl mit 0 < Menge ≤ 99999 (FR-02 verlangt "Zahl", nicht "ganze Zahl")|`0.5`|
|Menge|AI-EC-M3|Invalid|Menge ≤ 0 (null oder negativ)|`-5`|
|Menge|AI-EC-M4|Invalid|Menge > 99999|`100000`|
|Menge|AI-EC-M5|Invalid|keine Zahl|`"drei"`|
|Menge|AI-EC-M6|Invalid|leer bzw. Feld fehlt|`""`|

**Parameter 3: Einheit** (FR-02, FR-14)

|Parameter|Class ID|Class Type|Partition Description|Representative Test Value|
|-|-|-|-|-|
|Einheit|AI-EC-E1|Valid|einer der 7 Werte g, kg, ml, l, Stück, EL, TL|`"g"`|
|Einheit|AI-EC-E2|Invalid|Wert, der nicht in der Liste steht|`"Prise"`|
|Einheit|AI-EC-E3|Invalid|leer bzw. keine Auswahl|`""`|

### Begründung der Klassen

* **AI-EC-N1:** FR-02 behandelt alle Namen mit 1 bis 60 Zeichen gleich, deshalb vertritt ein mittlerer Wert wie "Tomate" die ganze Klasse. Die Klasse enthält die Grenzwerte 1 und 60, die in der Grenzwertanalyse (3.3) einzeln getestet werden.
* **AI-EC-N2:** Leer ist der typische Bedienfehler bei einem Pflichtfeld (FR-14, UC-03 4a). 0 Zeichen ist der Wert knapp unter der unteren Grenze 1.
* **AI-EC-N3:** Alle Namen über 60 Zeichen werden gleich abgelehnt. 61 Zeichen ist der Wert knapp über der oberen Grenze (FR-02).
* **AI-EC-N4 / N5:** FR-02 verbietet doppelte Namen ohne Unterscheidung der Groß-/Kleinschreibung. Gleiche und abweichende Schreibweise werden getrennt geprüft, weil ein reiner Zeichenvergleich nur N4 erkennen würde.
* **AI-EC-N6:** Die Spezifikation sagt nicht ausdrücklich, ob ein Name aus Leerzeichen gültig ist. Die Klasse beruht auf der Annahme, dass ein solcher Name als leer gilt, und muss mit dem Team geklärt werden.
* **AI-EC-M1 / M2:** Alle Werte im Bereich größer 0 bis 99999 sind gleich gültig. Dezimalzahlen sind eine eigene gültige Klasse, weil FR-02 "Zahl" schreibt, FR-01 bei der Portionszahl dagegen ausdrücklich "ganze Zahl". Grenzwerte siehe 3.3.
* **AI-EC-M3:** 0 und negative Werte verletzen "größer 0". -5 vertritt die Klasse, die Grenze 0 wird in 3.3 einzeln getestet.
* **AI-EC-M4:** Alle Werte über 99999 werden gleich abgelehnt. 100000 liegt knapp über der oberen Grenze.
* **AI-EC-M5 / M6:** Text statt Zahl und ein leeres Pflichtfeld werden laut FR-14 bzw. UC-03 4a/4b mit Meldung abgelehnt.
* **AI-EC-E1:** Alle sieben Listenwerte verhalten sich laut Spezifikation gleich, deshalb genügt ein Vertreter.
* **AI-EC-E2 / E3:** Ein Wert außerhalb der Liste und eine fehlende Auswahl werden laut FR-02 und FR-14 abgelehnt. Die Einheit ist nicht numerisch und nicht längenbeschränkt, daher gibt es keine Grenzwerte.

### Grenzwertanalyse

|Parameter|Grenze|Wert knapp darunter|Untere Grenze|Obere Grenze|Wert knapp darüber|
|-|-|-|-|-|-|
|Zutatenname (Länge)|1 bis 60 Zeichen|0 Zeichen → ungültig|1 Zeichen → gültig|60 Zeichen → gültig|61 Zeichen → ungültig|
|Menge|> 0 bis ≤ 99999|0 → ungültig|0.01 → gültig (Annahme: 2 Nachkommastellen)|99999 → gültig|100000 bzw. 99999.01 → ungültig|

Hinweis: Die untere Grenze der Menge ist offen ("größer 0"). Der kleinste gültige Wert hängt von der Genauigkeit ab, die die Spezifikation nicht festlegt.

### Entscheidungstabelle: Zutatenzeile zu bestehendem Rezept hinzufügen

**Bedingungen:**

* C0: Rezept existiert (FR-05, FR-14)
* C1: Zutatenname gültig, 1 bis 60 Zeichen (FR-02)
* C2: Zutatenname im Rezept eindeutig, ohne Groß-/Kleinschreibung (FR-02)
* C3: Menge gültig, Zahl > 0 und ≤ 99999 (FR-02)
* C4: Einheit gültig, aus der Liste (FR-02)

**Aktionen:**

* A1: Zutatenzeile wird gespeichert und angezeigt
* A2: Meldung "Rezept nicht gefunden"
* A3: Meldung zum Zutatennamen (leer oder zu lang)
* A4: Meldung "Zutat ist bereits vorhanden"
* A5: Meldung zur Menge
* A6: Meldung zur Einheit
* A7: Datenbestand bleibt unverändert

|Regel|R1|R2|R3|R4|R5|R6|R7|R8|R9|R10|R11|R12|R13|
|-|-|-|-|-|-|-|-|-|-|-|-|-|-|
|C0 Rezept existiert|N|Y|Y|Y|Y|Y|Y|Y|Y|Y|Y|Y|Y|
|C1 Name gültig|–|Y|Y|Y|Y|Y|Y|Y|Y|N|N|N|N|
|C2 Name eindeutig|–|Y|Y|Y|Y|N|N|N|N|–|–|–|–|
|C3 Menge gültig|–|Y|Y|N|N|Y|Y|N|N|Y|Y|N|N|
|C4 Einheit gültig|–|Y|N|Y|N|Y|N|Y|N|Y|N|Y|N|
|A1 speichern||X||||||||||||
|A2 "Rezept nicht gefunden"|X|||||||||||||
|A3 Meldung Name||||||||||X|X|X|X|
|A4 Meldung Duplikat||||||X|X|X|X|||||
|A5 Meldung Menge||||X|X|||X|X|||X|X|
|A6 Meldung Einheit|||X||X||X||X||X||X|
|A7 Bestand unverändert|X||X|X|X|X|X|X|X|X|X|X|X|
|Bezug|FR-14, UC-02 2a|FR-02, FR-05|FR-02, FR-14|FR-02, FR-14|FR-02, FR-14|FR-02|FR-02, FR-14|FR-02, FR-14|FR-02, FR-14|FR-02, FR-14, UC-03 4a|FR-14|FR-14|FR-14|

Erläuterungen:

* C2 ist "–" (irrelevant), wenn C1 = N: Ein leerer oder zu langer Name kann nicht sinnvoll auf Duplikate geprüft werden.
* In R1 sind alle anderen Bedingungen irrelevant, weil ohne Rezept nichts hinzugefügt werden kann.
* **Annahme:** FR-14 legt nicht fest, ob alle Fehler gleichzeitig gemeldet werden oder nur der erste. Die Tabelle nimmt an, dass **alle** ungültigen Felder gemeldet werden. Gilt "nur der erste Fehler", fallen R3 bis R13 je nach Prüfreihenfolge zu wenigen Regeln zusammen.

### Von der KI genannte offene Punkte

1. Zählt ein Name aus Leerzeichen als leer (AI-EC-N6)? Werden führende und nachfolgende Leerzeichen entfernt (`" Tomate"` vs. `"Tomate"` beim Duplikat-Check)?
2. Wie viele Nachkommastellen sind bei der Menge erlaubt?
3. Werden alle Eingabefehler gleichzeitig gemeldet oder nur der erste?
4. Wird die Einheit unabhängig von der Groß-/Kleinschreibung akzeptiert (`"ML"` statt `"ml"`)?




-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------


**What the Ai got Right:**

Parameter 1: Zutatenname

AI used the correct Limit of 60 Characters from our FR for EC1/EC2, we used in our Derivation 1- 100, EC-3 is a Little bit different but works the same.

AI splitted EC-4 from Manual Derivation in two extra classes, one lower and one upper case are tested in separate classes.

Ai decided to move EC-8 in "Zutatenanzahl" to "Zutatenname" instead, which i think is the correct way.





Parameter 2 Zutatenanzahl:



Ai tested integers and decimals for the case "Length form 1 - 99999 characters", in our Manual derivateions we ar only testing whole numbers.

Ai also tested the case <= 0, in Manual we did only 1 - 99999



Parameter 3 Einheit:



Other than our Manual Derivation Ai also did the case "Wert der nicht in der Liste steht".



Ai also created a limit-table which we did not in our Manual one.



Decision table Rows:



the decisicon table from the Ai is way more detailed than our Manual Derivation and in my opinion correct so far.







**What Ai did wrong:**



in the Decision table Rows ai thought that all invalid fields can be reported simultaneously, which is not specified in FR14. Tests would fail when correctly implemented



Ai invented some values. The requirement of 2 decimal places and the error message "ingredient already exists" are not derived from the specification. lower Bound 0.01 is also wrong cause it is 0



Trustung the AI:



unreviewed we would not trust. What Ai did is much more closer to what we did and thats the Problem, the Things the Ai did wrong we would not see because everything is plausible e.g Error reporting, behavior, accuracy error message Texts.



Steps we should do:



Compare the Solutions row per row.

Check structure

Review from a Person who knows the specification.

## 

****

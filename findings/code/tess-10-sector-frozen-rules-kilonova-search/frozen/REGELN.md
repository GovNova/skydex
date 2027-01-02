# Regeln der eigenen Kilonova-Suche in TESS

Autoren: Henrik (@GovNova), with AI assistance (Claude). Zeitpunkt des Einfrierens und Pruefsummen: `EINGEFROREN.json`.
**Dritte Fassung.** Sie gilt fuer die Sektoren 71 und 80 bis 86. Keiner davon war beim Einfrieren durchsucht. Gemessen war dort nur der leere Himmel an wenigen Stellen je Chip, um das Streulicht einzuschaetzen.

## Welche Sektoren zaehlen
| Sektoren | Rolle |
|---|---|
| 54, 55 | zum Einstellen der ersten und zweiten Fassung, zaehlen nicht |
| 56, 57 | zaehlen, mit dem Ergebnis der zweiten Fassung |
| 58, 59 | mit der zweiten Fassung durchsucht, danach zum Einstellen der dritten benutzt, zaehlen nicht |
| 71, 80 bis 86 | zaehlen, mit der dritten Fassung |

## Was sich geaendert hat
**Erste Fassung (31.12.2026, `EINGEFROREN_fassung1.json`).** Sektor 55: 4 Kandidaten, 2 davon blieben offen.

**Zweite Fassung (1.1.2027, `EINGEFROREN_fassung2.json`).** Zwei Pruefungen kamen dazu: heller Stern daneben und Licht in einem einzelnen Bildpunkt. Ihre Grenzen wurden nach Kenntnis der Kandidaten aus 54 und 55 gewaehlt. Preis: 11 % der Suchmenge. Ein bekannter echter Ausbruch in Sektor 55 (ZTF19acmmxqy) wird seitdem verworfen.

**Dritte Fassung.** Anlass: In Sektor 58 und 59 fand die Suche wegen Streulicht kaum kuenstliche Signale (Magnitude 17 bis 17,5: 14 % und 0 %).
- Auf Chips mit starkem Streulicht wird der Helligkeitsverlauf des Rands abgezogen. Auf allen anderen Chips aendert sich nichts.
- Auf diesen Chips wird ein Ausschlag verworfen, wenn innerhalb eines halben Tages starkes Streulicht herrscht. Diese Pruefung entstand nach zwei Fehlalarmen in Sektor 59. Preis: rund 5 % der Suchmenge dieser Sektoren.
- Ergebnis beim Einstellen: wirksame Suchmenge in Sektor 58 von 1,7 auf 18,4 und in Sektor 59 von 0,0 auf 12,1 Milchstrassen-Jahre, keine Kandidaten.
- In Sektor 56 wuerde die Korrektur auf einem Chip greifen und das Ergebnis leicht verbessern. Gezaehlt wird trotzdem das Ergebnis der zweiten Fassung.
- Aufnahmen mit unvollstaendiger Himmelslage werden fuer die Lage uebersprungen (betrifft Sektor 80).
- Die Pruefung auf Bildverschiebung ist jetzt ein fester Schritt der Beurteilung (`verschiebung.py`). Zwei fruehere Entwuerfe wurden verworfen. Der Schritt wurde nach Kenntnis der Kandidaten aus 56 und 57 festgelegt.

## Suchgebiet
- Galaxien aus NED-LVS bis 100 Megaparsec, mindestens 15 Grad neben der Milchstrasse.
- Kamerachips mit weniger als 10 solchen Galaxien werden ausgelassen.
- Ausschnitt 15 x 15 Bildpunkte je Galaxie, Suche bis 4 Bildpunkte (rund 84 Bogensekunden).

## Kandidat ist, was jede Pruefung besteht
| Pruefung | Grenze |
|---|---|
| Staerke gegenueber dem Rauschen | mindestens 8 |
| Aehnlichkeit mit der Sternform | mindestens 0,75; nach einem Tag mindestens 0,5 |
| Dunkler Fleck daneben (Bildbewegung) | hoechstens 45 % der Helligkeit |
| Bewegung (Asteroid) | hoechstens 0,9 Bildpunkte |
| Abstand zu einer Datenluecke | mindestens 1 Tag |
| Verlauf | passt besser zu Anstieg und Abklingen als zu Stufe, Bogen (Verhaeltnis hoechstens 0,9) oder kurzem Ausschlag |
| Anteil des Verlaufs, den die Form erklaert | mindestens 50 % |
| Aehnliches Auf und Ab zu anderer Zeit | hoechstens halb so stark |
| Heller Stern der Milchstrasse daneben (Gaia DR3, Parallaxe ueber 5 Sigma oder Eigenbewegung ueber 7 Sigma) | kein solcher Stern innerhalb 1,5 Bildpunkten (rund 32 Bogensekunden), der mindestens 3,5 Magnituden heller ist (Gaia RP) |
| Licht im mittleren Bildpunkt, Anteil am 3x3-Feld | hoechstens 60 % |
| Starkes Streulicht zur selben Zeit (nur auf korrigierten Chips) | keines innerhalb eines halben Tages |
| Gleichzeitige Ausschlaege auf dem Chip | hoechstens 10 % der Galaxien (ab 25 Galaxien) |
| Absolute Helligkeit in der Entfernung der Galaxie | nicht heller als -17,5 |

Starkes Streulicht heisst: Der Rand liegt ueber dem 20-Fachen seiner ueblichen Schwankung. Korrigiert wird ein Chip, wenn das in mehr als 3 % der Zeit der Fall ist.

Massgeblich ist der Programmtext.

## Kontrollen
- Kuenstliche Kilonovae: mindestens 200 je Chip, Magnitude 15,5 bis 19, dieselben Pruefungen.
- Bekannte Ausbrueche, ausgewaehlt nur nach ZTF-Meldungen und TESS-Messzeiten: heller als 18,5; 30 Tage vorher keine Meldung; hoechstens 4 Tage bis zum hellsten Punkt; danach in 12 Tagen mindestens 0,5 Magnituden schwaecher; TESS-Abdeckung mindestens 60 % in den 3 Tagen davor und den 2 Tagen danach.
- Die Liste fuer jeden Sektor wird festgelegt, bevor der Sektor durchsucht wird. Die Listen fuer 54 bis 59 liegen bei.
- Offene Schwachstelle: Die ZTF-Liste (BTSbot, Zenodo 10839691) endet im Juli 2023. Fuer 71 und 80 bis 86 wird noch eine Quelle gesucht. Gibt es keine, wird das im Ergebnis genannt.
- Offengelegt: Eine erste, groebere Liste fuer Sektor 54 wurde nach dem ersten Testlauf ersetzt (3 von 7 gefunden, von den helleren als 17 keiner von 3). Mit der neuen Liste findet die endgueltige Fassung 1 von 2 Ausbruechen im Suchgebiet.
- Die Quote der kuenstlichen Signale wird je Chip im Ergebnis genannt.
- Ergebnis mit der zweiten Fassung: In Sektor 54 besteht 1 von 2 bekannten Ausbruechen, in Sektor 55 keiner von 4. Drei davon verblassen viel langsamer als eine Kilonova (9 bis 17 Tage statt 1,5 bis 5), der vierte liegt neben einem hellen Stern. Keiner der bekannten Ausbrueche ist so schnell wie eine Kilonova. Schnelle (ab 0,2 Magnituden je Tag) werden kuenftig getrennt ausgewiesen.

## Beurteilung
1. Blind ansehen, gemischt mit kuenstlichen Signalen. Urteil aufschreiben, bevor der Schluessel geoeffnet wird. Zweite, unabhaengige Durchsicht.
2. Bekannte Ursachen: Asteroiden, veraenderliche Sterne, Supernovae, zweite Messung in TESS.
3. Bildverschiebung (`verschiebung.py`). Ein Kandidat gilt als erklaert, wenn eine der beiden Bedingungen gilt:
   - Nach Abzug der Verschiebung bleibt kein Aufleuchten mit Kilonova-Form uebrig: Das Sternlicht liegt unter dem 5-%-Wert eingesetzter Signale gleicher Staerke und hoechstens beim 95-%-Wert ohne Signal.
   - Der ganze Chip ist gestoert: Mehr als 25 % der Galaxien leuchten zur selben Zeit auffaellig auf (Zufall: 5 %), und mehr als 10 % mindestens so stark wie der Kandidat.
   - Geprueft an kuenstlichen Signalen, die alle Pruefungen bestehen: 0 von 425 (erste Bedingung) und 0 von 136 (zweite) wurden faelschlich erklaert. Bei 12 % war die erste nicht pruefbar, dann entscheidet sie nichts.
4. ZTF und ATLAS nach den dort eingefrorenen Regeln, danach Gammablitze und Gravitationswellen.
5. Erklaert ist ein Kandidat nur durch eine Messung oder ein bekanntes Objekt. Ein "nein" beim Ansehen reicht nicht. Sonst bleibt er offen.

## Obergrenze
Milchstrassen-Galaxien mal Jahre mal Anteil gefundener kuenstlicher Signale (`grenze.py`), 90 % Sicherheit. Offene Kandidaten zaehlen mit, Galaxien ohne Infrarothelligkeit nicht.

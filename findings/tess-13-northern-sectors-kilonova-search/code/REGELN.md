# Regeln der eigenen Kilonova-Suche in TESS

Autoren: Henrik (@GovNova), with AI assistance (Claude). Zeitpunkt des Einfrierens und Pruefsummen: `EINGEFROREN.json`.
**Zweite Fassung.** Die Regeln gelten fuer die Sektoren 56 bis 59, 71 und 80 bis 86. Die Sektoren 54 und 55 dienten zum Einstellen und zaehlen nicht zum Ergebnis. Beim Einfrieren dieser Fassung war keiner der 12 Sektoren durchsucht.

## Was sich gegenueber der ersten Fassung geaendert hat
Die erste Fassung wurde am 31.12.2026 eingefroren (`EINGEFROREN_fassung1.json`). Mit ihr wurde Sektor 55 durchsucht: 4 Kandidaten, 2 erklaert, 2 offen und vom Boden aus nicht pruefbar. Drei der vier lagen an hellen Sternen der Milchstrasse, einer war eine Stoerung in einem einzelnen Bildpunkt. Daraufhin kamen am 1.1.2027 zwei Pruefungen dazu: heller Stern daneben (`sterne.py`) und Licht in einem einzelnen Bildpunkt (`suchen.py`). Alles andere blieb gleich.

- Die neuen Grenzen wurden **nach Kenntnis der Kandidaten** aus 54 und 55 gewaehlt, mehrere Werte wurden ausprobiert. Deshalb zaehlt Sektor 55 nicht mehr zum Ergebnis.
- Kandidaten mit alten und neuen Regeln: Sektor 54 von 3 auf 0, Sektor 55 von 4 auf 0.
- Preis: 11 % weniger wirksame Suchmenge. Gefundene kuenstliche Signale bei Magnitude 16,5 bis 17 und 17 bis 17,5: Sektor 54 von 72 und 68 % auf 67 und 62 %, Sektor 55 von 69 und 63 % auf 65 und 58 %.
- Ein echter bekannter Ausbruch (ZTF19acmmxqy, Sektor 55), der vorher bestand, wird jetzt verworfen, weil ein heller Stern danebensteht.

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
| Gleichzeitige Ausschlaege auf dem Chip | hoechstens 10 % der Galaxien (ab 25 Galaxien) |
| Absolute Helligkeit in der Entfernung der Galaxie | nicht heller als -17,5 |

Massgeblich ist der Programmtext.

## Kontrollen
- Kuenstliche Kilonovae: mindestens 200 je Chip, Magnitude 15,5 bis 19, dieselben Pruefungen.
- Bekannte Ausbrueche, ausgewaehlt nur nach ZTF-Meldungen und TESS-Messzeiten: heller als 18,5; 30 Tage vorher keine Meldung; hoechstens 4 Tage bis zum hellsten Punkt; danach in 12 Tagen mindestens 0,5 Magnituden schwaecher; TESS-Abdeckung mindestens 60 % in den 3 Tagen davor und den 2 Tagen danach.
- Die Liste fuer jeden Sektor wird festgelegt, bevor der Sektor durchsucht wird. Die Listen fuer 54 und 55 liegen bei.
- Offene Schwachstelle: Die ZTF-Liste (BTSbot, Zenodo 10839691) endet im Juli 2023. Fuer 71 und 80 bis 86 wird noch eine Quelle gesucht. Gibt es keine, wird das im Ergebnis genannt.
- Offengelegt: Eine erste, groebere Liste fuer Sektor 54 wurde nach dem ersten Testlauf ersetzt (3 von 7 gefunden, von den helleren als 17 keiner von 3). Mit der neuen Liste findet die endgueltige Fassung 1 von 2 Ausbruechen im Suchgebiet.
- Ergebnis beim Einstellen: In Sektor 54 besteht 1 von 2 bekannten Ausbruechen, in Sektor 55 keiner von 4. Drei davon verblassen viel langsamer als eine Kilonova (9 bis 17 Tage statt 1,5 bis 5), der vierte liegt neben einem hellen Stern. Keiner der bekannten Ausbrueche ist so schnell wie eine Kilonova. Schnelle (ab 0,2 Magnituden je Tag) werden kuenftig getrennt ausgewiesen.

## Beurteilung
1. Blind ansehen, gemischt mit kuenstlichen Signalen. Urteil aufschreiben, bevor der Schluessel geoeffnet wird. Zweite, unabhaengige Durchsicht.
2. Bekannte Ursachen: Asteroiden, veraenderliche Sterne, Supernovae, zweite Messung in TESS.
3. ZTF und ATLAS nach den dort eingefrorenen Regeln, danach Gammablitze und Gravitationswellen.
4. Erklaert ist ein Kandidat nur durch eine Messung oder ein bekanntes Objekt. Ein "nein" beim Ansehen reicht nicht. Sonst bleibt er offen.

## Obergrenze
Milchstrassen-Galaxien mal Jahre mal Anteil gefundener kuenstlicher Signale (`grenze.py`), 90 % Sicherheit. Offene Kandidaten zaehlen mit, Galaxien ohne Infrarothelligkeit nicht.

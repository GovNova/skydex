# Regeln der eigenen Kilonova-Suche in TESS

Autoren: Henrik (@GovNova), with AI assistance (Claude). Zeitpunkt des Einfrierens und Pruefsummen: `EINGEFROREN.json`.
Die Regeln gelten fuer die Sektoren 55 bis 59, 71 und 80 bis 86. Sektor 54 diente zum Einstellen und zaehlt nicht zum Ergebnis. Beim Einfrieren war keiner der 13 Sektoren durchsucht. Fuer Sektor 55 waren nur Metadaten geladen (Lage der Chips und Messzeiten, fuer die Liste bekannter Ausbrueche).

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
| Gleichzeitige Ausschlaege auf dem Chip | hoechstens 10 % der Galaxien (ab 25 Galaxien) |
| Absolute Helligkeit in der Entfernung der Galaxie | nicht heller als -17,5 |

Massgeblich ist der Programmtext.

## Kontrollen
- Kuenstliche Kilonovae: mindestens 200 je Chip, Magnitude 15,5 bis 19, dieselben Pruefungen.
- Bekannte Ausbrueche, ausgewaehlt nur nach ZTF-Meldungen und TESS-Messzeiten: heller als 18,5; 30 Tage vorher keine Meldung; hoechstens 4 Tage bis zum hellsten Punkt; danach in 12 Tagen mindestens 0,5 Magnituden schwaecher; TESS-Abdeckung mindestens 60 % in den 3 Tagen davor und den 2 Tagen danach.
- Die Liste fuer jeden Sektor wird festgelegt, bevor der Sektor durchsucht wird. Die Listen fuer 54 und 55 liegen bei.
- Offene Schwachstelle: Die ZTF-Liste (BTSbot, Zenodo 10839691) endet im Juli 2023. Fuer 71 und 80 bis 86 wird noch eine Quelle gesucht. Gibt es keine, wird das im Ergebnis genannt.
- Offengelegt: Eine erste, groebere Liste fuer Sektor 54 wurde nach dem ersten Testlauf ersetzt (3 von 7 gefunden, von den helleren als 17 keiner von 3). Mit der neuen Liste findet die endgueltige Fassung 1 von 2 Ausbruechen im Suchgebiet.

## Beurteilung
1. Blind ansehen, gemischt mit kuenstlichen Signalen. Urteil aufschreiben, bevor der Schluessel geoeffnet wird. Zweite, unabhaengige Durchsicht.
2. Bekannte Ursachen: Asteroiden, veraenderliche Sterne, Supernovae, zweite Messung in TESS.
3. ZTF und ATLAS nach den dort eingefrorenen Regeln, danach Gammablitze und Gravitationswellen.
4. Erklaert ist ein Kandidat nur durch eine Messung oder ein bekanntes Objekt. Ein "nein" beim Ansehen reicht nicht. Sonst bleibt er offen.

## Obergrenze
Milchstrassen-Galaxien mal Jahre mal Anteil gefundener kuenstlicher Signale (`grenze.py`), 90 % Sicherheit. Offene Kandidaten zaehlen mit, Galaxien ohne Infrarothelligkeit nicht.

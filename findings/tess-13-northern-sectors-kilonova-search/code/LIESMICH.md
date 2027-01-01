# Eigene Kilonova-Suche in TESS, zweite eingefrorene Fassung

Alles liegt auf dem Laufwerk `/Volumes/Daten` im Ordner `tess_suche`. Auf die interne Platte werden keine Daten geschrieben. Dauerhaft belegt: rund 0,2 GB. Zu laden: 7 bis 16 GB je Sektor, davon rund 3 GB fuer helle Sterne aus Gaia.

1. Einmalig: `python3 -m pip install numpy requests astropy matplotlib pyarrow healpy`
2. Kurzer Test (wenige Minuten): `python3 start.py probe`
3. Ganzer Sektor: `python3 start.py`

Abbrechen mit Strg+C ist jederzeit erlaubt. Derselbe Befehl macht an der Stelle weiter. `python3 start.py stand` zeigt den Stand.
Am Ende entsteht `/Volumes/Daten/tess_suche/ergebnis_s0054.zip`.

Einstellungen stehen in `einstellungen.json`. Galaxien: NED-LVS (NASA/IPAC, ned.ipac.caltech.edu), bis 100 Megaparsec, mindestens 15 Grad neben der Milchstrasse. Bekannte Ausbrueche: ZTF-Meldungen aus dem BTSbot-Datensatz (Zenodo 10839691). Helle Sterne: Gaia DR3 (ESA/Gaia/DPAC), Kopie bei MAST/Amazon.

Stand: Regeln eingefroren, siehe `REGELN.md` und `EINGEFROREN.json`. Die Sektoren 54 und 55 dienten zum Einstellen und zaehlen nicht zum Ergebnis.

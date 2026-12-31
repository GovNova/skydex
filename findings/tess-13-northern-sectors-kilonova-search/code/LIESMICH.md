# Eigene Kilonova-Suche in TESS, eingefrorene Fassung

Alles liegt auf dem Laufwerk `/Volumes/Daten` im Ordner `tess_suche`. Auf die interne Platte werden keine Daten geschrieben. Dauerhaft belegt: rund 0,2 GB. Zu laden: 6,6 GB, bei 55 Mbit/s etwa 20 Minuten.

1. Einmalig: `python3 -m pip install numpy requests astropy matplotlib`
2. Kurzer Test (wenige Minuten): `python3 start.py probe`
3. Ganzer Sektor: `python3 start.py`

Abbrechen mit Strg+C ist jederzeit erlaubt. Derselbe Befehl macht an der Stelle weiter. `python3 start.py stand` zeigt den Stand.
Am Ende entsteht `/Volumes/Daten/tess_suche/ergebnis_s0054.zip`.

Einstellungen stehen in `einstellungen.json`. Galaxien: NED-LVS (NASA/IPAC, ned.ipac.caltech.edu), bis 100 Megaparsec, mindestens 15 Grad neben der Milchstrasse. Bekannte Ausbrueche: ZTF-Meldungen aus dem BTSbot-Datensatz (Zenodo 10839691).

Stand: Regeln eingefroren, siehe `REGELN.md` und `EINGEFROREN.json`. Sektor 54 diente zum Einstellen und zaehlt nicht zum Ergebnis.

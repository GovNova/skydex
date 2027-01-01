"""Haelt Pruefsummen und Zeitpunkt fest. Nur nach Henriks ausdruecklicher Zustimmung ausfuehren."""
import hashlib, json, os, time, start
WEITERE = ["REGELN.md", "LIESMICH.md", "einfrieren.py", "einstellungen.json", "einstellungen_cloud.json", "kontrollen_s54.csv", "kontrollen_s55.csv", "kontrollen_s56.csv", "kontrollen_s57.csv", "kontrollen_s58.csv", "kontrollen_s59.csv", "EINGEFROREN_fassung1.json", "EINGEFROREN_fassung2.json"]
p = os.path.join(start.HIER, "EINGEFROREN.json")
if os.path.exists(p): raise SystemExit("Schon eingefroren.")
json.dump(dict(eingefroren_am=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), pruefsummen=start.pruefsummen(), weitere_dateien={f: hashlib.sha256(open(os.path.join(start.HIER, f), "rb").read()).hexdigest() for f in WEITERE}), open(p, "w"), indent=1); print(open(p).read())

#!/usr/bin/env python3
"""Recomputes the counts and limits in the text from the tables in this folder (standard library only).
    python3 check_results.py            writes limits.json next to this file"""
import csv, json, math, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda name: list(csv.DictReader(open(os.path.join(HERE, name), encoding="utf-8")))
BINS = [15.5 + i / 2 for i in range(7)]
DENSITY = 1.16e7  # galaxies like the Milky Way per Gpc^3


def upper(n, level=.90):
    """One-sided Poisson upper limit for n counted events."""
    lo, hi = 0., 60.
    while hi - lo > 1e-9:
        m = (lo + hi) / 2
        p = sum(math.exp(-m) * m ** k / math.factorial(k) for k in range(n + 1))
        lo, hi = (m, hi) if p > 1 - level else (lo, m)
    return lo


chips, recall, cand = read("chips.csv"), read("recall_by_camera.csv"), read("candidates.csv")
share = {(r["sector"], r["camera"], float(r["mag_from"])): int(r["recovered"]) / int(r["injected"]) if int(r["injected"]) >= 20 else 0 for r in recall}
eff, raw = Counter(), 0.
for c in chips:
    years = float(c["days"]) / 365.25
    raw += years * (sum(float(c["light_%.1f" % b]) for b in BINS) + float(c["light_fainter"]))
    eff[c["sector"]] += years * sum(float(c["light_%.1f" % b]) * share[c["sector"], c["camera"], b] for b in BINS)
total = sum(eff.values()); rate = lambda n, level=.90: upper(n, level) / total * DENSITY
volume = sum(float(r["sky_volume_gpc3_yr"]) for r in read("sectors.csv"))

print(f"{len(eff)} sectors, {len(chips)} camera chips, {sum(int(c['galaxies']) for c in chips):,} galaxy cutouts, {sum(int(r['injected']) for r in recall):,} injected signals")
print(f"Searched: {raw:.1f} Milky-Way-years, {total:.1f} effective: " + ", ".join(f"S{s} {v:.1f}" for s, v in eff.items()))
print("Injected signals found by magnitude: " + ", ".join(f"{b}-{b + .5}: {100 * sum(int(r['recovered']) for r in recall if float(r['mag_from']) == b) / sum(int(r['injected']) for r in recall if float(r['mag_from']) == b):.0f}%" for b in BINS))
st = Counter(r["status"] for r in cand); by = Counter(r["explained_by"] for r in cand)
print(f"Candidates: {len(cand)}: {dict(st)}; explained by: {dict(by)}")
print("Judged blind as a kilonova: %d" % sum("yes" in (r["blind_1"], r["blind_2"]) for r in cand))
k = Counter(r["result"] for r in read("known_outbursts.csv")); print(f"Known outbursts: {k['passed']} of {sum(k.values())} passed {dict(k)}")
B = read("stray_light_before_after.csv")
for s in ("58", "59"):
    f = lambda key, rows: 100 * sum(int(r[key]) for r in rows) / sum(int(r["injected"]) for r in rows)
    a = [r for r in B if r["sector"] == s]; b = [r for r in a if r["mag_from"] == "17.0"]
    print(f"Stray light, sector {s} (tuning only): found at magnitude 17 to 17.5 {f('found_before', b):.0f}% before, {f('found_after', b):.0f}% after the correction; at all magnitudes {f('found_before', a):.1f}% and {f('found_after', a):.1f}%")
G = read("stray_light_by_chip.csv"); c71 = [r for r in G if r["sector"] == "71"]
print(f"Corrected chips in the sectors searched with version 3: {sum(r['corrected'] == 'yes' for r in G)} of {len(G)}; sector 71: {sum(r['corrected'] == 'yes' for r in c71)} of {len(c71)}, found at magnitude 17 to 17.5: {100 * sum(int(r['found_mag_17_to_17_5']) for r in c71) / sum(int(r['injected_mag_17_to_17_5']) for r in c71):.0f}%")
n = st["open"]; later = by["measurement not in the frozen rules"]
cases = {"no open event counted": 0, "open events counted (result)": n, "also J0813+2239, ruled out except at the galaxy's nucleus": n + 1, "also the explanations that rest on measurements not in the frozen rules": n + 1 + later}
out = {"effective_milky_way_years": round(total, 1), "searched_milky_way_years": round(raw, 1), "sky_volume_gpc3_yr": volume, "limits": []}
for name, m in cases.items():
    out["limits"].append({"case": name, "events_counted": m, "limit_90_per_gpc3_yr": round(rate(m), -3), "limit_95_per_gpc3_yr": round(rate(m, .95), -3), "limit_90_by_sky_volume_per_gpc3_yr": round(upper(m) / volume, -3)})
    print(f"{name}: N = {m}: < {rate(m):,.0f} (90%), < {rate(m, .95):,.0f} (95%) per Gpc^3 and year; by sky volume < {upper(m) / volume:,.0f} (90%)")
json.dump(out, open(os.path.join(HERE, "limits.json"), "w"), indent=1)

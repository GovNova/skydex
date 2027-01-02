"""Restflaeche der zwei widerlegten Kandidaten, aus den mitgelieferten ZTF-Bildern (Tag -3 bis +10), mit den eingefrorenen Messfunktionen.
Naeherung: kein eigener Nullpunkt aus den ruhigen Naechten (dafuer fehlen hier die Bilder). Das amtliche Urteil ist das vom Mac.
Aufruf: python3 restflaeche.py <Ordner ztf mit Programmen> <Ordner ztf_images>"""
import sys, csv, json, os, math; sys.dont_write_bytecode = True
Z, B = sys.argv[1:3]; sys.path.insert(0, Z)
import numpy as np, search_images as si, query_ztf_images as qi, evaluate as ev
P = si.P; A = si.A; tmp = "ztf_rest_area_images"; os.makedirs(tmp, exist_ok=True); gx, gy = si.grid()
T = {r["name"]: r for r in csv.DictReader(open(os.path.join(Z, "targets.csv")))}
for n in ("J0813+2239", "J1829+5020"):
    t0, Tm, ra, dec = (float(T[n][k]) for k in ("peak_mjd", "T_peak", "ra_deg", "dec_deg")); o = os.path.join(tmp, n); os.makedirs(o, exist_ok=True)
    R = [r for r in csv.DictReader(open(os.path.join(B, n, "index.csv"))) if r["state"] == "ok" and os.path.exists(os.path.join(B, n, r["file"] + "_diff.fits")) and os.path.exists(os.path.join(B, n, r["file"] + "_psf.fits"))]
    for r in R:
        for e in ("_diff.fits", "_psf.fits"):
            if not os.path.exists(os.path.join(o, r["file"] + e)): os.symlink(os.path.join(B, n, r["file"] + e), os.path.join(o, r["file"] + e))
    with open(os.path.join(o, "index.csv"), "w", newline="") as f: w = csv.DictWriter(f, R[0]); w.writeheader(); w.writerows(R)
    qi.OUT = tmp; X, D = si.read(n, ra, dec, {"": (0, 0)}); F, E = D[""]; m = P["colour_margin_mag"]; out = {}; print("==", n, "Bilder", len(X), "Ausgeschlossene Flaeche je Nacht (Abfall 1 mag im Kernfenster, sonst Abklingzeit 1,5 Tage):")
    for g in si.group(X, list(range(len(X)))):
        day = np.mean([X[i]["mjd"] for i in g]) - t0; fl = X[g[0]]["filt"]
        if not -.3 < day < 4: continue
        f, e = si.wmean(F[g], E[g]); ab = 1.0 if day <= 1 else 1.0857 * day / 1.5; need = ev.flux(Tm + ab + m[fl]); q = f / e; ok = (need >= 8 * e) & (abs(q) < 5); hi = need >= 8 * e
        print("  Tag %+.2f %s n %d  erwartet %.1f Sigma (Median), ausgeschlossen %.3f, tief genug %.3f, hoechstes S/N %.1f bei Ost %.1f Nord %.1f, tiefstes %.1f" % (day, fl, len(g), np.nanmedian(need / e), ok.mean(), hi.mean(), np.nanmax(q), gx[np.nanargmax(q)], gy[np.nanargmax(q)], np.nanmin(q))); out[(round(day, 2), fl)] = (ok, q, need / e)
    core = np.any([v[0] for k, v in out.items() if k[0] <= 1], 0); alle = np.any([v[0] for v in out.values()], 0); print("  Kernfenster zusammen %.3f, mit spaeteren Naechten %.3f" % (core.mean(), alle.mean()))
    r = ~core; x, y = gx[r], gy[r]; todo = np.ones(len(x), bool); k = 0
    while todo.any():
        s = np.zeros(len(x), bool); s[np.flatnonzero(todo)[0]] = True
        while True:
            z = todo & (np.min(np.hypot(x[:, None] - x[s][None], y[:, None] - y[s][None]), 1) <= .8)
            if (z == s).all(): break
            s = z
        todo &= ~s; idx = np.flatnonzero(r)[s]; i = idx[np.argmin(np.hypot(gx[idx] - x[s].mean(), gy[idx] - y[s].mean()))]
        if s.sum() >= 8: print("  Rest %d Punkte (%.2f %% der Flaeche) um Ost %.1f Nord %.1f = %.5f %+.5f, Abstand vom Ort %.1f; S/N dort: %s" % (s.sum(), 100 * s.sum() / len(gx), x[s].mean(), y[s].mean(), *si.sky(ra, dec, x[s].mean(), y[s].mean()), math.hypot(x[s].mean(), y[s].mean()), {"%+.2f%s" % a: "%.1f bis %.1f (erw. %.0f)" % (np.nanmin(v[1][idx]), np.nanmax(v[1][idx]), np.nanmedian(v[2][idx])) for a, v in out.items()}))

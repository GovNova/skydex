"""Waehlt bekannte Ausbrueche allein nach ZTF-Meldungen und TESS-Messzeiten aus, ohne Blick auf Suchergebnisse.
Aufruf: python3 kontrollen_waehlen.py SEKTOR ORDNER_MIT_BTSBOT_CSV    schreibt kontrollen_sSEKTOR.csv"""
import sys, os, glob, json, csv
import numpy as np, pandas as pd
import laden
HIER = os.path.dirname(os.path.abspath(__file__)); CFG = json.load(open(os.path.join(HIER, "einstellungen.json")))
MAG = 18.5; RUHE = 30; ABFALL = 0.5; ANSTIEG = 4; ABSTAND = 1.0
sek = int(sys.argv[1]); d = pd.concat([pd.read_csv(f, usecols=["objectId", "ra", "dec", "jd", "magpsf", "fid", "isdiffpos"]) for f in glob.glob(sys.argv[2] + "/**/*.csv", recursive=True)])
d["t"] = d.jd - 2457000; d["pos"] = d.isdiffpos.astype(str).str.lower().isin(["true", "t", "1"])
netz = laden.Netz(8); P = d.groupby("objectId")[["ra", "dec"]].median(); aus = []; zahl = dict(im_feld=0, hell=0, ruhig_davor=0, nie_dunkler=0, steigt_und_faellt=0, tess_misst=0)
for k in (1, 2, 3, 4):
    for c in (1, 2, 3, 4):
        i = laden.chip_info(CFG, netz, sek, k, c); w = i["wcs"]; t, _ = laden.bin_zeiten(i); v = P.values; m = w.all_pix2world([[1068, 1024]], 0)[0]
        co = np.sin(np.radians(v[:, 1])) * np.sin(np.radians(m[1])) + np.cos(np.radians(v[:, 1])) * np.cos(np.radians(m[1])) * np.cos(np.radians(v[:, 0] - m[0]))
        n = np.where(co > np.cos(np.radians(9)))[0]
        if not len(n): continue
        xy = w.all_world2pix(v[n], 0, quiet=True); ok = (xy[:, 0] > 54) & (xy[:, 0] < 2080) & (xy[:, 1] > 10) & (xy[:, 1] < 2036)
        for j in n[ok]:
            e = d[d.objectId == P.index[j]].sort_values("t"); inn = e[(e.t > t[0]) & (e.t < t[-1]) & e.pos]
            if len(inn) < 1: continue
            zahl["im_feld"] += 1; pk = inn.loc[inn.magpsf.idxmin()]; t1 = inn.t.iloc[0]
            if pk.magpsf >= MAG: continue
            zahl["hell"] += 1
            vor = e[(e.t < t1)]
            if t1 - t[0] < ABSTAND or (len(vor) and t1 - vor.t.iloc[-1] < RUHE): continue
            zahl["ruhig_davor"] += 1
            if (~e.pos).any(): continue                       # je dunkler als im Vergleichsbild: gewoehnlicher Veraenderlicher
            zahl["nie_dunkler"] += 1
            nach = e[(e.t > pk.t + 1) & (e.t < pk.t + 12) & (e.fid == pk.fid) & e.pos]
            if pk.t - t1 > ANSTIEG or not len(nach) or nach.magpsf.max() - pk.magpsf < ABFALL: continue
            zahl["steigt_und_faellt"] += 1
            da = lambda a, b: ((t > a) & (t < b)).sum() * laden.BIN / (b - a)
            if da(pk.t - 3, pk.t) < .6 or da(pk.t, pk.t + 2) < .6: continue        # TESS muss durchgehend messen
            zahl["tess_misst"] += 1
            aus.append(dict(name=P.index[j], kam=k, ccd=c, ra=round(v[j, 0], 5), dec=round(v[j, 1], 5), mag=round(pk.magpsf, 2), t_erste=round(t1, 2), t_hell=round(pk.t, 2), n=len(inn), passend="ja"))
print(zahl, "ZTF-Daten bis", d.t.max())
with open(os.path.join(HIER, f"kontrollen_s{sek}.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, ["name", "kam", "ccd", "ra", "dec", "mag", "t_erste", "t_hell", "n", "passend"]); w.writeheader(); w.writerows(aus)
for a in aus: print(a)

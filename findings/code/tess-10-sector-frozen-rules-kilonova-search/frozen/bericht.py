"""Bericht: Tabelle, Kennzahlen und je Kandidat eine Seite. Kuenstliche Signale werden blind daruntergemischt."""
import os, json, csv, shutil
import numpy as np
import laden, suchen

ZU_HELL = -17.5      # AT 2017gfo erreichte etwa -15,8; noch hellere Ausschlaege koennen keine Kilonova in dieser Galaxie sein


def himmel(cfg, netz, sektor, k, c, px, py, cy, cx):
    w = laden.chip_info(cfg, netz, sektor, k, c)["wcs"]
    return w.all_pix2world([[round(px) - 7 + cx, round(py) - 7 + cy]], 0)[0]


def seite(pfad, b, chip, x, titel):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    tr, (d, Q) = suchen.suche(b, chip); t = chip.t; y0, x0 = x["y"], x["x"]
    f = suchen._G[suchen._ORTE.index((y0, x0))] @ d.reshape(-1, chip.nt)
    an, ab = suchen.FORMEN[x["form"]]
    fig, ax = plt.subplots(2, 3, figsize=(12, 7)); gs = ax[0, 0].get_gridspec()
    for a in ax[0]: a.remove()
    L = fig.add_subplot(gs[0, :]); L.plot(t - x["t0"], f, ".", ms=3, color="#444"); v = suchen._beste_form(f, Q, t, x["t0"])
    L.plot(t - x["t0"], v, color="#c33", lw=1); L.axvline(0, color="#999", lw=.6); L.set_xlabel("Tage seit dem hellsten Punkt"); L.set_ylabel("Helligkeitszunahme (e-/s)"); L.set_title(titel)
    Z = [("vorher", (t > x["t0"] - an - 2.5) & (t < x["t0"] - an)), ("beim hellsten Punkt", (t > x["t0"] - .2) & (t < x["t0"] + .8)), ("2 bis 5 Tage danach", (t > x["t0"] + 2) & (t < x["t0"] + 5))]
    n = d[:, :, Z[0][1]].mean(2) if Z[0][1].any() else 0; m = 3 * np.std(d[:, :, Z[1][1]].mean(2)) + 1e-6
    for a, (nm, s) in zip(ax[1], Z):
        a.imshow(d[:, :, s].mean(2) - (n if nm != "vorher" else 0) if s.any() else np.zeros((15, 15)), origin="lower", cmap="RdBu_r", vmin=-m, vmax=m); a.plot(x["cx"], x["cy"], "o", mfc="none", mec="k", ms=16); a.set_title(nm)
    fig.tight_layout(); fig.savefig(pfad, dpi=80); plt.close(fig)


def schreibe(cfg, hier, sektor, erg, kat, netz):
    p = laden.ordner(cfg, f"ergebnis_s{sektor:04d}"); s = os.path.join(p, "seiten"); shutil.rmtree(s, ignore_errors=True); os.makedirs(s)
    erg = [e for e in erg if e]; rg = np.random.default_rng(cfg["saat"]); K = []; hell = 0
    for e in erg:
        for x in e["treffer"]:
            if x["gruende"]: continue
            ra, de = himmel(cfg, netz, sektor, e["kam"], e["ccd"], x["px"], x["py"], x["cy"], x["cx"]); g = x["kat"]; mpc = float(kat["DistMpc"][g])
            if x["mag"] - 5 * np.log10(mpc) - 25 < ZU_HELL: hell += 1; continue
            K.append(dict(kam=e["kam"], ccd=e["ccd"], ra=round(float(ra), 5), dec=round(float(de), 5), galaxie=str(kat["objname"][g]), entfernung_mpc=round(mpc, 1),
                          magnitude=round(x["mag"], 2), absolut=round(x["mag"] - 5 * np.log10(mpc) - 25, 1), zeit_btjd=round(x["t0"], 2), staerke=round(x["snr"], 1), abstand_bogensek=round(x["abstand"] * 21), _x=x, _b=None))
    K.sort(key=lambda a: -a["staerke"]); einzeln = []          # zwei Galaxien, dieselbe Quelle: nur einmal zeigen
    for a in K:
        if not any(abs(a["zeit_btjd"] - b["zeit_btjd"]) < .5 and np.hypot((a["ra"] - b["ra"]) * np.cos(np.radians(a["dec"])), a["dec"] - b["dec"]) < 30 / 3600 for b in einzeln): einzeln.append(a)
    K = einzeln
    alle = [(e, w) for e in erg for w in e["kuenstlich"]]
    gef = [(e, w) for e, w in alle if w["treffer"] and not w["treffer"]["gruende"]]
    mix = [gef[i] for i in rg.choice(len(gef), min(len(gef), max(5, len(K))), replace=False)] if gef else []
    auf = [("echt", k) for k in K] + [("kuenstlich", m) for m in mix]; o = rg.permutation(len(auf)); schl = {}; cache = {}
    ort = lambda j: (auf[j][1]["kam"], auf[j][1]["ccd"]) if auf[j][0] == "echt" else (auf[j][1][0]["kam"], auf[j][1][0]["ccd"])
    for nr, j in sorted(enumerate(o, 1), key=lambda a: ort(a[1])):      # Seitennummer zufaellig, gezeichnet Chip fuer Chip
        art, v = auf[j]; kc = ort(j)
        if kc not in cache:
            D = laden.lies_chip(cfg, sektor, *kc); cache = {kc: (D, suchen.Chip(D["bild"], D["zeit"]))}
        D, C = cache[kc]
        if art == "echt": b, x = D["bild"][v["_x"]["i"]], v["_x"]; v["seite"] = nr
        else:
            w = v[1]; b, _ = suchen.einsetzen(D["bild"][w["i"]], C, np.random.default_rng([w["saat"], w["i"], w["nr"]])); x = w["treffer"]
        schl[int(nr)] = art; seite(os.path.join(s, f"seite_{nr:03d}.png"), b, C, x, f"Seite {nr}")
    json.dump(schl, open(os.path.join(p, "schluessel_erst_nach_dem_ansehen_oeffnen.json"), "w"), indent=1)
    felder = ["seite", "kam", "ccd", "ra", "dec", "galaxie", "entfernung_mpc", "magnitude", "absolut", "zeit_btjd", "staerke", "abstand_bogensek"]
    with open(os.path.join(p, "kandidaten.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, felder, extrasaction="ignore"); w.writeheader(); w.writerows(K)
    Z = [f"Sektor {sektor}: {sum(e['geprueft'] for e in erg)} Galaxien geprueft, {sum(len(e['treffer']) for e in erg)} Ausschlaege, {len(K)} Kandidaten", f"Weitere {hell} waren zu hell fuer eine Kilonova in ihrer Galaxie (vermutlich Sterne der Milchstrasse).", "", "Kuenstliche Kilonovae (Magnitude, Anzahl, gefunden, nach allen Pruefungen):"]
    for a in np.arange(15.5, 19, .5):
        q = [w for _, w in alle if a <= w["mag"] < a + .5]
        if q: Z.append(f"  {a:.1f} bis {a+.5:.1f}   {len(q):4d}   {sum(bool(w['treffer']) for w in q)/len(q):4.0%}   {sum(bool(w['treffer']) and not w['treffer']['gruende'] for w in q)/len(q):4.0%}")
    Z += ["", "Je Chip: Galaxien, Quote der kuenstlichen Signale von Magnitude 16 bis 17,5, Zeit mit starkem Streulicht:"]
    for e in erg:
        q = [bool(w["treffer"] and not w["treffer"]["gruende"]) for w in e["kuenstlich"] if 16 <= w["mag"] < 17.5]
        Z.append(f"  Kamera {e['kam']} Chip {e['ccd']}   {e['geprueft']:4d}   {np.mean(q) if q else 0:4.0%}   {e['streulicht']:4.0%}" + ("   Rand abgezogen" if e["korrigiert"] else ""))
    kl = os.path.join(hier, f"kontrollen_s{sektor}.csv"); kt = {x["name"]: x for x in csv.DictReader(open(kl, encoding="utf-8"))} if os.path.exists(kl) else {}
    Z += ["", "Bekannte Ausbrueche (Liste stand vorher fest):"]
    for e in erg:
        for n, v in e["kontrollen"].items():
            i = kt.get(n, {}); a, bb = float(i.get("t_erste", 0)) - 3, float(i.get("t_hell", 0)) + 1.5
            h = [x for x in v or [] if a < x["t0"] < bb and np.hypot(x["cy"] - 7, x["cx"] - 7) < 1.6]
            u = "bestanden" if any(not x["gruende"] for x in h) else ("gefunden, aber aussortiert: " + "; ".join(h[0]["gruende"]) if h else "nicht gefunden")
            Z.append(f"  {n}  ZTF-Magnitude {i.get('mag')}  passende Form laut ZTF: {i.get('passend')}  {u}")
    open(os.path.join(p, "zusammenfassung.txt"), "w", encoding="utf-8").write("\n".join(Z) + "\n"); print("\n".join(Z), flush=True)
    json.dump(erg, open(os.path.join(p, "alles.json"), "w"), default=float)
    return p

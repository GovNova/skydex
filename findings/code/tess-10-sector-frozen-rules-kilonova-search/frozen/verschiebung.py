"""Fester Schritt der Beurteilung: 1. Bleibt nach Abzug einer Bildverschiebung ein Aufleuchten mit Kilonova-Form uebrig?
2. Zeigen viele Galaxien des Chips zur selben Zeit dasselbe?
Aufruf nach dem Lauf:  python3 verschiebung.py SEKTOR      prueft alle Kandidaten des Sektors"""
import sys, os, json
import numpy as np
import laden, suchen

RADIUS = 4                 # Bildpunkte um den Ort, die verglichen werden
VOR, NACH = 3., 5.         # Tage um den hellsten Punkt
ABKLINGEN = (1.5, 3., 5.)  # Tage
P_SIGNAL, P_RUHE = 5, 95   # erklaert nur unter dem 5-%-Wert eingesetzter Signale und hoechstens beim 95-%-Wert ohne Signal
MIND_ZEITEN = 20           # so viele andere Zeitpunkte muessen zum Eichen da sein

VIELE, GLEICH_STARK = .25, .10   # Anteil der Galaxien mit auffaelligem Aufleuchten zur selben Zeit (Zufall: 5 %), Anteil mindestens gleich starker
STICHPROBE = 60            # Galaxien des Chips, gleichmaessig verteilt


def pruefe(b, t, x):
    """b: Ausschnitt, t: Zeiten, x: Treffer (t0, cy, cx, fluss). Ergebnis: Urteil und Messwerte."""
    yy, xx = suchen.yy, suchen.xx; g = np.hypot(yy - x["cy"], xx - x["cx"]) <= RADIUS
    d = b - np.median(b[suchen.RAND], 0); gy, gx = np.gradient(np.median(d, 2)); p = suchen.psf(x["cy"] - 7, x["cx"] - 7)
    # Je Zeitpunkt: Bild = Stern am Ort + Verschiebung des ruhigen Bilds + Himmel. L ist das Sternlicht.
    L = np.linalg.pinv(np.column_stack([p[g], gy[g], gx[g], np.ones(g.sum())]))[0] @ d[g]
    def staerke(L, z):
        w = (t > z - VOR) & (t < z + NACH); u = t[w]
        if (u < z - .5).sum() < 6 or ((u >= z) & (u < z + 1.5)).sum() < 12: return None
        best = None
        for ab in ABKLINGEN:
            A = np.column_stack([suchen.form(u, z, .5, ab), np.ones(len(u)), u - z]); c = np.linalg.lstsq(A, L[w], rcond=None)[0]; r = ((L[w] - A @ c) ** 2).sum()
            if best is None or r < best[0]: best = (r, c[0])
        return float(best[1])
    s0 = staerke(L, x["t0"]); ruhe, signal = [], []
    for z in np.arange(t[0] + 1, t[-1] - .5, .25):
        if abs(z - x["t0"]) < 5: continue
        r = staerke(L, z)
        if r is not None: ruhe.append(r); signal.append(staerke(L + x["fluss"] * suchen.form(t, z, .5, 3.), z))
    if s0 is None or len(ruhe) < MIND_ZEITEN: return dict(urteil="nicht pruefbar", zeiten=len(ruhe))
    s, r = float(np.percentile(signal, P_SIGNAL)), float(np.percentile(ruhe, P_RUHE)); w = dict(sternlicht=s0, erwartet=x["fluss"], signal_5=s, ruhe_95=r, zeiten=len(ruhe))
    if s <= r: return dict(urteil="nicht pruefbar", **w)
    return dict(urteil="erklaert: nach Abzug der Verschiebung kein Aufleuchten" if s0 < s and s0 <= r else "nicht durch Verschiebung erklaert", **w)


def umgebung(D, x):
    """Anteil der Galaxien des Chips, die zur Zeit des Kandidaten ueber ihrem eigenen 95-%-Wert liegen, und Anteil mindestens gleich starker."""
    t, B = D["zeit"], D["bild"]; kraft = lambda w: w["sternlicht"] / max(w["ruhe_95"], .3)
    k = pruefe(B[x["i"]] if "bild" not in x else x["bild"], t, x)
    if "sternlicht" not in k: return dict(urteil="nicht pruefbar")
    n = [j for j in np.unique(np.linspace(0, len(B) - 1, STICHPROBE).astype(int)) if j != x["i"] and np.isfinite(B[j]).all()]
    v = [pruefe(B[j], t, dict(t0=x["t0"], cy=7., cx=7., fluss=100.)) for j in n]; v = np.array([kraft(w) for w in v if "sternlicht" in w])
    if len(v) < 15: return dict(urteil="nicht pruefbar", galaxien=len(v))
    a, c = float((v > 1).mean()), float((v >= kraft(k)).mean())
    return dict(urteil="erklaert: Stoerung auf dem ganzen Chip" if a > VIELE and c > GLEICH_STARK else "keine Stoerung des ganzen Chips", auffaellig=a, gleich_stark=c, galaxien=len(v))


if __name__ == "__main__":
    hier = os.path.dirname(os.path.abspath(__file__)); cfg = json.load(open(os.path.join(hier, "einstellungen.json"))); sek = int(sys.argv[1]); import bericht
    kat = np.load(os.path.join(hier, "galaxien_100mpc.npz"))["DistMpc"]
    for e in json.load(open(os.path.join(cfg["laufwerk"], cfg["ordner"], f"ergebnis_s{sek:04d}", "alles.json"))):
        K = [x for x in e["treffer"] if not x["gruende"] and x["mag"] - 5 * np.log10(float(kat[x["kat"]])) - 25 >= bericht.ZU_HELL]
        if K: D = laden.lies_chip(cfg, sek, e["kam"], e["ccd"])
        for x in K: print(f"Kamera {e['kam']} Chip {e['ccd']} BTJD {x['t0']:.2f}:", {k: round(v, 2) if isinstance(v, float) else v for k, v in pruefe(D["bild"][x["i"]], D["zeit"], x).items()}, {k: round(v, 2) if isinstance(v, float) else v for k, v in umgebung(D, x).items()})

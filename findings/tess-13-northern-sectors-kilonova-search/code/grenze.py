"""Obergrenze der Kilonova-Rate. Aufruf: python3 grenze.py N alles.json [alles.json ...]   (N = offene Kandidaten)"""
import sys, os, json
import numpy as np
U = {0: 2.303, 1: 3.890, 2: 5.322, 3: 6.681, 4: 7.994, 5: 9.275}   # 90 %, einseitig (Poisson)
M_T = -15.8            # hoechste TESS-Helligkeit von AT 2017gfo
M_K = -23.4            # eine Galaxie wie die Milchstrasse im K-Band
DICHTE = 1.16e7        # solche Galaxien je Gpc^3; beide Werte wie in frueheren Skydex-Beitraegen
HIER = os.path.dirname(os.path.abspath(__file__))


def summe(erg, kat):
    """Milchstrassen-Galaxien mal Jahre mal gefundener Anteil. Galaxien ohne K-Helligkeit zaehlen nicht mit."""

    r = roh = 0.; kanten = np.arange(15.5, 19.01, .5)
    for kam in sorted({e["kam"] for e in erg}):
        t = [e for e in erg if e["kam"] == kam]; w = [x for e in t for x in e["kuenstlich"]]; q = []
        for a in kanten[:-1]:
            z = [bool(x["treffer"] and not x["treffer"]["gruende"]) for x in w if a <= x["mag"] < a + .5]; q.append(np.mean(z) if len(z) >= 20 else 0.)
        for e in t:
            jahre = sum(b - a for a, b in e["stuecke"]) / 365.25; i = np.array(e["galaxien"]); D = kat["DistMpc"][i].astype(float)
            L = np.nan_to_num(10 ** (-.4 * (kat["m_Ks"][i] - 5 * np.log10(D) - 25 - M_K))); m = M_T + 5 * np.log10(D) + 25
            j = np.clip(np.digitize(m, kanten) - 1, 0, len(q) - 1); p = np.where(m < 19, np.array(q)[j], 0)
            r += float((L * p).sum() * jahre); roh += float(L.sum() * jahre)
    return r, roh


if __name__ == "__main__":
    n = int(sys.argv[1]); k = np.load(os.path.join(HIER, "galaxien_100mpc.npz")); kat = {a: k[a] for a in k.files}
    s = [summe(json.load(open(f)), kat) for f in sys.argv[2:]]; e = sum(a for a, _ in s)
    print(f"Beobachtet: {sum(b for _, b in s):.1f} Milchstrassen-Jahre, davon wirksam {e:.1f}")
    print(f"Obergrenze (90 %, {n} offene Kandidaten): {U[n] / e * DICHTE:,.0f} pro Gpc^3 und Jahr")

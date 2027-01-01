"""Laden: holt kleine Ausschnitte um Galaxien aus den oeffentlichen TESS-Daten und speichert sie verkleinert."""
import os, sys, time, json, shutil, warnings
import numpy as np
import requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings("ignore")

BASIS = "https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/mast/"
W = 15                      # Kantenlaenge eines Ausschnitts in Bildpunkten
BIN = 2 / 24                # Zeitschritt nach dem Verkleinern: 2 Stunden
BLOCK = 12                  # Galaxien je Block
STREU_HOCH = 20             # starkes Streulicht: Rand ueber dem 20-Fachen seiner ueblichen Schwankung ...
STREU_ANTEIL = 0.03         # ... in mehr als 3 % der Zeit (Median ueber die Ausschnitte des Chips)
_y, _x = np.mgrid[:W, :W]; RAND = np.hypot(_y - W // 2, _x - W // 2) > 6.2


class Halt(Exception):
    """Sauberer Stopp mit verstaendlicher Meldung."""


def melde(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def pruefe_platz(cfg):
    lw = cfg["laufwerk"]
    if not os.path.isdir(lw) or (cfg.get("muss_eigenes_laufwerk_sein", True) and not os.path.ismount(lw)):
        raise Halt(f"Das Laufwerk {lw} ist nicht da. Bitte anschliessen und denselben Befehl noch einmal starten. "
                   "Es wurde nichts auf die interne Platte geschrieben.")
    frei = shutil.disk_usage(lw).free / 1e9
    if frei < cfg["mindestens_frei_gb"]:
        raise Halt(f"Auf {lw} sind nur noch {frei:.0f} GB frei, noetig sind {cfg['mindestens_frei_gb']} GB. Angehalten.")
    return frei


def ordner(cfg, *teile):
    pruefe_platz(cfg)
    p = os.path.join(cfg["laufwerk"], cfg["ordner"], *teile)
    os.makedirs(p, exist_ok=True)
    return p


def speichere(cfg, pfad, **felder):
    """Erst unter anderem Namen schreiben, dann umbenennen: nie halbe Dateien."""
    pruefe_platz(cfg)
    tmp = pfad + ".teil"
    with open(tmp, "wb") as f:
        np.savez_compressed(f, **felder)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, pfad)


class Netz:
    def __init__(self, n):
        self.s = requests.Session()
        self.s.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=n + 2))
        self.pool = ThreadPoolExecutor(n)
        self.bytes = 0

    def teil(self, url, a, n):
        warte, grund = 2, ""
        for versuch in range(9):       # zusammen gut 8 Minuten Geduld
            try:
                r = self.s.get(url, headers={"Range": f"bytes={a}-{a+n-1}"}, timeout=(15, 90))
                if r.status_code == 206 and len(r.content) == n:
                    self.bytes += n
                    return r.content
                grund = f"Antwort {r.status_code}"
                if r.status_code in (403, 404):
                    break
            except requests.RequestException as e:
                grund = type(e).__name__
            if versuch < 8:
                time.sleep(warte * (0.8 + 0.4 * np.random.rand())); warte = min(warte * 2, 120)
        raise Halt(f"Das TESS-Archiv liefert gerade nicht ({grund}). Fertige Bloecke bleiben erhalten. "
                   "Bitte spaeter denselben Befehl noch einmal starten.")


def _kopf(netz, url, a):
    txt = b""
    while True:
        b = netz.teil(url, a, 2880); txt += b; a += 2880
        if any(b[j:j+80].rstrip() == b"END" for j in range(0, 2880, 80)):
            return fits.Header.fromstring(txt.decode("ascii")), a


def chip_info(cfg, netz, sektor, kam, ccd):
    """Zeiten, Qualitaet und Himmelslage eines Chips (wird gespeichert)."""
    p = os.path.join(ordner(cfg, f"s{sektor:04d}", f"k{kam}c{ccd}"), "chip.npz")
    url = BASIS + f"tess-s{sektor:04d}-{kam}-{ccd}-cube.fits"
    if not os.path.exists(p):
        _, a = _kopf(netz, url, 0)
        h1, daten = _kopf(netz, url, a)
        n = [h1[f"NAXIS{k}"] for k in range(1, 5)]          # 2, Zeit, Spalten, Zeilen
        gr = int(np.prod(n, dtype=np.int64)) * 4
        h2, a = _kopf(netz, url, daten + ((gr + 2879) // 2880) * 2880)
        L = h2["NAXIS1"] * h2["NAXIS2"]
        roh = netz.teil(url, a, L) + b"\0" * (-L % 2880)
        t = fits.BinTableHDU.fromstring(h2.tostring().encode() + roh).data
        zeit = (np.array(t["TSTART"], float) + np.array(t["TSTOP"], float)) / 2
        q = np.array(t["DQUALITY"], int)
        ok = np.where((q == 0) & np.isfinite(np.array(t["CRVAL1"], float)))[0]
        wk = [k for k in t.names if k in ("CRVAL1", "CRVAL2", "CRPIX1", "CRPIX2") or k[:3] in ("CD1", "CD2", "AP_", "BP_") or (k[:2] in ("A_", "B_") and k[-4:] != "DMAX")]
        g = ok[np.all([np.isfinite(np.array(t[k][ok], float)) for k in wk], 0)]      # nur Aufnahmen mit vollstaendiger Lage
        if not len(g): raise Halt(f"Kamera {kam}, Chip {ccd}: keine Aufnahme mit vollstaendiger Himmelslage.")
        z = t[g[np.abs(g - ok[len(ok) // 2]).argmin()]]
        w = {}
        for k in t.names:
            if k in ("CTYPE1", "CTYPE2", "RADESYS"): w[k] = str(z[k])
            elif k in ("CRVAL1", "CRVAL2", "CRPIX1", "CRPIX2", "EQUINOX") or k[:3] in ("CD1", "CD2") or \
                    (k[:2] in ("A_", "B_") and k[-4:] != "DMAX") or k[:3] in ("AP_", "BP_"):
                w[k] = float(z[k]) if "ORDER" not in k else int(z[k])
        speichere(cfg, p, zeit=zeit, q=q, n=np.array(n), daten=np.int64(daten), wcs=json.dumps(w))
    d = np.load(p)
    h = fits.Header(); h["NAXIS"] = 2; h["NAXIS1"], h["NAXIS2"] = 2136, 2078
    for k, v in json.loads(str(d["wcs"])).items(): h[k] = v
    return dict(url=url, zeit=d["zeit"], q=d["q"], n=d["n"], daten=int(d["daten"]), wcs=WCS(h))


def breite(ra, de):
    """Abstand zur Ebene der Milchstrasse in Grad."""
    r, d, p, q = np.radians(ra), np.radians(de), np.radians(192.85948), np.radians(27.12825)
    return np.abs(np.degrees(np.arcsin(np.sin(d) * np.sin(q) + np.cos(d) * np.cos(q) * np.cos(r - p))))


def galaxien_auf_chip(info, kat, max_mpc, min_breite=0):
    """Galaxien, deren ganzer Ausschnitt auf dem Chip liegt. Gleiche Bildpunkte nur einmal."""
    k = np.where((kat["DistMpc"].astype(float) <= max_mpc) & (breite(kat["ra"].astype(float), kat["dec"].astype(float)) >= min_breite))[0]
    ra, de = kat["ra"][k].astype(float), kat["dec"][k].astype(float)
    mr, md = info["wcs"].all_pix2world([[1068, 1024]], 0)[0]
    c = np.sin(np.radians(de)) * np.sin(np.radians(md)) + \
        np.cos(np.radians(de)) * np.cos(np.radians(md)) * np.cos(np.radians(ra - mr))
    nah = c > np.cos(np.radians(10)); k = k[nah]
    if not len(k): return k, np.zeros((0, 2))
    xy = info["wcs"].wcs_world2pix(np.c_[ra[nah], de[nah]], 0)      # grob, dann genau
    g = (np.abs(xy[:, 0] - 1068) < 1300) & (np.abs(xy[:, 1] - 1024) < 1300); k, xy = k[g], xy[g]
    if not len(k): return k, np.zeros((0, 2))
    xy = info["wcs"].all_world2pix(np.c_[kat["ra"][k].astype(float), kat["dec"][k].astype(float)], 0, quiet=True)
    r = W // 2 + 1
    g = np.isfinite(xy).all(1) & (xy[:, 0] > 44 + r) & (xy[:, 0] < 2091 - r) & (xy[:, 1] > r) & (xy[:, 1] < 2047 - r)
    k, xy = k[g], xy[g]
    o = np.argsort(kat["DistMpc"][k].astype(float), kind="stable"); k, xy = k[o], xy[o]
    ges, halt = set(), []
    for i, (x, y) in enumerate(xy):
        z = (int(x // 2), int(y // 2))
        if z not in ges: ges.add(z); halt.append(i)
    return k[halt], xy[halt]


def _raster(info):
    gut = info["q"] == 0
    z = info["zeit"]; nr = np.floor((z - z[0]) / BIN).astype(int)
    u, inv, anz = np.unique(nr[gut], return_inverse=True, return_counts=True)
    soll = np.median(anz); behalten = anz >= 0.5 * soll
    return gut, inv, anz, behalten


def lade_block(netz, info, xy):
    T, sp = int(info["n"][1]), int(info["n"][2]); zeile = sp * T * 8
    gut, inv, anz, beh = _raster(info); h = W // 2
    auf = []
    for x, y in xy:
        c0, r0 = int(round(x)) - h, int(round(y)) - h
        auf.append([netz.pool.submit(netz.teil, info["url"], info["daten"] + (r0 + k) * zeile + c0 * T * 8, W * T * 8)
                    for k in range(W)])
    aus = np.empty((len(xy), W, W, int(beh.sum())), "f4")
    for i, f in enumerate(auf):
        for k, x in enumerate(f):
            a = np.frombuffer(x.result(), ">f4").reshape(W, T, 2)[:, gut, 0].astype("f8")
            f[k] = None
            s = np.zeros((W, len(anz)))
            for j in range(W): s[j] = np.bincount(inv, a[j], len(anz))
            aus[i, k] = (s / anz)[:, beh]
    return aus


def bin_zeiten(info):
    gut, inv, anz, beh = _raster(info)
    return (np.bincount(inv, info["zeit"][gut]) / anz)[beh], anz[beh]


def _randverlauf(bild):
    r = np.median(bild[:, RAND], 1); return r - np.median(r, 1, keepdims=True)


def streulicht(bild):
    """Anteil der Zeit mit starkem Streulicht auf diesem Chip, dazu die betroffenen Zeitschritte."""
    r = _randverlauf(bild); m = 1.4826 * np.median(np.abs(r), 1, keepdims=True) + 1e-6
    return float(np.nanmedian((np.abs(r) > STREU_HOCH * m).mean(1))), np.nanmedian(np.abs(r) / m, 0) > STREU_HOCH


def randabzug(bild):
    """Zieht von jedem Ausschnitt den Helligkeitsverlauf seines Rands ab."""
    return (bild - _randverlauf(bild)[:, None, None]).astype("f4")


def lade_chip(cfg, netz, kat, sektor, kam, ccd, nach_block=None):
    info = chip_info(cfg, netz, sektor, kam, ccd)
    k, xy = galaxien_auf_chip(info, kat, cfg["max_mpc"], cfg.get("min_breite", 0))
    if cfg.get("max_galaxien_je_chip"): k, xy = k[:cfg["max_galaxien_je_chip"]], xy[:cfg["max_galaxien_je_chip"]]
    if len(k) < 10: return 0          # zu wenige, um Stoerungen des Chips zu erkennen
    d = ordner(cfg, f"s{sektor:04d}", f"k{kam}c{ccd}"); zeit, anz = bin_zeiten(info)
    nb = (len(k) + BLOCK - 1) // BLOCK
    for b in range(nb):
        p = os.path.join(d, f"block_{b:04d}.npz")
        if not os.path.exists(p):
            s = slice(b * BLOCK, (b + 1) * BLOCK)
            speichere(cfg, p, bild=lade_block(netz, info, xy[s]), idx=k[s], xy=xy[s], zeit=zeit, anz=anz)
        if nach_block: nach_block(b + 1, nb)
    return len(k)


def lies_chip(cfg, sektor, kam, ccd):
    d = os.path.join(cfg["laufwerk"], cfg["ordner"], f"s{sektor:04d}", f"k{kam}c{ccd}")
    f = sorted(x for x in os.listdir(d) if x.startswith("block_") and x.endswith(".npz"))
    if not f: return None
    t = [np.load(os.path.join(d, x)) for x in f]
    bild = np.concatenate([x["bild"] for x in t]); (streu, wann) = streulicht(bild); korr = streu > STREU_ANTEIL
    if korr: bild = randabzug(bild)
    return dict(bild=bild, streulicht=streu, korrigiert=korr, streuzeit=wann if korr else np.zeros(len(wann), bool), idx=np.concatenate([x["idx"] for x in t]),
                xy=np.concatenate([x["xy"] for x in t]), zeit=t[0]["zeit"], anz=t[0]["anz"])

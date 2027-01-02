"""Sterne: holt helle Milchstrassensterne neben den Galaxien aus Gaia DR3 (oeffentliche Kopie bei Amazon) und prueft Ausschlaege daran."""
import io, os, time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np
import requests
import laden

GAIA = "https://stpubdata.s3.us-east-1.amazonaws.com/gaia/gaia_dr3/public/hats/gaia/"
SPALTEN = ["phot_g_mean_mag", "ra", "dec", "phot_rp_mean_mag", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error"]
UMKREIS = 170 / 3600      # Grad um die Galaxie: Suchradius, Messfehler des Orts und Abstand zum Stern
G_MAX = 17.5
ABSTAND = 1.5             # Bildpunkte (rund 32 Bogensekunden)
HELLER = 3.5              # Magnituden, die der Stern heller sein muss als der Ausschlag
GRUND = "viel hellerer Stern der Milchstrasse daneben"


class _Fern(io.RawIOBase):
    """Datei im Netz, von der nur die noetigen Stuecke geladen werden."""
    def __init__(s, url):
        s.url, s.p, s.geladen, s.S = url, 0, 0, requests.Session(); s.n = int(s._hole("HEAD").headers["Content-Length"])
    def _hole(s, art, **kopf):
        for v in range(8):
            try:
                r = s.S.request(art, s.url, headers=kopf, timeout=(15, 90)); r.raise_for_status(); return r
            except requests.RequestException as e:
                fehler = type(e).__name__; time.sleep(min(2 ** v, 60))
        raise RuntimeError(f"Gaia-Kopie liefert nicht ({fehler})")
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o + (0, s.p, s.n)[w]; return s.p
    def read(s, n=-1):
        n = s.n - s.p if n < 0 else min(n, s.n - s.p)
        if n <= 0: return b""
        b = s._hole("GET", Range=f"bytes={s.p}-{s.p+n-1}").content
        if len(b) != n: raise RuntimeError("Gaia-Kopie: Stueck unvollstaendig")
        s.p += n; s.geladen += n; return b


def _vek(ra, de):
    r, d = np.radians(ra), np.radians(de); return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]


def _datei(a):
    import pyarrow.parquet as pq
    o, p, ra, de = a; f = _Fern(GAIA + f"dataset/Norder={o}/Dir={p//10000*10000}/Npix={p}.parquet"); q = pq.ParquetFile(f); aus = []; V = _vek(ra, de); c = np.cos(np.radians(UMKREIS))
    for k in range(q.metadata.num_row_groups):
        t = q.read_row_group(k, columns=SPALTEN); S = np.column_stack([t[s].to_numpy(zero_copy_only=False).astype("f8") for s in SPALTEN]); S = S[S[:, 0] < G_MAX]
        W = _vek(S[:, 1], S[:, 2]); nah = np.zeros(len(S), bool)
        for j in range(0, len(V), 50): nah |= (W @ V[j:j+50].T > c).any(1)
        aus.append(S[nah])
    return np.concatenate(aus), f.geladen


def lade(cfg, netz, sektor, ra, de):
    """Sterne neben allen uebergebenen Orten. Ergebnis: ra, dec, RP. Nur Objekte mit messbarer Parallaxe oder Eigenbewegung."""
    p = os.path.join(laden.ordner(cfg, f"s{sektor:04d}"), "sterne.npz")
    if not os.path.exists(p):
        import healpy as hp
        T = {}
        for z in _Fern(GAIA + "partition_info.csv").read().decode().split()[1:]:
            o, n = map(int, z.split(",")[:2]); T.setdefault(o, set()).add(n)
        J = []
        for o, da in sorted(T.items()):
            z = {}
            for i, v in enumerate(_vek(ra, de)):
                for n in hp.query_disc(2 ** o, v, np.radians(UMKREIS), inclusive=True, fact=16, nest=True):
                    if int(n) in da: z.setdefault(int(n), []).append(i)
            J += [(o, n, ra[i], de[i]) for n, i in z.items()]
        laden.melde(f"Lade helle Sterne aus Gaia ({len(J)} Dateien, nur die noetigen Spalten) ...")
        try:
            with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex: R = list(ex.map(_datei, J))
        except RuntimeError as e: raise laden.Halt(f"{e}. Bitte spaeter denselben Befehl noch einmal starten.")
        A = np.unique(np.concatenate([x[0] for x in R]), axis=0); netz.bytes += sum(x[1] for x in R)
        plx = A[:, 4] / A[:, 5]; pm = np.hypot(A[:, 6] / A[:, 7], A[:, 8] / A[:, 9]); m = ((plx > 5) | (pm > 7)) & np.isfinite(A[:, 3])
        laden.speichere(cfg, p, stern=A[m][:, 1:4])
        laden.melde(f"  {m.sum()} Milchstrassensterne neben {len(ra)} Orten.")
    return np.load(p)["stern"]


def auf_chip(info, S):
    """Lage der Sterne auf dem Chip: x, y, RP."""
    m = info["wcs"].all_pix2world([[1068, 1024]], 0)[0]; S = S[_vek(S[:, 0], S[:, 1]) @ _vek(m[:1], m[1:])[0] > np.cos(np.radians(10))]
    if not len(S): return np.zeros((0, 3))
    return np.c_[info["wcs"].all_world2pix(S[:, :2], 0, quiet=True), S[:, 2]]


def pruefe(x, px, py, Z):
    """Traegt den hellsten Stern im Abstand ein und verwirft den Ausschlag, wenn der Stern viel heller ist."""
    h = np.hypot(Z[:, 0] - (round(px) - 7 + x["cx"]), Z[:, 1] - (round(py) - 7 + x["cy"])); n = np.where(h <= ABSTAND)[0]; x["stern_rp"] = x["stern_abstand"] = None
    if len(n):
        j = n[Z[n, 2].argmin()]; x["stern_rp"], x["stern_abstand"] = float(Z[j, 2]), float(h[j])
        if x["mag"] - Z[j, 2] >= HELLER: x["gruende"].append(GRUND)

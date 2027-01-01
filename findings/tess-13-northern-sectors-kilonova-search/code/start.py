"""Eigene Kilonova-Suche in TESS. Befehle:
   python3 start.py            alles: laden, auswerten, Seiten zeichnen (macht nach Abbruch weiter)
   python3 start.py probe      kurzer Test: 24 Galaxien, wenige Minuten
   python3 start.py stand      zeigt nur, wie weit es ist
   python3 start.py alles 55   dasselbe fuer einen anderen Sektor (erst nach dem Einfrieren)
"""
import os
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ[_k] = "1"
import sys, json, time, csv, subprocess, zipfile
from multiprocessing import get_context
HIER = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HIER, "einstellungen.json"), encoding="utf-8"))
if CFG.get("test_laufwerk"): CFG["laufwerk"] = CFG["test_laufwerk"]
_ziel = os.path.join(CFG["laufwerk"], CFG["ordner"], "zwischen")
os.environ["MPLCONFIGDIR"] = os.environ["TMPDIR"] = _ziel      # nichts auf die interne Platte
try: import numpy as np, requests, astropy, matplotlib, pyarrow, healpy
except ImportError as e:
    print(f"Es fehlt das Python-Paket {e.name}. Bitte einmal ausfuehren:\n  python3 -m pip install numpy requests astropy matplotlib pyarrow healpy"); sys.exit(1)
import laden, suchen, sterne
from laden import melde, Halt

_D = {}


def _init(pfad):
    f = np.load(pfad); _D["bild"], t = f["bild"], f["zeit"]
    _D["chip"] = suchen.Chip(_D["bild"][~f["kontrolle"]], t); _D["gut"] = np.isfinite(_D["bild"]).all((1, 2, 3)) & (np.median(_D["bild"], (1, 2, 3)) > 0)


def _echt(i):
    if not _D["gut"][i]: return i, None
    tr, dQ = suchen.suche(_D["bild"][i], _D["chip"])
    return i, [suchen.pruefe(x, dQ, _D["bild"][i], _D["chip"]) for x in tr]


def _kuenstlich(a):
    i, nr, saat = a
    if not _D["gut"][i]: return None
    b, w = suchen.einsetzen(_D["bild"][i], _D["chip"], np.random.default_rng([saat, i, nr]))
    tr, dQ = suchen.suche(b, _D["chip"]); w.update(i=int(i), nr=int(nr), saat=int(saat), treffer=None)
    for x in tr:
        x = suchen.pruefe(x, dQ, b, _D["chip"])
        if abs(x["t0"] - w["t0"]) < .8 and np.hypot(x["cy"] - w["y"], x["cx"] - w["x"]) < 1.5: w["treffer"] = x; break
    return w


def lies_kontrollen(sektor):
    p = os.path.join(HIER, f"kontrollen_s{sektor}.csv")
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def lade_kontrollen(netz, sektor, k, c):
    """Bekannte Ausbrueche auf diesem Chip, als eigener Block."""
    p = os.path.join(laden.ordner(CFG, f"s{sektor:04d}", f"k{k}c{c}"), "kontrollen.npz")
    if os.path.exists(p): return
    z = [x for x in lies_kontrollen(sektor) if int(x["kam"]) == k and int(x["ccd"]) == c]
    if not z: return
    info = laden.chip_info(CFG, netz, sektor, k, c)
    xy = info["wcs"].all_world2pix([[float(x["ra"]), float(x["dec"])] for x in z], 0, quiet=True)
    laden.speichere(CFG, p, bild=laden.lade_block(netz, info, xy), namen=np.array([x["name"] for x in z]))


def werte_aus(sektor, k, c, n_kuenstlich, info, stern):
    d = laden.ordner(CFG, f"s{sektor:04d}", f"k{k}c{c}"); aus = os.path.join(d, "ergebnis.json")
    if os.path.exists(aus): return json.load(open(aus))
    D = laden.lies_chip(CFG, sektor, k, c)
    if D is None: return None
    pk = os.path.join(d, "kontrollen.npz"); namen = []; bild = D["bild"]
    if os.path.exists(pk):
        q = np.load(pk); namen = [str(x) for x in q["namen"]]; bild = np.concatenate([bild, laden.randabzug(q["bild"]) if D["korrigiert"] else q["bild"]])
    n = len(D["idx"]); alles = os.path.join(d, "alles.npz.teil")
    with open(alles, "wb") as f: np.savez(f, bild=bild, zeit=D["zeit"], kontrolle=np.arange(len(bild)) >= n)
    m = max(1, int(np.ceil(n_kuenstlich / n)))
    with get_context("spawn").Pool(CFG["rechenprozesse"], _init, (alles,)) as p:
        echt = dict(p.map(_echt, range(len(bild)), chunksize=4))
        kue = [x for x in p.map(_kuenstlich, [(i, r, CFG["saat"]) for r in range(m) for i in range(n)][:max(n_kuenstlich, 1)], chunksize=4) if x]
    os.remove(alles)
    kont = {namen[i - n]: v for i, v in echt.items() if i >= n}; echt = {i: v for i, v in echt.items() if i < n and v is not None}
    Z = sterne.auf_chip(info, stern); kt = {x["name"]: x for x in lies_kontrollen(sektor)}
    an = suchen.gleichzeitig(echt, len(echt), None)
    def fertig(x, ohne, ort):
        sterne.pruefe(x, *ort, Z)
        if D["streuzeit"][np.abs(D["zeit"] - x["t0"]) < .5].any(): x["gruende"].append("starkes Streulicht zur selben Zeit")
        x["gleichzeitig"] = an(x["t0"], ohne)
        if len(echt) >= 25 and x["gleichzeitig"] > .1: x["gruende"].append("viele Galaxien schlagen gleichzeitig aus (Stoerung)")
    for i, v in echt.items():
        for x in v: fertig(x, i, D["xy"][i])
    for nm, v in kont.items():
        o = info["wcs"].all_world2pix([[float(kt[nm]["ra"]), float(kt[nm]["dec"])]], 0, quiet=True)[0]
        for x in v or []: fertig(x, -1, o)
    for x in kue:
        if x["treffer"]: fertig(x["treffer"], x["i"], D["xy"][x["i"]])
    r = dict(kam=k, ccd=c, n=n, streulicht=D["streulicht"], korrigiert=bool(D["korrigiert"]), galaxien=[int(D["idx"][i]) for i in echt], geprueft=len(echt), kuenstlich=kue, kontrollen=kont, stuecke=suchen.segmente(D["zeit"]),
             treffer=[dict(i=int(i), kat=int(D["idx"][i]), px=float(D["xy"][i][0]), py=float(D["xy"][i][1]), **x) for i, v in echt.items() for x in v])
    tmp = aus + ".teil"; json.dump(r, open(tmp, "w"), default=float); os.replace(tmp, aus)
    return r


def bericht(sektor, erg, kat, netz):
    import bericht as b
    return b.schreibe(CFG, HIER, sektor, erg, kat, netz)


REGELDATEIEN = ["laden.py", "suchen.py", "sterne.py", "bericht.py", "start.py", "kontrollen_waehlen.py", "grenze.py", "verschiebung.py", "galaxien_100mpc.npz"]
REGELWERTE = ["max_mpc", "min_breite", "kuenstliche_je_chip", "saat"]


def pruefsummen():
    import hashlib
    r = {f: hashlib.sha256(open(os.path.join(HIER, f), "rb").read()).hexdigest() for f in REGELDATEIEN}
    r["einstellungen"] = {k: CFG[k] for k in REGELWERTE}
    return r


def pruefe_freigabe(sektor):
    """Andere Sektoren als die schon durchsuchten Sektoren 54 bis 59 erst nach dem Einfrieren der Regeln."""
    if sektor in range(54, 60): return
    p = os.path.join(HIER, "EINGEFROREN.json")
    if not os.path.exists(p): raise Halt("Die Regeln sind noch nicht eingefroren. Bis dahin duerfen nur die Sektoren 54 bis 59 laufen.")
    if json.load(open(p))["pruefsummen"] != pruefsummen(): raise Halt("Programm oder Einstellungen weichen von den eingefrorenen Regeln ab. Nicht weitermachen, bitte melden.")


def main():
    modus = sys.argv[1] if len(sys.argv) > 1 else "alles"
    if len(sys.argv) > 2: CFG["sektor"] = int(sys.argv[2])
    if modus not in ("alles", "probe", "stand"): print(__doc__); return
    if modus != "stand": pruefe_freigabe(CFG["sektor"])
    frei = laden.pruefe_platz(CFG); sek = CFG["sektor"]; cfg = CFG
    kat = np.load(os.path.join(HIER, "galaxien_100mpc.npz")); kat = {k: kat[k] for k in kat.files}
    chips = [(k, c) for k in (1, 2, 3, 4) for c in (1, 2, 3, 4)]
    if modus == "stand":
        w = os.path.join(CFG["laufwerk"], CFG["ordner"], f"s{sek:04d}")
        for k, c in chips:
            d = os.path.join(w, f"k{k}c{c}"); f = os.listdir(d) if os.path.isdir(d) else []
            print(f"Kamera {k} Chip {c}: {sum(x.startswith('block_') and x.endswith('.npz') for x in f)} Bloecke geladen,", "ausgewertet" if "ergebnis.json" in f else "noch nicht ausgewertet")
        return
    if modus == "probe": cfg = dict(CFG, ordner=CFG["ordner"] + "_probe", max_galaxien_je_chip=24); CFG.update(cfg); chips = [(4, 1)]
    os.environ["MPLCONFIGDIR"] = os.environ["TMPDIR"] = laden.ordner(CFG, "zwischen")
    if sys.platform == "darwin":        # Mac wach halten, solange dieses Programm laeuft
        subprocess.Popen(["caffeinate", "-i", "-m", "-w", str(os.getpid())])
    try: os.nice(10)                    # der Rechner bleibt nebenbei benutzbar
    except OSError: pass
    melde(f"Start, Sektor {sek}. Daten auf {CFG['laufwerk']}, dort {frei:.0f} GB frei.")
    netz = laden.Netz(CFG["gleichzeitige_abrufe"]); a0 = time.time(); tl = tr = 0.; erg = []
    ra, de = [float(x["ra"]) for x in lies_kontrollen(sek)], [float(x["dec"]) for x in lies_kontrollen(sek)]
    for k, c in chips:
        g, _ = laden.galaxien_auf_chip(laden.chip_info(CFG, netz, sek, k, c), kat, CFG["max_mpc"], CFG["min_breite"])
        if len(g) >= 10: ra += kat["ra"][g].astype(float).tolist(); de += kat["dec"][g].astype(float).tolist()
    stern = sterne.lade(CFG, netz, sek, np.array(ra), np.array(de)); tl += time.time() - a0
    for nr, (k, c) in enumerate(chips, 1):
        if modus == "alles" and time.time() - a0 > 60 * CFG.get("minuten_je_aufruf", 1e9):
            melde(f"Abschnitt zu Ende, {nr-1} von {len(chips)} Chips fertig. Bitte denselben Befehl noch einmal starten."); sys.exit(3)
        a = time.time(); letzte = [0.]; start_b = netz.bytes
        def stand(b, nb):
            if time.time() - letzte[0] > 30 or b == nb:
                letzte[0] = time.time(); mb = (netz.bytes - start_b) / 1e6
                melde(f"Chip {nr} von {len(chips)} (Kamera {k}, Chip {c}): Block {b} von {nb}, {mb:.0f} MB geladen")
        n = laden.lade_chip(CFG, netz, kat, sek, k, c, stand)
        if not n: melde(f"Kamera {k}, Chip {c}: zu wenige Galaxien ausserhalb der Milchstrasse, uebersprungen."); continue
        lade_kontrollen(netz, sek, k, c); tl += time.time() - a
        a = time.time(); r = werte_aus(sek, k, c, CFG["kuenstliche_je_chip"] if modus == "alles" else 48, laden.chip_info(CFG, netz, sek, k, c), stern); tr += time.time() - a; erg.append(r)
        gut = [x for x in r["treffer"] if not x["gruende"]]
        rest = (time.time() - a0) / nr * (len(chips) - nr)
        melde(f"  ausgewertet: {r['geprueft']} Galaxien, {len(r['treffer'])} Ausschlaege, {len(gut)} bleiben uebrig." + (f" Noch etwa {rest/60:.0f} Minuten." if nr < len(chips) else ""))
    melde("Zeichne die Seiten der Kandidaten ...")
    p = bericht(sek, erg, kat, netz)
    zeit = dict(laden_minuten=round(tl / 60, 1), rechnen_minuten=round(tr / 60, 1), geladen_gb=round(netz.bytes / 1e9, 2), mbit_je_s=round(netz.bytes * 8 / 1e6 / max(tl, 1), 1))
    json.dump(zeit, open(os.path.join(p, "zeiten_letzter_lauf.json"), "w"), indent=1)
    z = p + ".zip"
    with zipfile.ZipFile(z + ".teil", "w", zipfile.ZIP_DEFLATED) as f:
        for w, _, dd in os.walk(p):
            for x in dd: f.write(os.path.join(w, x), os.path.relpath(os.path.join(w, x), p))
    os.replace(z + ".teil", z)
    melde(f"Fertig. Geladen {zeit['geladen_gb']} GB in {zeit['laden_minuten']} Minuten, gerechnet {zeit['rechnen_minuten']} Minuten.")
    melde(f"Ergebnis: {z}")


if __name__ == "__main__":
    try: main()
    except Halt as e: melde("ANGEHALTEN:", e); sys.exit(1)
    except KeyboardInterrupt: melde("Abgebrochen. Derselbe Befehl macht spaeter an dieser Stelle weiter."); os._exit(130)

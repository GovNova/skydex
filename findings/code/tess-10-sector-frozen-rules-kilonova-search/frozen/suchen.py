"""Suchen: Stoerungen abziehen, nach Kilonova-Form suchen, Pruefschritte, kuenstliche Signale."""
import numpy as np

W = 15; M = W // 2; ZP = 20.44            # TESS-Nullpunkt: Magnitude fuer 1 e-/s
yy, xx = np.mgrid[:W, :W]
R = 4                                     # Suche bis 4 Bildpunkte (rund 84 Bogensekunden) um die Galaxie
RAND = np.hypot(yy - M, xx - M) > 6.2     # aeussere Bildpunkte als Mass fuer Stoerungen
FORMEN = [(0.5, 1.5), (0.5, 3.0), (0.8, 6.0)]   # Anstieg in Tagen, Abklingzeit (auf 1/e) in Tagen
FORM_NACH = 6.0; FORM_VOR = 2.5
DECKEL = 1.2        # Obergrenze fuer das eigene Rauschmass, in Vielfachen des Chip-Ueblichen
PUNKT_MAX = 0.6     # hoechster Anteil des mittleren Bildpunkts am Licht im 3x3-Feld
NR, NG = 8, 5       # Zahl der abgezogenen Stoerungsmuster: eigener Rand, ganzer Chip


def psf(dy=0., dx=0., s=0.85):
    g = np.exp(-((yy - M - dy) ** 2 + (xx - M - dx) ** 2) / 2 / s ** 2)
    return g / g.sum()


def form(t, t0, an, ab):
    d = t - t0
    return np.where(d < -an, 0., np.where(d < 0, (d + an) / an, np.exp(-np.clip(d, 0, None) / ab)))


def segmente(t):
    """Zusammenhaengende Zeitstuecke, getrennt durch Luecken ab 0,4 Tagen."""
    g = np.where(np.diff(t) > 0.4)[0]
    a = np.r_[0, g + 1]; b = np.r_[g, len(t) - 1]
    return [(t[i], t[j]) for i, j in zip(a, b)]


class Chip:
    """Alles, was fuer alle Galaxien eines Chips gleich ist."""
    def __init__(s, bild, t):
        s.t = t; s.seg = segmente(t); s.nt = len(t)
        s.gut = np.isfinite(bild).all((1, 2, 3)) & (np.median(bild, (1, 2, 3)) > 0)
        # Gemeinsame Stoerungen des Chips aus den Raendern aller Ausschnitte
        X = []
        for b in bild[s.gut]:
            r = b[RAND]; r = r - np.median(r, 1, keepdims=True); r = np.median(r, 0)
            X.append(r / (1.4826 * np.median(np.abs(r)) + 1e-6))
        X = np.clip(np.array(X), -30, 30)
        s.gem = np.linalg.svd(X - X.mean(1, keepdims=True), full_matrices=False)[2][:NG] if len(X) > 5 else np.zeros((0, s.nt))
        # Vorlagen
        s.t0 = np.arange(t[0] + 0.5, t[-1] - 0.5, 0.125)
        s.V = []; s.gueltig = []
        for an, ab in FORMEN:
            m = np.zeros((len(s.t0), s.nt)); g = np.zeros(len(s.t0), bool)
            for i, z in enumerate(s.t0):
                f = (t > z - an - FORM_VOR) & (t < z + FORM_NACH)
                vor = (t > z - an - FORM_VOR) & (t < z - an); nach = (t >= z) & (t < z + 1.5)
                g[i] = vor.sum() >= 8 and nach.sum() >= 12
                if g[i]:
                    v = form(t[f], z, an, ab); v = v - v.mean(); m[i, f] = v / np.sqrt(v @ v)
            s.V.append(m); s.gueltig.append(g)
        s.G = [v @ np.array([form(t, z, *p) for z in s.t0]).T for v, p in zip(s.V, FORMEN)]
        # Uebliches Verhaeltnis von langsamem zu schnellem Rauschen auf diesem Chip
        q = [[] for _ in FORMEN]
        for b in bild[s.gut][::max(1, int(s.gut.sum() // 60))]:
            F = _G @ bereinige(b, s)[0].reshape(-1, s.nt)
            w = 1.4826 * np.median(np.abs(np.diff(F, axis=1)), 1) / np.sqrt(2) + 1e-9
            for j, (v, g) in enumerate(zip(s.V, s.gueltig)):
                q[j].append(np.median(1.4826 * np.median(np.abs(F @ v[g].T), 1) / w))
        s.rot = [float(np.median(x)) if x else 1. for x in q]


def bereinige(b, chip, ohne=None):
    """Differenz zum Median, dann eigene und gemeinsame Stoerungen herausrechnen."""
    d = b - np.median(b, 2, keepdims=True)
    rand = RAND if ohne is None else RAND & (np.hypot(yy - ohne[0], xx - ohne[1]) > 4)
    X = d[rand].T; X = X - np.median(X, 0)
    X = X / (1.4826 * np.median(np.abs(X), 0) + 1e-6); X = np.clip(X, -20, 20)
    U = np.linalg.svd(X - X.mean(0), full_matrices=False)[0][:, :NR]
    A = np.c_[np.ones(chip.nt), U, chip.gem.T]
    Y = d.reshape(-1, chip.nt).T
    A = np.linalg.qr(A)[0]
    return (Y - A @ (A.T @ Y)).T.reshape(W, W, chip.nt), A


_ORTE = [(y, x) for y in range(M - R, M + R + 1) for x in range(M - R, M + R + 1) if np.hypot(y - M, x - M) <= R + .3]
_G = np.array([(lambda p: (p * (np.hypot(yy - y, xx - x) < 1.6)).ravel() / ((p * p) * (np.hypot(yy - y, xx - x) < 1.6)).sum())
               (psf(y - M, x - M)) for y, x in _ORTE])


def suche(b, chip, schwelle=8., hoechstens=3, ohne=None):
    """Beste Zeitpunkte und Orte. Rauschen wird nach Abzug des besten Signals gemessen."""
    d, Q = bereinige(b, chip, ohne); F = _G @ d.reshape(-1, chip.nt)
    bester = np.zeros((len(_ORTE), len(chip.t0))); welche = np.zeros_like(bester, int); amp = np.zeros_like(bester)
    for j, (V, g, G) in enumerate(zip(chip.V, chip.gueltig, chip.G)):
        S = F @ V.T; S[:, ~g] = 0
        i = S.argmax(1); norm = np.maximum(G[i, i], 1e-9); a = S[np.arange(len(S)), i] / norm
        rest = S - a[:, None] * G[:, i].T
        s = 1.4826 * np.median(np.abs(rest[:, g] - np.median(rest[:, g], 1, keepdims=True)), 1) + 1e-9
        # Helle Signale blaehen das eigene Rauschmass auf. Es zaehlt deshalb hoechstens bis zum 1,2-Fachen des Ueblichen.
        weiss = 1.4826 * np.median(np.abs(np.diff(F, axis=1)), 1) / np.sqrt(2) + 1e-9
        s = np.minimum(s, DECKEL * chip.rot[j] * weiss)
        z = S / s[:, None]; besser = z > bester
        bester[besser] = z[besser]; welche[besser] = j
        amp[besser] = (S / np.maximum(np.diag(G), 1e-9))[besser]
    treffer = []; karte = bester.copy()
    for _ in range(hoechstens):
        o, i = np.unravel_index(karte.argmax(), karte.shape)
        if karte[o, i] < schwelle: break
        # Ort: wo das Licht am staerksten ist, nicht wo das Rauschen zufaellig am kleinsten ist
        nb = [k for k, (y, x) in enumerate(_ORTE) if np.hypot(y - _ORTE[o][0], x - _ORTE[o][1]) < 2.3 and bester[k, i] > 0.5 * karte[o, i]]
        if nb: o = max(nb, key=lambda k: amp[k, i])
        treffer.append(dict(snr=float(max(karte[:, i])), t0=float(chip.t0[i]), y=_ORTE[o][0], x=_ORTE[o][1],
                            form=int(welche[o, i]), fluss=float(amp[o, i])))
        karte[:, np.abs(chip.t0 - chip.t0[i]) < 4] = 0
    if treffer and ohne is None and np.hypot(treffer[0]["y"] - M, treffer[0]["x"] - M) > 1.5:
        # zweiter Durchgang: Randbildpunkte neben dem Fund nicht als Stoerungsmass benutzen
        neu = suche(b, chip, schwelle, hoechstens, (treffer[0]["y"], treffer[0]["x"]))
        if neu[0]: return neu
    return treffer, (d, Q)


def _proj(v, Q):
    """Dieselbe Behandlung wie bei den Daten: Stoerungsmuster auch aus der Vergleichsform herausrechnen."""
    return v - Q @ (Q.T @ v)


def _ampbild(d, Q, t, t0, an, ab, von=-9, bis=6.):
    f = (t > t0 - an - FORM_VOR) & (t < t0 + bis) & (t > t0 + von)
    v = _proj(form(t, t0, an, ab), Q)[f]; v = v - v.mean()
    return d[:, :, f] @ v / (v @ v)


def _schwerpunkt(B, y, x):
    """Lage durch Anpassen der Sternform im 5x5-Feld, dazu Aehnlichkeit mit der Sternform."""
    y0, x0 = max(y - 2, 0), max(x - 2, 0); aus = B[y0:y0 + 5, x0:x0 + 5]; best = (-9, 0, 0)
    for s in (0.7, 0.9, 1.15):
        for dy in np.arange(-1.2, 1.21, 0.2):
            for dx in np.arange(-1.2, 1.21, 0.2):
                p = np.exp(-((yy[y0:y0+5, x0:x0+5] - y - dy) ** 2 + (xx[y0:y0+5, x0:x0+5] - x - dx) ** 2) / 2 / s ** 2)
                c = float((p * aus).sum() / np.sqrt((p * p).sum() * (aus * aus).sum() + 1e-20))
                if c > best[0]: best = (c, y + dy, x + dx)
    return best


def _anpassung(f, Q, t, t0, an, ab):
    """Passt eine Kilonova-Form besser als Stufe, Rampe oder ein glatter Bogen? Verhaeltnis der Restfehler."""
    k = (t > t0 - an - FORM_VOR) & (t < t0 + FORM_NACH); u = t[k] - t0; y = f[k]; U = t - t0
    def rest(sp):
        sp = None if sp is None else _proj(sp, Q)[k]
        A = np.c_[np.ones(len(u)), sp] if sp is not None else np.ones((len(u), 1))
        return float(((y - A @ np.linalg.lstsq(A, y, rcond=None)[0]) ** 2).sum())
    kn = min(rest(form(t, t0 + dt, a, b)) for dt in (-.25, 0, .25) for a in (.3, .7, 1.) for b in (1.5, 2.5, 4., 6.))
    st = min(rest((U > s).astype(float)) for s in (-1., -.5, 0., .5))
    bogen = rest(np.c_[U, np.minimum(U ** 2, 400)])
    kurz = min(rest(((U > -.3 + s) & (U < .15 + s)).astype(float)) for s in (-.25, 0., .25))
    return kn / st, kn / bogen, kn / kurz, 1 - kn / rest(None)


def _beste_form(f, Q, t, t0):
    """Bestpassende Kilonova-Form (Hoehe 1) samt Hoehe fuer das Abziehen des Signals."""
    k = (t > t0 - 3.5) & (t < t0 + 8); best = (np.inf, None)
    for a in (.3, .7, 1.):
        for b in (1.5, 2.5, 4., 6.):
            for dt in (-.2, 0, .2):
                v = _proj(form(t, t0 + dt, a, b), Q); A = np.c_[np.ones(k.sum()), v[k]]
                c = np.linalg.lstsq(A, f[k], rcond=None)[0]; r = ((f[k] - A @ c) ** 2).sum()
                if r < best[0]: best = (r, c[1] * v)
    return best[1]


def pruefe(tr, dQ, b, chip):
    """Ergaenzt Messwerte zu einem Treffer und die Liste der Gruende dagegen."""
    d, Q = dQ; t, t0 = chip.t, tr["t0"]; an, ab = FORMEN[tr["form"]]; y, x = tr["y"], tr["x"]; g = []
    B = _ampbild(d, Q, t, t0, an, ab); c, cy, cx = _schwerpunkt(B, y, x)
    tr.update(formwert=c, cy=float(cy), cx=float(cx), abstand=float(np.hypot(cy - M, cx - M)))
    if c < 0.75: g.append("keine Sternform")
    # Echtes Licht verteilt sich auf mehrere Bildpunkte
    tr["punktanteil"] = float(B[y, x] / max(np.clip(B[max(y-1, 0):y+2, max(x-1, 0):x+2], 0, None).sum(), 1e-9))
    if tr["punktanteil"] > PUNKT_MAX: g.append("fast alles Licht in einem Bildpunkt (Stoerung)")
    nah = B[max(y-3, 0):y+4, max(x-3, 0):x+4]; tr["gegen"] = float(-nah.min() / max(B[y, x], 1e-9))
    if tr["gegen"] > 0.45: g.append("heller und dunkler Fleck nebeneinander (Bildbewegung)")
    # Bewegung: Lage frueh gegen spaet
    fr = (t > t0 - .3) & (t < t0 + .7); sp = (t >= t0 + .7) & (t < t0 + 2.5); vor = (t > t0 - an - FORM_VOR) & (t < t0 - an)
    if fr.sum() >= 5 and sp.sum() >= 6 and vor.sum() >= 6:
        n = d[:, :, vor].mean(2); a1 = _schwerpunkt(d[:, :, fr].mean(2) - n, y, x); a2 = _schwerpunkt(d[:, :, sp].mean(2) - n, y, x)
        tr["bewegung"] = float(np.hypot(a1[1] - a2[1], a1[2] - a2[2])); tr["form_spaet"] = a2[0]
        if tr["bewegung"] > 0.9 and min(a1[0], a2[0]) > 0.6: g.append("bewegt sich (Asteroid?)")
        if a2[0] < 0.5: g.append("nach einem Tag keine Sternform mehr")
    else: tr["bewegung"] = tr["form_spaet"] = float("nan")
    s = [k for k in chip.seg if k[0] <= t0 + .1 and k[1] >= t0 - .1]
    if not s or t0 - s[0][0] < 1.0 or s[0][1] - t0 < 1.0: g.append("zu nah an einer Luecke")
    f = _G[_ORTE.index((y, x))] @ d.reshape(-1, chip.nt)
    st, bo, ku, er = _anpassung(f, Q, t, t0, an, ab); tr.update(gegen_stufe=st, gegen_bogen=bo, gegen_kurz=ku, erklaert=er)
    if st > 1.0: g.append("eher Stufe als Abklingen")
    if bo > 0.9: g.append("eher langsamer Bogen")
    if ku > 1.0: g.append("nur ein kurzer Ausschlag")
    if er < 0.5: g.append("Form passt nur maessig")
    # Dasselbe an anderer Stelle im Verlauf: veraenderlicher Stern
    v = chip.V[tr["form"]]; fr_ = f - _beste_form(f, Q, t, t0)
    z0 = f @ v.T; z = fr_ @ v.T; z[~chip.gueltig[tr["form"]]] = 0; i = np.abs(chip.t0 - t0).argmin()
    fern = np.abs(chip.t0 - t0) > 6
    tr["wiederholt"] = float(np.abs(z[fern]).max() / max(z0[i], 1e-9)) if fern.any() else 0.
    if tr["wiederholt"] > 0.5: g.append("aehnliches Auf und Ab zu anderer Zeit")
    tr["hintergrund"] = float(np.median(b[y, x])); tr["fluss"] = float(_G[_ORTE.index((y, x))] @ B.ravel())
    tr["mag"] = float(ZP - 2.5 * np.log10(max(tr["fluss"], 1e-3)))
    tr["gruende"] = g
    return tr


def gleichzeitig(alle, n, chip):
    """Anteil der Galaxien des Chips, die im selben Vierteltag ebenfalls ausschlagen."""
    z = {}
    for k, trs in alle.items():
        for tr in trs: z.setdefault(k, []).append(tr["t0"])
    def anteil(t0, ohne): return sum(any(abs(u - t0) < .26 for u in v) for k, v in z.items() if k != ohne) / max(n - 1, 1)
    return anteil


def einsetzen(b, chip, rg, mag=None):
    """Kuenstliche Kilonova in den echten Ausschnitt setzen."""
    mag = rg.uniform(15.5, 19) if mag is None else mag
    r = R * np.sqrt(rg.uniform(0, 1)) * 0.75; w = rg.uniform(0, 2 * np.pi)
    dy, dx = r * np.sin(w), r * np.cos(w)
    lang = [s for s in chip.seg if s[1] - s[0] > 2.5]; p = np.array([s[1] - s[0] for s in chip.seg]); s = chip.seg[rg.choice(len(p), p=p / p.sum())]
    t0 = rg.uniform(*s); an, ab = rg.uniform(.3, 1.), np.exp(rg.uniform(np.log(1.5), np.log(5)))
    q = psf(dy, dx, rg.uniform(.7, 1.05))[:, :, None] * 10 ** (-.4 * (mag - ZP)) * form(chip.t, t0, an, ab)
    return (b + q).astype("f4"), dict(mag=float(mag), t0=float(t0), y=float(M + dy), x=float(M + dx), an=float(an), ab=float(ab))

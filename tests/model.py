"""Modelo en numpy de Nube Resonance: el mismo algoritmo que el JSFX, escrito aparte (rfft por canal en vez del FFT
complejo con medio + lados empaquetados), para comparar los renders muestra a muestra.
p = {numero de slider: valor} (los valores que REAPER tenia, de tests/out/log.txt)."""
import numpy as np

SR = 48000
KNEE = 2.0; FLOORREL = 60.0; FLOORABS = -100.0


def log2(x): return np.log(x) / np.log(2)


def res_n(res, sr=SR):
    b = 1024 if res < 0.5 else 4096 if res > 1.5 else 2048
    m = 2 ** np.floor(log2(sr / 48000) + 0.5)
    return int(min(max(b * m, 256), 16384))


def tables(p, N, sr=SR):
    K = N // 2; k = np.arange(K + 1, dtype=float)
    f = k * sr / N
    ho = (1 / 3) * (1 / 16) ** (p[3] / 100)
    hn = 2 ** ho; h = 2 ** min(max(4 * ho, 0.5), 1.5)
    nlo = np.clip(np.minimum(np.floor(k / hn), k - 1), 0, K).astype(int)
    nhi = np.clip(np.maximum(np.ceil(k * hn), k + 1), 0, K).astype(int)
    lo = np.clip(np.minimum(np.floor(k / h), k - 4), 0, K).astype(int)
    hi = np.clip(np.maximum(np.ceil(k * h), k + 4), 0, K).astype(int)
    flo, fhi = min(p[6], p[7]), max(p[6], p[7])
    with np.errstate(divide="ignore"):
        w = np.where(f < flo, 1 - 3 * log2(flo / np.maximum(f, 1)), np.where(f > fhi, 1 - 3 * log2(f / fhi), 1.0))
    t = dict(NLO=nlo, NHI=nhi, NINV=1 / (nhi - nlo + 1), LO=lo, HI=hi, INV=1 / (hi - lo + 1), WR=np.clip(w, 0, 1),
             TL=-p[8] * log2(np.maximum(f, 20) / 1000))
    return t


class Det:
    def __init__(self, K): self.R = np.zeros(K + 1); self.AV = np.full(K + 1, -1000.0)


def rsum(v):
    """CS[k] = suma de v[k..K] (en el orden del JSFX: de arriba hacia abajo); CS[K+1] = 0"""
    cs = np.zeros(len(v) + 1); cs[:-1] = np.cumsum(v[::-1])[::-1]; return cs


def detect(P, d, t, c):
    K = len(P) - 1
    cs = rsum(P)
    x = (cs[t["NLO"]] - cs[t["NHI"] + 1]) * t["NINV"]
    L = 10 * np.log10(np.maximum(x, 0) * c["NORM"] + 1e-20)
    mx = L[1:].max()
    cs = rsum(L); E = (cs[t["LO"]] - cs[t["HI"] + 1]) * t["INV"]
    cs = rsum(np.minimum(L, E)); E = (cs[t["LO"]] - cs[t["HI"] + 1]) * t["INV"]
    act = (L > mx - FLOORREL) & (L > FLOORABS) & (t["WR"] > 0)
    ef = L - E; et = np.zeros(K + 1)
    if c["REF"] > 0:
        d.AV = np.where(act & (d.AV < -500), L, d.AV)
        et = np.where(act, L - d.AV, 0.0)
        d.AV = np.where(act, d.AV + (L - d.AV) * c["CT"], d.AV)
    ex = ef if c["REF"] == 0 else et if c["REF"] == 1 else np.minimum(ef, et)
    x = ex - c["THR"] - t["TL"]
    tt = np.where(x <= -KNEE, 0.0, np.where(x < KNEE, (x + KNEE) * (x + KNEE) / (4 * KNEE), x))
    TT = np.where(act, np.minimum(tt, c["DEPTH"]) * t["WR"], 0.0)
    km = np.r_[1, np.arange(K)]; kp = np.r_[np.arange(1, K + 1), K - 1]
    ts = 0.25 * TT[km] + 0.5 * TT + 0.25 * TT[kp]
    d.R = d.R + (ts - d.R) * np.where(ts > d.R, c["CA"], c["CR"])
    return np.exp(-d.R * 0.11512925464970229)


def process(x, p, sr=SR, want_red=False):
    """x: (n, 2) -> salida alineada (REAPER compensa la latencia de N muestras)"""
    N = res_n(p[13], sr); K = N // 2; HOP = N // 4
    hopt = HOP / sr
    c = dict(NORM=(4 / N) ** 2, DEPTH=p[1], THR=12 - 0.12 * p[2], CA=1 - np.exp(-hopt / (p[4] / 1000)),
             CR=1 - np.exp(-hopt / (p[5] / 1000)), CT=1 - np.exp(-hopt / 2), REF=int(np.floor(p[11] + 0.5)))
    t = tables(p, N, sr)
    STM = int(np.floor(p[12] + 0.5)); MIX = p[9] / 100; DELTA = p[14] > 0.5; OUTG = 10 ** (p[10] / 20)
    n = len(x)
    m = (x[:, 0] + x[:, 1]) * 0.5; s = (x[:, 0] - x[:, 1]) * 0.5
    T = n + N
    mp = np.concatenate([np.zeros(N), m, np.zeros(N + HOP)]); sp_ = np.concatenate([np.zeros(N), s, np.zeros(N + HOP)])
    am = np.zeros(T + 2 * N); as_ = np.zeros(T + 2 * N)
    w = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / N)
    d0, d1 = Det(K), Det(K)
    ones = np.ones(K + 1); red = []
    for e in range(HOP - 1, T, HOP):
        Xm = np.fft.rfft(mp[e + 1:e + N + 1] * w); Xs = np.fft.rfft(sp_[e + 1:e + N + 1] * w)
        PM = Xm.real ** 2 + Xm.imag ** 2; PS = Xs.real ** 2 + Xs.imag ** 2
        if STM == 0: g0 = detect(PM + PS, d0, t, c); g1 = g0
        elif STM == 1: g0 = detect(PM, d0, t, c); g1 = detect(PS, d1, t, c)
        elif STM == 2: g0 = detect(PM, d0, t, c); g1 = ones
        else: g1 = detect(PS, d1, t, c); g0 = ones
        if want_red: red.append(np.maximum(d0.R if STM != 3 else 0, d1.R if STM in (1, 3) else 0))
        e0 = 1 - MIX * (1 - g0); e1 = 1 - MIX * (1 - g1)
        if DELTA: e0 = 1 - e0; e1 = 1 - e1
        am[e + 1:e + N + 1] += np.fft.irfft(Xm * e0, N) * w / 1.5
        as_[e + 1:e + N + 1] += np.fft.irfft(Xs * e1, N) * w / 1.5
    om = am[N:N + n]; os_ = as_[N:N + n]
    y = np.stack([(om + os_) * OUTG, (om - os_) * OUTG], 1)
    return (y, np.array(red)) if want_red else y


DEFAULTS = {1: 6, 2: 50, 3: 50, 4: 10, 5: 120, 6: 150, 7: 20000, 8: 0, 9: 100, 10: 0, 11: 0, 12: 0, 13: 1, 14: 0, 15: 0}

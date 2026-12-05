"""Senales de prueba (48 kHz, float32)."""
import numpy as np, soundfile as sf, pathlib
from scipy import signal as sg
D = pathlib.Path(__file__).parent / "signals"; D.mkdir(exist_ok=True)
SR = 48000
def a(db): return 10 ** (db / 20)
def save(name, *ch): sf.write(D / name, np.stack(ch, 1).astype(np.float32), SR, subtype="FLOAT")
rng = np.random.default_rng(7)
def pink(n):
    """ruido rosa (-3 dB/oct) por FFT, normalizado a -20 dBFS RMS"""
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    x = np.fft.irfft(X / np.sqrt(f), n); return x * a(-20) / np.sqrt((x ** 2).mean())
def peak(x, f0, gdb, q):
    """campana (RBJ) de gdb dB en f0"""
    A = 10 ** (gdb / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; aa = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return sg.lfilter(b, aa, x)
n = SR * 8; t = np.arange(n) / SR
# latencia: rafaga desde 1.0 s empezando en el pico, 1 kHz a -20
b = np.zeros(SR * 3); i0 = SR; b[i0:] = a(-20) * np.cos(2 * np.pi * 1000 * (np.arange(SR * 3)[i0:] - i0) / SR); save("burst.wav", b, b)
save("silence.wav", np.zeros(SR * 4), np.zeros(SR * 4))
# ruido rosa (igual en L y R) con y sin una resonancia de +12 dB (Q 8) en 3 kHz
pL = pink(n); save("pink.wav", pL, pL)
r = peak(pL, 3000, 12, 8); save("pinkres.wav", r, r)
# resonancia que se mueve de 1 a 4 kHz y vuelve (filtro variable por tramos de 10 ms)
y = np.zeros(n); zi = None; seg = SR // 100
for i in range(0, n, seg):
    f0 = 2000 * 2 ** np.sin(2 * np.pi * i / n)
    A = 10 ** (12 / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / 16
    bb = [1 + al * A, -2 * np.cos(w), 1 - al * A]; aa = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    if zi is None: zi = np.zeros(2)
    y[i:i + seg], zi = sg.lfilter(bb, aa, pL[i:i + seg], zi=zi)
save("pinkmove.wav", y, y)
# estereo: medio = rosa limpio; lados = otro rosa (-6 dB) con resonancia de +12 dB en 5 kHz
pS = pink(n) * a(-6); sR = peak(pS, 5000, 12, 8)
save("sideres.wav", pL + sR, pL - sR)
# 808 reales de la libreria (F#1 46 Hz y A1 55 Hz), uno cada segundo, 8 s
L = pathlib.Path.home() / "Music/ClaudeBeats/libreria_urbana"
out = np.zeros((SR * 8, 2))
for k, p in enumerate(["Trap/07 808 y Bajos/trap_bajo_01_Fs1.wav", "Drill/07 808 y Bajos/drill_bajo_02_A1.wav"] * 4):
    x, sr = sf.read(L / p, always_2d=True)
    if sr != SR: x = sg.resample_poly(x, SR, sr, axis=0)
    x = x[:SR]
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    out[k * SR:k * SR + len(x)] += x[:, :2]
out *= a(-3) / np.abs(out).max(); save("808.wav", out[:, 0], out[:, 1])
# musica real: 20 s del premaster de Nube baja
mp = pathlib.Path.home() / "Music/ClaudeBeats/Mezcla/nube_baja_mezcla_premaster_X20.wav"
if mp.exists():
    x, sr = sf.read(mp, start=int(40 * SR), frames=20 * SR)
    if sr == SR: sf.write(D / "music.wav", x.astype(np.float32), SR, subtype="FLOAT")
print("ok", sorted(p.name for p in D.iterdir()))

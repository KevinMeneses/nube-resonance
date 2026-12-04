"""Compara los renders de tests/out con el modelo en numpy (mismo algoritmo) y con la teoria.
Sale con codigo 1 si algo falla. Los parametros de cada caso salen de tests/out/log.txt (los que REAPER tenia)."""
import numpy as np, soundfile as sf, pathlib, sys
from scipy import signal as sg
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from model import process, res_n, SR
D = pathlib.Path(__file__).parent / "out"; S = pathlib.Path(__file__).parent / "signals"
def load(name, d=D):
    x, sr = sf.read(d / f"{name}.wav", always_2d=True); assert sr == SR; return x
def has(name): return (D / f"{name}.wav").exists()
def rel(e, r): return 10 * np.log10((e ** 2).mean() / (r ** 2).mean() + 1e-30)
def rms_db(x): return 10 * np.log10((x ** 2).mean() + 1e-30)
def band(x, f0, f1, t0=1.0):
    """nivel medio (dB) de la banda f0..f1 desde t0 s (deja pasar el arranque de la deteccion)"""
    seg = x[int(t0 * SR):, 0]; X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / SR)
    return 10 * np.log10(X[(f >= f0) & (f < f1)].mean() + 1e-30)
def lufs(x):
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1, -2, 1], [1, -1.99004745483398, 0.99007225036621]
    y = sg.lfilter(b2, a2, sg.lfilter(b1, a1, x, axis=0), axis=0)
    n, h = int(0.4 * SR), int(0.1 * SR)
    z = np.array([np.mean(y[i:i + n] ** 2, 0).sum() for i in range(0, len(y) - n + 1, h)])
    l = -0.691 + 10 * np.log10(z + 1e-20); z = z[l > -70]
    r_ = -0.691 + 10 * np.log10(z.mean()) - 10
    return -0.691 + 10 * np.log10(z[-0.691 + 10 * np.log10(z) > r_].mean())

# parametros que REAPER tenia en cada caso (despues de cargar el preset) y la senal de entrada
PARAMS, SRC = {}, {}
for line in (D / "log.txt").read_text().splitlines():
    if line.startswith("caso "):
        f = line.split(); SRC[f[1]] = f[2]
        PARAMS[f[1]] = {int(k): float(v) for k, v in (t.split("=") for t in f[3:])}

fails = 0
def scalar(name, got, want, tol):
    global fails
    ok = abs(got - want) <= tol; fails += not ok
    print(f"{'OK ' if ok else 'MAL'} {name:62s} {got:+9.2f}   (esperado {want:+.2f} ± {tol})")
def null(name, got): inrange(name, got, -400, -120)
def inrange(name, got, lo, hi):
    global fails
    ok = lo <= got <= hi; fails += not ok
    print(f"{'OK ' if ok else 'MAL'} {name:62s} {got:+9.2f}   (entre {lo:+.2f} y {hi:+.2f})")
def inp(name):
    x = load(SRC[name][:-4], S); return x[:len(load(name))]

for name in PARAMS:
    if not has(name): fails += 1; print("MAL", name, "no se renderizo"); continue
    x = load(name)
    if not np.all(np.isfinite(x)) or np.abs(x).max() > 4:
        fails += 1; print("MAL", name, "tiene NaN o pasa de +12 dBFS")

print("--- contra el modelo en numpy (mismo algoritmo, escrito aparte)")
for name in [n for n in PARAMS if n.startswith(("m_", "preset"))]:
    y = load(name); ref = process(inp(name), PARAMS[name])
    null(f"{name}: residuo contra el modelo (dB)", rel(y - ref, ref))

print("--- teoria")
# sin reduccion la salida es la entrada (la reconstruccion es exacta y REAPER compensa la latencia)
for name in ("null_d0", "null_mix0"):
    if name in PARAMS: null(f"{name}: salida - entrada (dB)", rel(load(name) - inp(name), inp(name)))
for name in ("lat_low", "lat_norm", "lat_high"):
    if name not in PARAMS: continue
    y = load(name)[:, 0]; x = inp(name)[:, 0]
    lag = np.argmax(sg.correlate(y, x, "full", method="fft")) - (len(x) - 1)
    on = np.argmax(np.abs(y) > 1e-4)
    scalar(f"{name}: N = {res_n(PARAMS[name][13])}; corrimiento (muestras)", lag, 0, 0)
    scalar(f"{name}: arranque de la rafaga (muestra)", on, 48000, 1)
    null(f"{name}: salida - entrada (dB)", rel(y - x, x))
if "res_on" in PARAMS:
    y, x = load("res_on"), inp("res_on")
    d3 = band(y, 2800, 3200) - band(x, 2800, 3200)
    inrange("res_on: la resonancia de 3 kHz baja (dB)", d3, -6.5, -2)
    for f0, f1 in ((200, 1000), (1000, 2200), (4000, 8000), (8000, 16000)):
        inrange(f"res_on: {f0}-{f1} Hz casi intacto (dB)", band(y, f0, f1) - band(x, f0, f1), -0.5, 0.05)
if "res_delta" in PARAMS and "res_on" in PARAMS:
    null("res_delta: procesada + lo que quita = entrada (dB)", rel(load("res_on") + load("res_delta") - inp("res_on"), inp("res_on")))
    inrange("res_delta: lo que quita esta en 3 kHz (dB sobre 1 kHz)", band(load("res_delta"), 2800, 3200) - band(load("res_delta"), 800, 1200), 15, 80)
if "res_out" in PARAMS:
    y, x = load("res_out"), inp("res_out")
    inrange("res_out: con rango 150-1200 Hz la resonancia de 3 kHz no se toca", band(y, 2800, 3200) - band(x, 2800, 3200), -0.05, 0.05)
if "pink_on" in PARAMS:
    y, x = load("pink_on"), inp("pink_on")
    for f0, f1 in ((200, 1000), (1000, 4000), (4000, 16000)):
        inrange(f"pink_on: rosa sin resonancia {f0}-{f1} Hz casi intacto (dB)", band(y, f0, f1) - band(x, f0, f1), -0.4, 0.05)
if "move_on" in PARAMS:
    y, x = load("move_on"), inp("move_on")
    inrange("move_on: la resonancia que se mueve baja (dB, 1-4 kHz)", band(y, 1000, 4000) - band(x, 1000, 4000), -4, -0.5)
    inrange("move_on: 8-16 kHz casi intacto (dB)", band(y, 8000, 16000) - band(x, 8000, 16000), -0.3, 0.05)
if "side_solos" in PARAMS:
    y, x = load("side_solos"), inp("side_solos")
    m = lambda z: (z[:, 0] + z[:, 1]) / 2; s = lambda z: (z[:, 0] - z[:, 1]) / 2
    null("side_solos: el medio pasa intacto (dB)", rel(m(y) - m(x), m(x)))
    ys, xs = np.c_[s(y), s(y)], np.c_[s(x), s(x)]
    inrange("side_solos: la resonancia de 5 kHz de los lados baja (dB)", band(ys, 4700, 5300) - band(xs, 4700, 5300), -6.5, -1.5)
if "side_solom" in PARAMS:
    y, x = load("side_solom"), inp("side_solom")
    s = lambda z: (z[:, 0] - z[:, 1]) / 2
    null("side_solom: los lados pasan intactos (dB)", rel(s(y) - s(x), s(x)))
if "silence" in PARAMS:
    scalar("silence: silencio sigue en silencio (pico)", np.abs(load("silence")).max(), 0, 1e-9)

print("--- presets (musica de Nube baja, 8 s)")
for p in range(1, 17):
    name = f"preset{p}"
    if name not in PARAMS: continue
    y, x = load(name), inp(name)
    inrange(f"{name}: volumen contra la entrada (LUFS)", lufs(y) - lufs(x), -3, 0.05)

print("FALLAS:", fails)
sys.exit(1 if fails else 0)

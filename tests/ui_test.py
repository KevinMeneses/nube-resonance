"""Prueba de la interfaz con el mouse real (cliclick / CGEvent) en un REAPER propio: cada accion se verifica leyendo los
sliders. Cada seccion prepara su estado sin clics (ui.set), asi un clic perdido no arrastra a los demas casos.
No tocar el mouse ni el teclado mientras corre. Capturas en tests/out/ui_*.png. Uso: python tests/ui_test.py"""
import sys, pathlib, subprocess, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ui
fails = 0; lost = 0
def check(name, cond, got=""):
    global fails
    fails += not cond; print(f"{'OK ' if cond else 'MAL'} {name}  {got}", flush=True)
def act(name, fn, sl, want, tol=0.01, tries=3):
    """hace la accion y verifica el slider; si no cambio nada la repite (REAPER a veces pierde un clic inyectado)"""
    global lost
    before = ui.param(sl); v = before
    for i in range(tries):
        fn(); v = ui.param(sl)
        if abs(v - want) <= tol or abs(v - before) > 1e-9: break
        lost += 1
    check(name, abs(v - want) <= tol, f"slider {sl} = {v:g} (esperado {want:g})")
    return v
def dclk(name, x, y, sl, want, reset, tol=0.01, tries=5):
    """doble clic hasta llegar al valor (si REAPER pierde un apreton el doble clic queda como clic simple); reset() vuelve
    al estado de antes en cada intento. x puede ser una funcion (la posicion depende del estado)."""
    global lost
    for i in range(tries):
        reset(); ui.dclick(x() if callable(x) else x, y); v = ui.param(sl)
        if abs(v - want) <= tol: break
        lost += 1
    check(name, abs(v - want) <= tol, f"slider {sl} = {v:g} (esperado {want:g})")
def dragchk(name, args, sl, ok, reset=None, tries=5):
    global lost
    for i in range(tries):
        if reset: reset()
        v0 = ui.param(sl); ui.drag(*args); v1 = ui.param(sl)
        if v1 != v0: break
        lost += 1
    check(name, ok(v0, v1), f"{v0:g} -> {v1:g}")
    return v1

DEF = {1: 6, 2: 50, 3: 50, 4: 10, 5: 120, 6: 150, 7: 20000, 8: 0, 9: 100, 10: 0}
wid = ui.start(preset=0)
try:
    L = ui.layout()
    ui.shot(ui.OUT / "ui_1_inicio.png", wid)
    # ---- referencia y estereo
    for k, n in ((1, "Su promedio"), (2, "Las dos"), (0, "Vecinas")):
        act(f"Referencia: {n}", lambda k=k: ui.click(*L["ref"](k)), 11, k)
    for k, n in ((1, "Medio / lados"), (2, "Solo medio"), (3, "Solo lados"), (0, "Enlazado")):
        act(f"Estereo: {n}", lambda k=k: ui.click(*L["st"](k)), 12, k)
    # ---- botones de arriba
    ui.set(13, 1); ui.set(14, 0)
    act("Resolucion: Normal -> Alta", lambda: ui.click(*L["res"]), 13, 2)
    ui.shot(ui.OUT / "ui_2_alta.png", wid)
    act("Resolucion: Alta -> Baja latencia", lambda: ui.click(*L["res"]), 13, 0)
    act("Resolucion: Baja latencia -> Normal", lambda: ui.click(*L["res"]), 13, 1)
    act("Solo lo que quita", lambda: ui.click(*L["delta"]), 14, 1)
    ui.shot(ui.OUT / "ui_3_delta.png", wid)
    act("Solo lo que quita: apagar", lambda: ui.click(*L["delta"]), 14, 0)
    # ---- perillas: arrastrar arriba sube, doble clic = por defecto (desde un valor bajo, para que el arrastre se note)
    LOW = {1: 3, 2: 30, 3: 30, 4: 5, 5: 60, 6: 100, 7: 5000, 8: -1, 9: 50, 10: -3}
    NAMES = ["Profundidad", "Sensibilidad", "Agudeza", "Ataque", "Relajacion", "Desde", "Hasta", "Inclinacion", "Mezcla", "Salida"]
    for i, n in enumerate(NAMES):
        s = i + 1; kx, ky = L["knob"](i)
        dragchk(f"{n}: arrastrar arriba lo sube", (kx, ky, kx, ky - 40), s, lambda a, b: b > a, lambda s=s: ui.set(s, LOW[s]))
        dclk(f"{n}: doble clic = {DEF[s]:g}", kx, ky, s, DEF[s], lambda s=s: ui.set(s, LOW[s]), max(0.01, DEF[s] * 0.001))
    kx, ky = L["knob"](0); ui.set(1, 6)
    v0 = ui.param(1); ui.cc(f"m:{ui.pt(kx, ky)}"); ui.wheel(5); v1 = ui.param(1)
    check("Profundidad: rueda arriba la sube", v1 > v0, f"{v0:g} -> {v1:g}")
    kx, ky = L["knob"](9); ui.set(10, 0)
    dragchk("Salida: arrastrar abajo la baja", (kx, ky, kx, ky + 40), 10, lambda a, b: b < 0, lambda: ui.set(10, 0))
    check("Las perillas no tocaron los botones", ui.param(11) == 0 and ui.param(12) == 0 and ui.param(13) == 1)
    # ---- grafica de lo que quita: arrastrar abajo = mas profundidad; doble clic = 6 dB
    ui.set(1, 6); gx_, gy_ = L["red"]
    dragchk("Grafica: arrastrar abajo sube la profundidad", (gx_, gy_, gx_, gy_ + 40), 1, lambda a, b: b > a + 1,
            lambda: ui.set(1, 6))
    dclk("Grafica: doble clic = 6 dB", gx_, gy_, 1, 6, lambda: ui.set(1, 9))
    # ---- bordes del rango
    ui.set(6, 150); ui.set(7, 20000); hy_ = L["handle_y"]
    dragchk("Desde: arrastrar a 500 Hz", (L["f2x"](150), hy_, L["f2x"](500), hy_), 6, lambda a, b: 440 < b < 570,
            lambda: ui.set(6, 150))
    ui.set(7, 8000)
    dragchk("Hasta: arrastrar a 4 kHz", (L["f2x"](8000), hy_, L["f2x"](4000), hy_), 7, lambda a, b: 3500 < b < 4600,
            lambda: ui.set(7, 8000))
    ui.set(6, 500); ui.set(7, 4000)
    dragchk("Desde: no pasa a Hasta (tope = 4000 / 1.12 = 3571)", (L["f2x"](500), hy_, L["f2x"](10000), hy_), 6,
            lambda a, b: abs(b - 3571) < 2, lambda: ui.set(6, 500))
    ui.shot(ui.OUT / "ui_4_rango.png", wid)
    dclk("Desde: doble clic = 150 Hz", L["f2x"](500), hy_, 6, 150, lambda: ui.set(6, 500), 1)
    dclk("Hasta: doble clic = 20 kHz", L["f2x"](4000), hy_, 7, 20000, lambda: ui.set(7, 4000), 1)
    # ---- presets: abrir el menu y elegir la fila 1 (la 0 es el titulo) con un clic
    check("Presets: se abre el menu", ui.menu_pick(*L["presets"], 1))
    p = [ui.param(s) for s in (1, 2, 4, 5, 6, 7)]
    check("Preset 'Voz trap / drill': 6 dB, 55 %, 5 ms, 80 ms, 1.5-8 kHz", p == [6, 55, 5, 80, 1500, 8000], f"{p}")
    check("Preset: el selector vuelve a '-'", ui.param(15) == 0, f"{ui.param(15):g}")
    ui.shot(ui.OUT / "ui_5_preset.png", wid)
    # el menu tambien se abre con clic derecho en la grafica: elegir "808 - notas que retumban" (fila 5)
    sx, sy_ = L["spec"]
    for _ in range(3):
        ui.flush(); ui.front()
        subprocess.run(["cliclick", "-w", "150", f"m:{ui.pt(sx, sy_)}", f"rc:{ui.pt(sx, sy_)}"], check=True); time.sleep(0.8)
        m = [w for w in ui.windows() if len(w) < 6 or not w[5].strip()]
        if m: break
    if m:
        q = f"{int(m[0][1]) + 100},{int(m[0][2]) + 17 + 24 * 5}"
        subprocess.run(["cliclick", "-w", "150", f"m:{q}", f"dd:{q}", f"du:{q}"], check=True); time.sleep(0.6)
    check("Clic derecho en la grafica abre los presets", bool(m))
    p = [ui.param(s) for s in (6, 7, 11, 13)]
    check("Preset '808 - notas que retumban': 30-250 Hz, su promedio, alta resolucion", p == [30, 250, 1, 2], f"{p}")
    ui.shot(ui.OUT / "ui_6_fin.png", wid)
finally:
    ui.stop()
print(f"\nclics perdidos y repetidos: {lost}\nFALLAS: {fails}")
sys.exit(1 if fails else 0)

"""Captura de la ventana en un REAPER propio (-newinst) con la musica sonando (fader en -inf: no suena).
Uso: python tests/captura.py [preset] [archivo.png] [slider=valor ...]   (por defecto docs/captura.png)"""
import sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ui
preset = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ui.ROOT / "docs/captura.png"
try:
    wid = ui.start(preset)
    for a in sys.argv[3:]:
        n, v = a.split("="); ui.set(int(n), float(v))
    time.sleep(6)
    ui.shot(out, wid); print("captura", out, ui.GW, "x", ui.GH)
finally:
    ui.stop()

#!/bin/zsh
# Para probar a mano esta version sin tocar la instalada: enlaza este nube_resonance.jsfx en Effects/Nube Resonance Dev.
# En REAPER: FX browser -> carpeta "Nube Resonance Dev" (o busca "Nube Resonance Dev/nube_resonance"). Al terminar:
# tests/probar.sh limpiar
cd "$(dirname "$0")/.."
DEV="$HOME/Library/Application Support/REAPER/Effects/Nube Resonance Dev"
if [ "$1" = limpiar ]; then
  rm -f "$DEV/nube_resonance.jsfx"; rmdir "$DEV" 2>/dev/null; echo "Borrado Nube Resonance Dev"
else
  mkdir -p "$DEV"; ln -sf "$PWD/nube_resonance.jsfx" "$DEV/nube_resonance.jsfx"
  echo "Listo: en REAPER, FX browser -> JS -> Nube Resonance Dev. Para quitarlo: tests/probar.sh limpiar"
fi

#!/bin/zsh
# Instala Nube Resonance en REAPER (macOS) como enlace: los cambios del repo se ven al volver a insertar el FX.
set -e
DST="$HOME/Library/Application Support/REAPER/Effects/Nube Resonance"
cd "$(dirname "$0")"
mkdir -p "$DST"
ln -sf "$PWD/nube_resonance.jsfx" "$DST/nube_resonance.jsfx"
echo "Listo: en REAPER busca \"Nube Resonance\" en el navegador de FX (JS: Nube Resonance)."

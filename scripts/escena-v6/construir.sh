#!/usr/bin/env bash
# Regenera public/escaner/escaner_web.glb y public/escaner/secciones.json con el mesoscopio simplificado.
#
# Uso: sh scripts/escena-v6/construir.sh ruta/al/mesoscopio_v6_ensamble_derecho.glb
# Requisitos: python3 -m pip install numpy DracoPy mapbox_earcut
set -eu
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
SALIDA="$RAIZ/public/escaner/escaner_web.glb"
TMP="$(mktemp -d)"
"${PYTHON:-python3}" "$AQUI/escena.py" "$1" "$SALIDA" "$TMP/nuevo.glb" "$TMP/secciones.json"
mv "$TMP/nuevo.glb" "$SALIDA"
mv "$TMP/secciones.json" "$RAIZ/public/escaner/secciones.json"
rmdir "$TMP"
sed -i "s/GLB_ESTIMADO = [0-9]*/GLB_ESTIMADO = $(wc -c < "$SALIDA" | tr -d ' ')/" "$RAIZ/src/components/EscanerHero.jsx"

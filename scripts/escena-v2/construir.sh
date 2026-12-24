#!/usr/bin/env bash
# Regenera public/escaner/escaner_web.glb y public/escaner/secciones.json con el mesoscopio v2.
#
# Requisitos:
#   - Python 3 con cadquery y numpy  (python3 -m pip install cadquery numpy)
#   - Node 22 y, una vez, `npm install` dentro de esta carpeta
#
# Pasos:
#   1. escena.py  genera las piezas del modelo paramétrico (mesoscopio.py), las agrupa por
#                 nodo y material y muestrea la animación (cámara, mesa, brazo, altura, filtro, luz).
#   2. armar.mjs  arma el GLB y toma la calabaza escaneada de la escena anterior.
#   3. gltf-transform: quita fotogramas redundantes, baja texturas a 1024 px, WebP y Draco.
set -eu
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
PY="${PYTHON:-python3}"
FUENTE="${1:-$RAIZ/public/escaner/escaner_web.glb}"  # toma de aquí la calabaza escaneada
GT="npx --yes @gltf-transform/cli@4"
TMP="$(mktemp -d)"

"$PY" "$AQUI/escena.py" "$TMP"
node "$AQUI/armar.mjs" "$TMP" "$FUENTE" "$TMP/crudo.glb"
$GT resample "$TMP/crudo.glb" "$TMP/1.glb"
$GT resize "$TMP/1.glb" "$TMP/2.glb" --width 1024 --height 1024
$GT webp "$TMP/2.glb" "$TMP/3.glb" --quality 80
$GT draco "$TMP/3.glb" "$RAIZ/public/escaner/escaner_web.glb"
cp "$TMP/crudo.secciones.json" "$RAIZ/public/escaner/secciones.json"
rm -r "$TMP"
echo "Listo: public/escaner/escaner_web.glb ($(wc -c < "$RAIZ/public/escaner/escaner_web.glb") bytes)"
echo "Recuerda actualizar GLB_ESTIMADO en src/components/EscanerHero.jsx con ese tamaño."

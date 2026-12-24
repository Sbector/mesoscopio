#!/usr/bin/env sh
# Aligera la escena del escáner para la web.
# Entrada: el GLB exportado de Blender (src/web_export/escaner_web.glb).
# Salida: public/escaner/escaner_web.glb, que es el que carga el sitio.
#
# Pasos:
#   1. resample: quita fotogramas clave redundantes de la animación.
#   2. resize:   baja el mapa de normales de la calabaza a 1024 px.
#   3. webp:     pasa las texturas de PNG a WebP.
#   4. draco:    comprime las mallas (el sitio las descomprime con /draco/).
set -eu

ENTRADA="${1:-src/web_export/escaner_web.glb}"
SALIDA="${2:-public/escaner/escaner_web.glb}"
TMP="$(mktemp -d)"
GT="npx --yes @gltf-transform/cli@4"

$GT resample "$ENTRADA" "$TMP/1.glb"
$GT resize "$TMP/1.glb" "$TMP/2.glb" --width 1024 --height 1024 --pattern "Calabaza_normal"
$GT webp "$TMP/2.glb" "$TMP/3.glb" --quality 85
$GT draco "$TMP/3.glb" "$SALIDA"

rm -r "$TMP"
echo "Listo: $SALIDA"
echo "Recuerda actualizar GLB_ESTIMADO en src/components/EscanerHero.jsx con el nuevo tamaño en bytes."

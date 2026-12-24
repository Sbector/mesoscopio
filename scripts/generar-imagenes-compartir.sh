#!/bin/sh
# Genera las imágenes para compartir en redes (Open Graph / Twitter card) de cada objeto.
# Toma el primer cuadro del video de vista previa (public/previews/<slug>.webm)
# y lo centra en un lienzo blanco de 1200 x 630 px: public/og/<slug>.jpg
# También arma public/og/mesoscopio.jpg, la imagen de respaldo para objetos sin video.
#
# Requiere ffmpeg.
#   pnpm generar:compartir                 rehace todas las imágenes
#   sh scripts/generar-imagenes-compartir.sh --solo-nuevas
#       solo los objetos sin imagen o cuyo video cambió (según git).
#       Es lo que usa la acción "Render model previews" después de hacer los videos.
set -e

cd "$(dirname "$0")/.."
mkdir -p public/og

SOLO_NUEVAS=false
[ "$1" = "--solo-nuevas" ] && SOLO_NUEVAS=true

# Videos nuevos o modificados que git todavía no tiene guardados.
cambiados=$(git status --porcelain -- public/previews/ 2>/dev/null | sed 's/^...//' | grep '\.webm$' || true)

for video in public/previews/*.webm; do
  [ -e "$video" ] || continue
  slug=$(basename "$video" .webm)
  destino="public/og/$slug.jpg"
  if $SOLO_NUEVAS && [ -e "$destino" ] && ! echo "$cambiados" | grep -qx "$video"; then
    continue
  fi
  ffmpeg -v error -y -i "$video" -frames:v 1 \
    -vf "scale=-2:600:flags=lanczos,pad=1200:630:(ow-iw)/2:(oh-ih)/2:white" \
    -q:v 3 "$destino"
  echo "$destino"
done

# Respaldo: tres objetos lado a lado (solo si falta, o al rehacer todo).
if ! $SOLO_NUEVAS || [ ! -e public/og/mesoscopio.jpg ]; then
  ffmpeg -v error -y \
    -i public/previews/rana.webm -i public/previews/bronce.webm -i public/previews/thevetia.webm \
    -filter_complex "[0]trim=end_frame=1,scale=400:400[a];[1]trim=end_frame=1,scale=400:400[b];[2]trim=end_frame=1,scale=400:400[c];[a][b][c]hstack=3,pad=1200:630:0:(oh-ih)/2:white" \
    -frames:v 1 -q:v 3 public/og/mesoscopio.jpg
  echo "public/og/mesoscopio.jpg"
fi

#!/bin/sh
# Genera las imágenes para compartir en redes (Open Graph / Twitter card) de cada objeto.
# Toma el primer cuadro del video de vista previa (public/previews/<slug>.webm)
# y lo centra en un lienzo blanco de 1200 x 630 px: public/og/<slug>.jpg
# También arma public/og/mesoscopio.jpg, la imagen de respaldo para objetos sin video.
#
# Uso: pnpm generar:compartir   (requiere ffmpeg)
# Vuelve a correrlo cuando agregues un objeto o cambie su video.
set -e

cd "$(dirname "$0")/.."
mkdir -p public/og

for video in public/previews/*.webm; do
  slug=$(basename "$video" .webm)
  ffmpeg -v error -y -i "$video" -frames:v 1 \
    -vf "scale=-2:600:flags=lanczos,pad=1200:630:(ow-iw)/2:(oh-ih)/2:white" \
    -q:v 3 "public/og/$slug.jpg"
  echo "public/og/$slug.jpg"
done

# Respaldo: tres objetos lado a lado.
ffmpeg -v error -y \
  -i public/previews/rana.webm -i public/previews/bronce.webm -i public/previews/thevetia.webm \
  -filter_complex "[0]trim=end_frame=1,scale=400:400[a];[1]trim=end_frame=1,scale=400:400[b];[2]trim=end_frame=1,scale=400:400[c];[a][b][c]hstack=3,pad=1200:630:0:(oh-ih)/2:white" \
  -frames:v 1 -q:v 3 public/og/mesoscopio.jpg
echo "public/og/mesoscopio.jpg"

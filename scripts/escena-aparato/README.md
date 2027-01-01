# Escena del inicio: el aparato (versión 0.3)

La animación del inicio sale del ensamble de la revisión 0.3.8 del aparato, con el celular derecho
y el disco grande puesto sobre el plato.

- `escena.py`: separa las piezas por su nombre, las regresa a su marco de movimiento y escribe el GLB
  con la animación. `SECCIONES` define las 7 cámaras y sus tiempos, `estado(t)` mueve el plato, el brazo,
  la distancia, el filtro, el objeto y la luz, y `vista(i, u)` mueve la cámara.
- `construir.sh`: lo corre y reemplaza los archivos de `public/escaner/`.

La calabaza escaneada se toma del GLB publicado. La rosca del sinfín se rehace, porque la original pesa
180 mil triángulos, y se quitan las letras grabadas de la placa del teléfono.

## Cambiar de revisión

1. Exporta el ensamble nuevo como `ensamble_derecho.glb` (en mm, Z arriba, brazo a 45°, lente a 140 mm).
2. Si cambiaron los nombres de las piezas, actualiza `PIEZAS`. Si cambiaron las medidas, revisa `ZP`,
   `WX`, `WZ`, `Z_PLATO` y `TH_MIN` (ángulo mínimo del brazo con el lente a `D_CAPTURA`).
   `D_CAPTURA` es la distancia de la captura: a 180 mm la calabaza acostada (12 cm) ocupa como máximo
   el 64 % del ancho de la foto con la cámara principal del S24 FE (24 mm equivalentes, celular derecho).
3. `sh scripts/escena-aparato/construir.sh ruta/al/ensamble.glb`
4. Revisa los textos de cada paso en `src/data/escaner.ts`; llevan la misma clave que la cámara.

El estilo (plano o realista) lo aplica el sitio: ver `src/components/escaner/`.

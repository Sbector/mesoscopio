# Escena del inicio: mesoscopio v2

La animación del inicio se genera desde el modelo paramétrico del prototipo actual
(Propuesta 3: poste con husillo y manivela, brazo con viga de acrílico, módulo del
teléfono con luz polarizada y filtro con engrane, mesa giratoria y fondo negro).

- `mesoscopio.py` y `geo.py`: copia simplificada del modelo del canal de diseño de piezas
  (`blender/escaner/mesoscopio_v2/src/`). Misma geometría y posiciones; se quitaron barrenos
  pequeños y tornillería oculta, y el sinfín es un cilindro con estrías.
- `escena.py`: guion de la animación. `SECCIONES` define las 7 cámaras y sus tiempos;
  `estado(t)` mueve la mesa, el brazo, la altura, la distancia, el filtro, el objeto y el flash;
  `camara(t)` mueve la cámara.
- `armar.mjs`: arma el GLB con los nombres que usa `EscanerHero.jsx`
  (`CAM_Web`, `FOV_Web`, `FLASH_Web`, `LUZ_Anillo`).

Para regenerar: `sh scripts/escena-v2/construir.sh` desde la raíz del repo.
Los textos de cada paso están en `src/data/escaner.ts`, con la misma clave que la cámara.

## Aspecto de la escena

El GLB no lleva el estilo: lo aplica el sitio al cargarlo, así que sirve con cualquier modelo.

- `src/components/escaner/plano.js`: dibujo técnico (aristas, líneas ocultas y silueta). Lo que cuelga
  del nodo `Objeto` conserva su textura. El arco con el ángulo usa los nodos `Brazo` y `Modulo1`.
- `src/components/escaner/realista.js`: materiales del modelo con luz de estudio y sombras.
- Colores, luces y estilo por omisión: `src/data/escaner.ts`. Para comparar: `/?estilo=plano` y `/?estilo=realista`.

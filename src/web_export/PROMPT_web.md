# Tarea: integrar la escena 3D del escáner en el sitio web existente

El sitio ya está funcionando (Astro, Tailwind, Three.js). Integra una sección controlada por scroll sin rediseñar ni romper lo demás. Revisa primero el proyecto y respeta sus convenciones y la versión de Three.js instalada.

## Archivos (cópialos a public/escaner/)
- escaner_web.glb: escena con un solo clip de animación (metros, Y arriba).
- estudio_tenue.hdr: entorno sintético equirrectangular.
- secciones.json: tramos de cámara con pInicio/pFin (avance 0 a 1) y nombres de pasos.

No asumas nada del .blend; todo está en estos archivos. Antes de programar, carga el GLB y lista sus nodos, cámaras, luces y clips.

## Nodos especiales
- gltf.cameras[0] (CAM_Web): cámara única ya animada, con los cortes incluidos.
- FOV_Web: scale.x = fov vertical en grados, calculado para 16:9.
- FLASH_Web: scale.x vale 1 en reposo y 3 al tomar foto.
- LUZ_Anillo: spot animado, es la luz principal.

## Animación
- AnimationMixer con el clip 0 en LoopOnce y clampWhenFinished; mixer.setTime(min(p, 0.999) * clip.duration), donde p es el progreso de la sección (contenedor alto con canvas sticky).
- Suaviza p con una interpolación ligera, pero no interpoles la cámara entre cortes.
- En cada cuadro: camera.fov desde FOV_Web (si aspect < 16/9, amplía el fov para conservar el encuadre horizontal), aspect, near 0.005 y updateProjectionMatrix().
- Renderiza solo cuando cambie p o el tamaño.

## Luz
- LUZ_Anillo domina: ignora la intensidad importada; empieza con intensity 0.08, decay 2, color cálido, y multiplícala por FLASH_Web.scale.x. Ajusta a ojo.
- El target del spot debe ser hijo de la luz en (0,0,-1) para que la siga.
- HDRI solo como scene.environment (PMREM), muy tenue (environmentIntensity 0.35 si la versión lo permite). No lo uses de fondo.
- Sin otras luces fuertes. Tone mapping ACES o AgX, salida sRGB. Sombras opcionales; si las activas, excluye Difusor y los vidrios.

## Textos e indicadores
- Deja aire para textos: en escritorio camera.setViewOffset para correr el modelo a la derecha (~18 %); en móvil, texto abajo.
- Un bloque de texto por tramo de secciones.json, con aparición suave. Usa textos provisionales, fáciles de editar en un solo archivo.
- Indicador discreto de tramo y avance. Con ?debug=1 muestra cámara activa, p y helpers de la luz.

## Calidad
Muestra un estado de carga, carga diferida al acercarse a la sección, limita pixelRatio a 2, libera recursos al salir y respeta prefers-reduced-motion (imagen fija por tramo).

Terminado cuando: el scroll recorre toda la animación en ambos sentidos, los cortes coinciden con secciones.json, se ve bien en móvil y escritorio y no hay errores en consola. Reporta lo que no hayas podido verificar.

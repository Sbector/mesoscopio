# Mesoscopio

Sitio web del Mesoscopio, un escáner 3D de mesa que usa un teléfono para fotogrametría con luz polarizada cruzada. El sitio presenta el dispositivo y funciona como un museo virtual de los objetos escaneados con él, curado por el público.

En línea: <https://mesosc.sbector.com>

## Qué hay en el sitio

- **Inicio**: presenta el museo, explica al desplazarse cómo funciona el escáner (escena 3D) y cierra con la invitación a participar. Textos en `src/data/inicio.ts` y `src/data/escaner.ts`.
- **Objetos** (`/modelos`): galería de objetos escaneados; cada uno tiene su ficha y un visor 3D.
- **Avances** (`/avances`): estado del aparato por partes y novedades con fecha, fotos, videos y documentos. Se editan en Pages CMS (Avances del aparato y Estado del aparato).
- **Acerca de** (`/about`): el proyecto, formas de participar y apoyo.

## Tecnología

- [Astro](https://astro.build) 6 con React.
- [three.js](https://threejs.org) y react-three-fiber / drei para los visores 3D.
- Tailwind CSS 4.
- [Pages CMS](https://pagescms.org) para editar las fichas de objetos y los textos (configuración en `.pages.yml`).

## Estructura

```text
public/
  models/        Modelos GLB de los objetos (los sube Pages CMS)
  avances/       Videos y PDF de los avances (los sube Pages CMS)
  previews/      Videos WebM de vista previa (los genera la acción de GitHub)
  escaner/       Escena GLB del escáner para el inicio
  draco/         Decodificador Draco para modelos comprimidos
src/
  assets/avances/ Fotos de los avances; Astro las aligera al publicar
  data/avances/  Un .md por avance; data/estado/ tiene el resumen por partes
  data/modelos/  Una ficha .md por objeto (título, descripción, modelo)
  data/landing/  Textos de las páginas
  components/    Componentes Astro y React (visores, secciones)
  layouts/       Plantilla común de las páginas
  pages/         Rutas del sitio
  web_export/    Escena anterior del escáner tal como salió de Blender
scripts/
  render-preview.js     Genera los videos de vista previa
  escena-v6/            Genera la escena del inicio con el mesoscopio simplificado v6 (ver su README)
  escena-v2/            Escena anterior, con el mesoscopio v2
  optimizar-escaner.sh  Aligeraba la escena anterior; no usar con las escenas v2 y v6
```

## Trabajar en local

Requiere Node 22.12 o superior y pnpm 10.

```sh
pnpm install
pnpm dev        # servidor local en http://localhost:4321
pnpm build      # compila el sitio en dist/
pnpm preview    # sirve dist/ para revisarlo antes de publicar
```

Otros comandos:

```sh
pnpm escena:v6 ensamble.glb   # regenera public/escaner/ con el mesoscopio v6 (requiere Python; ver scripts/escena-v6)
pnpm render:preview      # genera videos de vista previa (requiere pnpm preview corriendo y ffmpeg)
```

## Agregar un objeto

1. En Pages CMS, en **Modelos 3D**, crear una ficha con título, descripción y el archivo `.glb`.
2. Al guardar, Pages CMS hace un commit en la rama elegida en su selector de ramas, que debe ser `v0.2`.
3. La acción **Render model previews** genera el video de vista previa, lo sube al repositorio y pide a Netlify que vuelva a publicar.

## Publicación

El sitio se publica en Netlify desde la rama `v0.2`. La compilación se configura en el panel de Netlify (no hay `netlify.toml`): comando `pnpm build`, carpeta `dist`.

Cada pull request contra `v0.2` genera una vista previa en Netlify. Los cambios se publican al hacer merge.

### Acción de vistas previas

`.github/workflows/render-previews.yml` corre cuando cambian modelos o fichas en `v0.2`, o a mano desde la pestaña Actions. Necesita el secreto `NETLIFY_BUILD_HOOK_URL`, que debe ser un build hook de Netlify apuntando a la rama `v0.2`.

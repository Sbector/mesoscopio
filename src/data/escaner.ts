export const configEscaner = {
  glb: "/escaner/escaner_web.glb",
  hdr: "/escaner/estudio_tenue.hdr",
  secciones: "/escaner/secciones.json",
  colorFondo: "#111827",
  colorLuz: [1, 0.92, 0.82],
  intensidadLuz: 0.08,
  decayLuz: 2,
  intensidadEntorno: 0.35,
  fovOffsetEscritorio: 0.18,
  fovOffsetMovilY: 0.1,
  alturaTramoVh: 85,
  alturaExtraVh: 100,
  respuesta: 8,
  velocidadMaxima: 0.8,
  velocidadMaximaMovil: 0.35,
  snapEpsilon: 0.005,
};

export const textosInterfaz = {
  preparando: "Preparando el escáner 3D",
  cargando: "Cargando escáner 3D",
  error: "No se pudo cargar la escena del escáner.",
  paso: "Paso",
  pistaScroll: "Desliza para recorrer la captura",
};

export const textosSecciones = {
  CAM_02_Colocar: {
    titulo: "Coloca la pieza",
    texto:
      "Sube el objeto a la plataforma y ajusta la altura hasta que quede centrado en el encuadre.",
  },
  CAM_04_Polarizador: {
    titulo: "Ajusta el polarizador",
    texto:
      "Gira el filtro para controlar los reflejos y preparar la superficie antes de la primera toma.",
  },
  CAM_05_Vuelta_general: {
    titulo: "Primera vuelta",
    texto:
      "El brazo recorre el arco mientras la luz de anillo acompaña cada toma desde el ángulo elegido.",
  },
  CAM_06_Engranes_base: {
    titulo: "Engranes y precisión",
    texto:
      "El plato gira sobre la base motorizada para registrar cada detalle con un movimiento constante.",
  },
  CAM_07_Perfil_arco: {
    titulo: "Recorre el arco",
    texto:
      "Cada posición del brazo construye una nueva vista del objeto: perfil, altura y cercanía.",
  },
  CAM_09_Cenital: {
    titulo: "Vista cenital",
    texto:
      "Desde arriba, la cámara completa la segunda cara del escaneo y cierra el círculo de tomas.",
  },
  CAM_12_Cierre: {
    titulo: "Captura completa",
    texto:
      "La plataforma vuelve a reposo y el brazo se retrae con el conjunto de imágenes listo para procesar.",
  },
};

export const textoSeccionPorDefecto = {
  titulo: "Escaneo en curso",
  texto: "La escena recorre el proceso de captura del escáner.",
};

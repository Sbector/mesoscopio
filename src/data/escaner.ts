export const configEscaner = {
  glb: "/escaner/escaner_web.glb",
  hdr: "/escaner/estudio_tenue.hdr",
  secciones: "/escaner/secciones.json",
  draco: "/draco/",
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
  respuestaMovil: 14,
  velocidadMaxima: 0.8,
  velocidadMaximaMovil: 0.6,
  fraccionReposo: 0.5,
};

export const textosInterfaz = {
  preparando: "Preparando el escáner 3D",
  cargando: "Cargando escáner 3D",
  error: "No se pudo cargar la escena del escáner en este dispositivo.",
  verModelos: "Ver los objetos escaneados",
  paso: "",
  pistaScroll: "Desliza para recorrer la captura",
};

export const textosSecciones = {
  CAM_02_Colocar: {
    titulo: "Captura adaptable",
    texto:
      "Una plataforma ajustable permite trabajar con objetos de distintas dimensiones y mantenerlos dentro del área de captura.",
  },
  CAM_04_Polarizador: {
    titulo: "Iluminación polarizada",
    texto:
      "Un sistema de iluminación con polarización cruzada reduce los reflejos superficiales y permite registrar mejor la textura y el color de los objetos.",
  },
  CAM_05_Vuelta_general: {
    titulo: "Captura desde múltiples ángulos",
    texto:
      "El sistema combina distintas posiciones de cámara e iluminación para obtener imágenes que documentan la geometría del objeto.",
  },
  CAM_06_Engranes_base: {
    titulo: "Movimiento de precisión",
    texto:
      "Una plataforma motorizada controla la rotación del objeto y permite mantener movimientos constantes y repetibles durante la captura.",
  },
  CAM_07_Perfil_arco: {
    titulo: "Sistema de captura automatizado",
    texto:
      "El desplazamiento del brazo amplía los ángulos de observación y permite registrar diferentes perfiles y alturas del objeto.",
  },
  CAM_09_Cenital: {
    titulo: "Cobertura tridimensional",
    texto:
      "La combinación de vistas laterales y cenitales permite documentar distintas caras y superficies para construir una representación tridimensional más completa.",
  },
  CAM_12_Cierre: {
    titulo: "Del objeto al modelo digital",
    texto:
      "Las imágenes obtenidas conforman un registro visual que puede procesarse mediante fotogrametría para generar modelos tridimensionales de alta fidelidad.",
  },
};

export const textoSeccionPorDefecto = {
  titulo: "Escaneo en curso",
  texto: "La escena recorre el proceso de captura del escáner.",
};

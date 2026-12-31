export const configEscaner = {
  glb: "/escaner/escaner_web.glb",
  secciones: "/escaner/secciones.json",
  draco: "/draco/",
  colorLuz: [1, 0.92, 0.82],
  decayLuz: 2,
  fovOffsetEscritorio: 0.18,
  fovOffsetMovilY: 0.1,
  alturaTramoVh: 85,
  alturaExtraVh: 100,
  // Cada tarjeta reproduce su bloque de la animación y se detiene al terminar.
  velocidadBloque: 1.2, // veces la velocidad original al avanzar
  velocidadRetroceso: 3, // veces la velocidad original al regresar
  duracionMaximaSalto: 2.5, // segundos como máximo al saltar varias tarjetas
};

// Aspecto de la escena. Se puede ver cualquiera de los dos con ?estilo=plano o ?estilo=realista.
export type NombreEstilo = "plano" | "realista";
export const estiloPorOmision: NombreEstilo = "plano";

export const estilosEscaner = {
  // Dibujo técnico: líneas claras sobre papel azul; el objeto escaneado conserva su color.
  plano: {
    colorFondo: "#0b2f63",
    colorCentro: "#154a8f",
    colorLinea: "#d8ebff",
    rellenoSombra: "#0b3066",
    rellenoOscuro: "#103a76",
    rellenoClaro: "#2f6db8",
    colorBrillo: "#ffe6b0", // tiras LED y difusor encendidos
    colorOcultas: "#4378bb", // aristas tapadas por otra pieza
    anguloArista: 30, // grados entre caras para dibujar una arista
    luzObjeto: 2.4,
    intensidadLuz: 0.7,
  },
  // Materiales del modelo con luz de estudio y sombras.
  realista: {
    colorFondo: "#1b222d",
    colorCentro: "#5b6675",
    negroMinimo: 0.03,
    intensidadEntorno: 0.8,
    luzPrincipal: 1.9,
    luzContra: 2,
    intensidadLuz: 1.2,
  },
};

// Textos en español e inglés; el sitio muestra uno u otro según html[data-lang].
export const textosInterfaz = {
  preparando: { es: "Preparando el escáner 3D", en: "Preparing the 3D scanner" },
  cargando: { es: "Cargando escáner 3D", en: "Loading 3D scanner" },
  error: {
    es: "No se pudo cargar la escena del escáner en este dispositivo.",
    en: "The scanner scene could not be loaded on this device.",
  },
  verModelos: { es: "Ver los objetos escaneados", en: "See the scanned objects" },
  pistaScroll: { es: "Desliza para recorrer la captura", en: "Scroll to follow the capture" },
};

// Una entrada por cámara de public/escaner/secciones.json, en orden.
export const textosSecciones = {
  CAM_01_Objeto: {
    titulo: { es: "Coloca el objeto", en: "Place the object" },
    texto: {
      es: "El objeto se coloca sobre una mesa giratoria, frente a un fondo negro que lo aísla del entorno.",
      en: "The object rests on a turntable in front of a black backdrop that isolates it from its surroundings.",
    },
  },
  CAM_02_Altura: {
    titulo: { es: "Ajusta la altura", en: "Adjust the height" },
    texto: {
      es: "Una manivela sube o baja el brazo hasta alinearlo con el centro del objeto, y el teléfono se acerca a la distancia adecuada.",
      en: "A hand crank raises or lowers the arm until it lines up with the center of the object, and the phone moves to the right distance.",
    },
  },
  CAM_03_Luz: {
    titulo: { es: "Luz sin reflejos", en: "Light without glare" },
    texto: {
      es: "Alrededor del lente, la luz pasa por un filtro polarizador. Un segundo filtro frente a la cámara se gira para eliminar los brillos y conservar el color real de la superficie.",
      en: "Around the lens, light passes through a polarizing filter. A second filter in front of the camera is turned to remove glare and keep the true color of the surface.",
    },
  },
  CAM_04_Giro: {
    titulo: { es: "La mesa gira", en: "The table turns" },
    texto: {
      es: "La mesa gira por pasos y, en cada pausa, el teléfono toma una fotografía hasta completar una vuelta.",
      en: "The table turns in steps, and the phone takes a photograph at each pause until it completes a full turn.",
    },
  },
  CAM_05_Brazo: {
    titulo: { es: "El brazo cambia de ángulo", en: "The arm changes angle" },
    texto: {
      es: "Al terminar cada vuelta, el brazo sube en arco alrededor del objeto y la mesa vuelve a girar, para fotografiarlo desde distintas alturas.",
      en: "After each turn, the arm rises in an arc around the object and the table turns again, photographing it from different heights.",
    },
  },
  CAM_06_Voltear: {
    titulo: { es: "Todas sus caras", en: "Every side" },
    texto: {
      es: "Una vista casi cenital completa la parte superior. Después, el objeto se voltea y la captura se repite para registrar también su base.",
      en: "A nearly overhead view completes the top. The object is then turned over and the capture is repeated to record its base as well.",
    },
  },
  CAM_07_Modelo: {
    titulo: { es: "Del objeto al modelo 3D", en: "From object to 3D model" },
    texto: {
      es: "Las fotografías se procesan con fotogrametría: un programa encuentra puntos en común entre ellas y reconstruye la forma y el color del objeto en un modelo tridimensional.",
      en: "The photographs are processed with photogrammetry: software finds points shared between them and rebuilds the object's shape and color as a three-dimensional model.",
    },
  },
};

export const textoSeccionPorDefecto = {
  titulo: { es: "Escaneo en curso", en: "Scan in progress" },
  texto: {
    es: "La escena recorre el proceso de captura del escáner.",
    en: "The scene follows the scanner's capture process.",
  },
};

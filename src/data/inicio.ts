// Textos de la apertura y el cierre del inicio, en español e inglés.
// El sitio muestra uno u otro según html[data-lang].
export const apertura = {
  titulo: { es: "Un museo curado por el público", en: "A museum curated by the public" },
  texto: {
    es: "Mesoscopio es un museo virtual en formación. Su colección comienza con los primeros objetos escaneados en 3D y se abrirá a los que el público considere valiosos.",
    en: "Mesoscopio is a virtual museum in the making. Its collection begins with the first objects scanned in 3D and will open to those the public considers valuable.",
  },
  verEscaner: { es: "Cómo se escanea un objeto", en: "How an object is scanned" },
};

export const cierre = {
  titulo: { es: "¿Qué objeto conservarías?", en: "Which object would you preserve?" },
  texto: {
    es: "El escáner sigue en desarrollo. Cuando comiencen las campañas de escaneo, cualquier persona podrá proponer un objeto para el museo.",
    en: "The scanner is still in development. Once the scanning campaigns begin, anyone will be able to propose an object for the museum.",
  },
  verAvances: { es: "Cómo va el aparato", en: "How the device is coming along", href: "/avances" },
};

export const botones = {
  coleccion: { es: "Ver la colección", en: "See the collection", href: "/modelos" },
  participar: { es: "Cómo participar", en: "How to take part", href: "/about", ancla: "#participar" },
};

// Objetos que se muestran en la apertura. `id` es el archivo de src/data/modelos;
// si una ficha se retira, su objeto deja de mostrarse aquí.
export const objetosApertura = [
  {
    id: "boletus",
    imagen: "/inicio/boletus.webp",
    nombre: { es: "Boletus", en: "Boletus" },
    detalle: { es: "Sierra de Santa Rosa, Guanajuato", en: "Sierra de Santa Rosa, Guanajuato" },
  },
  {
    id: "thevetia",
    imagen: "/inicio/thevetia.webp",
    nombre: { es: "Semilla de Cascabela thevetia", en: "Cascabela thevetia seed" },
    detalle: { es: "San Cristóbal de la Barranca, Jalisco", en: "San Cristóbal de la Barranca, Jalisco" },
  },
  {
    id: "bronce",
    imagen: "/inicio/bronce.webp",
    nombre: { es: "Recipiente de bronce", en: "Bronze vessel" },
    detalle: { es: "25 x 7.4 x 7.2 cm", en: "25 x 7.4 x 7.2 cm" },
  },
];

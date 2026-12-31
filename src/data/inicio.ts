// Textos de la apertura y el cierre del inicio, en español e inglés.
// El sitio muestra uno u otro según html[data-lang].
export const apertura = {
  titulo: { es: "Un museo curado por el público", en: "A museum curated by the public" },
  texto: {
    es: "Un museo virtual de objetos valiosos para las personas. Explora los primeros en 3D; los siguientes los propondrá el público.",
    en: "A virtual museum of objects that people consider valuable. Explore the first ones in 3D; the next will be proposed by the public.",
  },
  verEscaner: { es: "Cómo se escanea un objeto", en: "How an object is scanned" },
};

export const cierre = {
  titulo: { es: "¿Qué objeto conservarías?", en: "Which object would you preserve?" },
  texto: {
    es: "Las campañas de escaneo aún no comienzan, pero ya puedes contarnos cuál es y por qué es valioso para ti.",
    en: "The scanning campaigns have not started yet, but you can already tell us which one and why it matters to you.",
  },
  verAvances: { es: "Conoce el aparato que lo hará posible", en: "Meet the device that will make it possible", href: "/avances" },
};

// Contacto del proyecto. El enlace abre un correo con el asunto ya escrito.
export const correo = {
  direccion: "hola@sbector.com",
  enlace: (asunto: string) => `mailto:hola@sbector.com?subject=${encodeURIComponent(asunto)}`,
};

export const asuntos = {
  objeto: { es: "Un objeto para el museo", en: "An object for the museum" },
  centro: { es: "Quiero un mesoscopio en mi espacio", en: "I would like a mesoscopio in my space" },
  participar: { es: "Quiero participar en Mesoscopio", en: "I would like to take part in Mesoscopio" },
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

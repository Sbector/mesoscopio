// Datos para las fichas que se ven al compartir un objeto en redes
// (Open Graph para WhatsApp, Facebook, Telegram, etc. y Twitter/X card).
import fs from "node:fs";
import path from "node:path";

export const IMAGEN_RESPALDO = "/og/mesoscopio.jpg";
const MAX_DESCRIPCION = 200;

interface DatosObjeto {
  title: string;
  description?: string;
  autor?: string;
  medidas?: string;
}

/**
 * Arma la descripción para compartir a partir de la descripción del objeto
 * y de los campos opcionales de autor y medidas (sin repetir lo que ya diga).
 * Ej.: "Rana, 2024 · 3.7 x 6 x 5.9 cm · Angelina Fernández. Objeto escaneado en 3D como parte del proyecto Mesoscopio."
 */
export function descripcionParaCompartir({ title, description, autor, medidas }: DatosObjeto): string {
  const lineas = (description ?? "")
    .split("\n")
    .map((l) => l.trim())
    .filter((l) => l && l.toLowerCase() !== title.trim().toLowerCase());

  const yaDice = (texto: string) => lineas.some((l) => l.toLowerCase().includes(texto.toLowerCase()));
  if (medidas?.trim() && !yaDice(medidas.trim())) lineas.push(medidas.trim());
  if (autor?.trim() && !yaDice(autor.trim())) lineas.push(`Autor: ${autor.trim()}`);

  // Las piezas se escanearon con distintas versiones del aparato y con ejercicios previos.
  const cierre = "Objeto escaneado en 3D como parte del proyecto Mesoscopio.";
  if (lineas.length === 0) return cierre;

  let texto = lineas.join(" · ");
  const limite = MAX_DESCRIPCION - cierre.length - 2;
  if (texto.length > limite) texto = texto.slice(0, limite - 1).trimEnd() + "…";
  return `${texto.replace(/[.\s]+$/, "")}. ${cierre}`;
}

/**
 * Elige la imagen para compartir:
 * 1. "Imagen para compartir" elegida en Pages CMS (share_image),
 * 2. la generada del video del objeto (public/og/<slug>.jpg),
 * 3. la imagen de vista previa del CMS (preview),
 * 4. la imagen de respaldo del sitio.
 */
export function imagenParaCompartir(slug: string, shareImage?: string, preview?: string): string {
  if (shareImage) return shareImage;
  const generada = `/og/${slug}.jpg`;
  if (fs.existsSync(path.join(process.cwd(), "public", generada))) return generada;
  if (preview) return preview;
  return IMAGEN_RESPALDO;
}

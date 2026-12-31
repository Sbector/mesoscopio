import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

const modelos = defineCollection({
  loader: glob({
    pattern: "**/*.md",
    base: "./src/data/modelos",
  }),
  schema: z.object({
    title: z.string(),
    description: z.string().optional(),
    // Opcionales: se muestran en la página y en la ficha para compartir.
    autor: z.string().optional(),
    medidas: z.string().optional(),
    model: z.string(),
    preview: z.string().optional(),
    // Opcional: imagen para compartir en redes (ideal 1200 x 630 px, JPG).
    share_image: z.string().optional(),
    video: z.string().optional(),
    model_hash: z.string().optional(),
  }),
});

const landing = defineCollection({
  loader: glob({
    pattern: "**/*.md",
    base: "./src/data/landing",
  }),
  schema: z.object({
    title_en: z.string(),
    title_es: z.string(),
    description_en: z.string(),
    description_es: z.string(),
    fundraising_goal_en: z.string(),
    fundraising_goal_es: z.string(),
    cta_text_en: z.string(),
    cta_text_es: z.string(),
    // Enlace de donación (PayPal o plataforma). Vacío = botón inactivo "Donaciones próximamente".
    cta_url: z.string().optional().default(""),
    footer_text_en: z.string(),
    footer_text_es: z.string(),
  }),
});

// Pages CMS guarda los campos vacíos como "" o null; aquí cuentan como ausentes.
const textoOpcional = z
  .string()
  .nullish()
  .transform((v) => v?.trim() || undefined);

// Página del aparato (/avances): qué es, las ideas que lo cambiaron y cómo va.
const aparato = defineCollection({
  loader: glob({
    pattern: "**/*.md",
    base: "./src/data/aparato",
  }),
  schema: z.object({
    titulo_es: z.string(),
    titulo_en: textoOpcional,
    intro_es: z.string(),
    intro_en: textoOpcional,
    // Las imágenes son rutas dentro de src/assets/avances
    foto: textoOpcional,
    foto_pie_es: textoOpcional,
    foto_pie_en: textoOpcional,
    etapas_titulo_es: textoOpcional,
    etapas_titulo_en: textoOpcional,
    etapas: z
      .array(
        z.object({
          version: z.coerce.string(),
          texto_es: z.string(),
          texto_en: textoOpcional,
          foto: textoOpcional,
          foto_pie_es: textoOpcional,
          foto_pie_en: textoOpcional,
        })
      )
      .nullish()
      .transform((v) => v ?? []),
    ideas_titulo_es: z.string(),
    ideas_titulo_en: textoOpcional,
    ideas: z
      .array(
        z.object({
          titulo_es: z.string(),
          titulo_en: textoOpcional,
          texto_es: z.string(),
          texto_en: textoOpcional,
        })
      )
      .nullish()
      .transform((v) => v ?? []),
    video: textoOpcional,
    portada: textoOpcional,
    video_pie_es: textoOpcional,
    video_pie_en: textoOpcional,
    existe_es: z.string(),
    existe_en: textoOpcional,
    falta_es: z.string(),
    falta_en: textoOpcional,
    ia_es: textoOpcional,
    ia_en: textoOpcional,
  }),
});

export const collections = { modelos, landing, aparato };

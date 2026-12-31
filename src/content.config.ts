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
const lista = <T extends z.ZodTypeAny>(item: T) =>
  z
    .array(item)
    .nullish()
    .transform((v) => v ?? []);

// Novedades del aparato, de la más reciente a la más antigua en /avances.
const avances = defineCollection({
  loader: glob({
    pattern: "**/*.md",
    base: "./src/data/avances",
  }),
  schema: z.object({
    titulo_es: z.string(),
    titulo_en: textoOpcional,
    fecha: z.coerce.date(),
    // Solo cuenta entre avances del mismo día: el número menor va primero.
    orden: z.coerce.number().nullish().transform((v) => v ?? 0),
    texto_es: z.string(),
    texto_en: textoOpcional,
    // Rutas dentro de src/assets/avances
    imagenes: lista(z.object({ imagen: textoOpcional, pie_es: textoOpcional, pie_en: textoOpcional })),
    videos: lista(
      z.object({ video: textoOpcional, portada: textoOpcional, pie_es: textoOpcional, pie_en: textoOpcional })
    ),
    documentos: lista(
      z.object({
        archivo: textoOpcional,
        nombre_es: textoOpcional,
        nombre_en: textoOpcional,
        nota_es: textoOpcional,
        nota_en: textoOpcional,
      })
    ),
  }),
});

// Resumen por partes que abre la página de avances.
const estado = defineCollection({
  loader: glob({
    pattern: "**/*.md",
    base: "./src/data/estado",
  }),
  schema: z.object({
    partes: lista(
      z.object({
        parte_es: z.string(),
        parte_en: textoOpcional,
        estado: z.enum(["probado", "en_pruebas", "en_diseno", "pendiente"]),
        nota_es: textoOpcional,
        nota_en: textoOpcional,
      })
    ),
  }),
});

export const collections = { modelos, landing, avances, estado };
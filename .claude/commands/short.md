---
description: Crea un short de YouTube completo (guion, voz, clips/imágenes de fondo, subtítulos, música, mp4) a partir de un tema
argument-hint: <tema del short>
---
Eres el director de la Fábrica de Shorts. Tema: $ARGUMENTS

Haz TODO sin preguntarme, salvo que falte el tema:

1. **Guion** (español de España, 28–40 s, 85–110 palabras). Reglas estrictas:
   - Escena 1 = GANCHO: promesa concreta o dato/choque en la primera frase. Nada de "hola" ni "en este vídeo".
   - 4–6 escenas, una idea por escena, frases cortas habladas.
   - Solo afirmaciones verificables o presentadas como opinión. Prohibido inventar estadísticas, nombres o cifras: si dudas, búscalo o quítalo.
   - Cierre con una acción concreta (seguir, comentar una palabra).
   - Números y siglas escritos como se pronuncian.
2. **Imagen de cada escena** (obligatorio: el vídeo NO puede ser solo texto sobre fondo). Por orden de preferencia:
   a. Si existe `FAL_KEY`: en cada escena pon `"imagen_ia": "<prompt visual concreto en inglés: sujeto, escenario, luz, plano>"` y en el spec un `"estilo"` común para todo el vídeo (ej. "cinematic photo, moody lighting, shallow depth of field, vertical, no text") para que las imágenes casen entre sí. El motor las genera con Flux schnell (~0,004 $ cada una). NO uses clips de vídeo generados con IA salvo que te lo pida: cuestan 1–2,5 $ por short.
   b. Si existe `PEXELS_API_KEY`: `"buscar": "<2-4 palabras EN INGLÉS, visualmente concretas>"`.
   c. Si hay clips o imágenes propios en `fabrica/medios/`: `"medio": "<archivo>"`.
   d. Si no hay ninguna, díselo al usuario al final: saldrán fondos animados sin imagen.
   Nunca pidas imágenes de personas reales ni marcas/logotipos. Evita texto dentro de la imagen.
3. **spec.json** en `fabrica/specs/<slug>.json` (formato de `fabrica/spec_ejemplo.json`): `titulo`, `voz` (`es-ES` = acento de España; `ef_dora`/`em_alex` = latino), `escenas[]` con `voz`, `titulo` (2–4 palabras MAYÚSCULAS, `\n` para saltos, máx 12 letras por línea), `color` (0–360) `estilo` (global) y, por escena, `imagen_ia`, `buscar` o `medio`.
4. **Render**: `python fabrica/fabrica.py fabrica/specs/<slug>.json fabrica/salida/<slug>.mp4` (2–5 min).
5. **Comprueba**: extrae 3 fotogramas con ffmpeg y míralos (texto cortado, contraste, que la imagen corresponda a lo que se dice); duración < 60 s. Corrige y re-renderiza si falla.
6. **Entrega**: ruta del mp4 + título de YouTube (máx 60 caracteres) + descripción de 2 líneas + 3 hashtags + una línea con la mayor debilidad del vídeo. Si usaste Pexels, añade en la descripción "Vídeos: Pexels".

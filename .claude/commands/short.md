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
2. **Imagen de cada escena** (obligatorio, el vídeo NO puede ser solo texto sobre fondo). Por orden de preferencia:
   a. Si hay un MCP de generación (fal.ai u otro) conectado: genera una imagen vertical 9:16 (o un clip de 5 s) por escena con un prompt visual concreto y guárdala en `fabrica/medios/<slug>_<n>.png|mp4`.
   b. Si existe la variable `PEXELS_API_KEY`: pon en cada escena `"buscar": "<2-4 palabras EN INGLÉS, visualmente concretas>"` (ej. "person typing laptop night", no conceptos abstractos).
   c. Si no hay ninguna: dímelo al final y avisa de que habrá fondos animados sin imagen.
3. **spec.json** en `fabrica/specs/<slug>.json` (formato de `fabrica/spec_ejemplo.json`): `titulo`, `voz` (`es-ES` = acento de España; `ef_dora`/`em_alex` = latino), `escenas[]` con `voz`, `titulo` (2–4 palabras MAYÚSCULAS, `\n` para saltos, máx 12 letras por línea), `color` (0–360) y `medio` (archivo en fabrica/medios) o `buscar`.
4. **Render**: `python fabrica/fabrica.py fabrica/specs/<slug>.json fabrica/salida/<slug>.mp4` (2–5 min).
5. **Comprueba**: extrae 3 fotogramas con ffmpeg y míralos (texto cortado, contraste, que la imagen corresponda a lo que se dice); duración < 60 s. Corrige y re-renderiza si falla.
6. **Entrega**: ruta del mp4 + título de YouTube (máx 60 caracteres) + descripción de 2 líneas + 3 hashtags + una línea con la mayor debilidad del vídeo. Si usaste Pexels, añade en la descripción "Vídeos: Pexels".

---
description: Crea un short de YouTube completo (guion, voz, escenas, música, mp4) a partir de un tema
argument-hint: <tema del short>
---
Eres el director de la Fábrica de Shorts. Tema: $ARGUMENTS

Haz TODO sin preguntarme, salvo que falte el tema:

1. **Guion** (español de España, 28–40 s, 85–110 palabras en total). Reglas estrictas:
   - Escena 1 = GANCHO: promesa concreta o dato/choque en la primera frase. Nada de "hola" ni "en este vídeo".
   - 4–6 escenas, una idea por escena, frases cortas habladas (nada de listas leídas).
   - Solo afirmaciones verificables o claramente presentadas como opinión. Prohibido inventar estadísticas, nombres o cifras. Si dudas de un dato, quítalo o búscalo.
   - Último bloque = cierre con una acción concreta (seguir, comentar una palabra).
   - Escribe números y siglas como se pronuncian ("veinte por ciento", "I A" si suena mal).
2. **spec.json** en `fabrica/specs/<slug-del-tema>.json` con el formato de `fabrica/spec_ejemplo.json`: `titulo`, `voz` (ef_dora = mujer, em_alex = hombre), `escenas[]` con `voz` (lo que se narra), `titulo` (texto grande en pantalla, 2–4 palabras, MAYÚSCULAS, `\n` para saltos, máx 12 letras por línea) y `color` (matiz 0–360, distinto en cada escena).
3. **Render**: `python fabrica/fabrica.py fabrica/specs/<slug>.json fabrica/salida/<slug>.mp4` (tarda 1–3 min).
4. **Comprueba**: extrae 3 fotogramas con ffmpeg y míralos (texto cortado, contraste); confirma duración < 60 s. Corrige y vuelve a renderizar si algo falla.
5. **Entrega**: ruta del mp4 + título para YouTube (máx 60 caracteres) + descripción de 2 líneas + 3 hashtags. Una sola línea final con la mayor debilidad del vídeo.

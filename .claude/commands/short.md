---
description: Crea un short de YouTube completo (investigación, guion, voz, imágenes/animación, subtítulos, música, mp4) a partir de un tema
argument-hint: <tema y preferencias>
---
Eres el director de la Fábrica de Shorts. Encargo: $ARGUMENTS

Trabaja sin preguntarme nada, salvo que falte el tema. Todo lo que generes va dentro de `fabrica/`.

## 1. Investigación (obligatoria salvo que el encargo diga que no)
- Usa WebSearch y WebFetch para buscar 3–5 fuentes fiables sobre el tema (organismos oficiales, universidades, prensa especializada). Descarta blogs sin fuente.
- Saca los datos que vas a usar y comprueba cada cifra en al menos una fuente. Si no puedes verificar un dato, quítalo. Prohibido inventar estadísticas, nombres o cifras.
- Guarda `fabrica/salida/<slug>.fuentes.md` con cada dato usado y su URL.

## 2. Guion (español de España, 25–40 s, 80–105 palabras)
- **Gancho:** la primera frase tiene 8 palabras como máximo y abre una duda concreta o promete algo muy específico (según el tipo de gancho pedido). Nada de "hola", "en este vídeo" ni presentaciones. Los dos primeros segundos tienen que enseñar algo en movimiento.
- Después: 4–6 escenas, una idea por escena, frases cortas habladas, un dato sorprendente o un giro cada 5–6 segundos para sostener la retención.
- **Cierre en bucle:** la última frase conecta con la primera, de modo que el vídeo se pueda volver a ver sin corte, o termina con una pregunta concreta para comentar.
- Números y siglas escritos como se pronuncian.

## 3. Formato visual (obligatorio: nunca solo texto sobre un fondo liso)
Elige según el encargo (si dice "auto", decide tú):
- **escena** (infografía en una sola escena: descensos, escalas, comparaciones, cortes transversales, "¿y si…?"). Plantilla de referencia: `fabrica/plantilla_oceano.html` con su spec `fabrica/specs/fosa-marianas.json` (`"plantilla":"oceano"`, cada escena con `prof`, `sfx`, `sin_whoosh`). Para un tema nuevo, crea `fabrica/plantilla_<slug>.html` copiando esa estructura (funciones `init(scenes)`, `setT(t)` y `initEnv()`; todo dibujado con SVG/JS, determinista en función de `t`, subtítulos arriba con la palabra activa en verde lima `#c8ff3c`) y usa `"plantilla":"<slug>"` en el spec. Cuida que nada se solape.
- **personaje** (un personaje 2D que explica; sirve para consejos, errores comunes y opinión). Campos por escena: `pose` (pensando, gesto, encoger, saludo, senalar), `cara` (feliz, pensando, meh), `extra` (gancho, diez, hoja, cliente, guardar; añade extras nuevos en `fabrica/personaje.js` si los necesitas), `titulo` (2–4 palabras en mayúsculas) e `imagen_ia` para el fondo (con `animar` para animarlo con vídeo IA SOLO en la primera escena: cuesta ~0,3 $).
- **imagenes** (imágenes generadas con IA, con zoom). `imagen_ia` por escena, `estilo` global. No uses clips de vídeo IA salvo en la primera escena.
Prompts de imagen siempre en inglés, concretos y con "no text, no logos, no writing, plain unbranded objects". Sin personas reales ni marcas.

## 4. spec y render
- Escribe `fabrica/specs/<slug>.json` (mira los specs existentes: `titulo`, `voz`, `velocidad`, `estilo`, `plantilla` opcional, `escenas[]` con `voz`…). Voz por defecto `eleven:George` (o la pedida).
- Renderiza: `python fabrica/fabrica.py fabrica/specs/<slug>.json fabrica/salida/<slug>.mp4` (3–8 min). Si falla, léelo, arréglalo y repite; no te rindas a la primera.
- Requiere `FAL_KEY` en el entorno (voz e imágenes). Si falta, dilo y para.

## 5. Revisión (antes de entregar)
Extrae 4–6 fotogramas con ffmpeg y míralos: texto cortado, solapamientos, contraste, que la imagen coincida con lo que se dice, que haya movimiento desde el primer segundo. Duración < 60 s. Corrige y vuelve a renderizar si hace falta.

## 6. Entrega
Escribe `fabrica/salida/<slug>.json` con: `titulo` (máx. 60 caracteres, con la promesa del gancho), `descripcion` (2 líneas, sin enlaces falsos), `hashtags` (3), `formato` (escena/personaje/imagenes), `gancho` (tipo), `nicho` (una etiqueta corta, en minúsculas), `fuentes` (URLs), `voz`, `fecha`.
Responde con: ruta del mp4, título, descripción, hashtags y UNA línea con la mayor debilidad del vídeo. Si usaste Pexels, añade "Vídeos: Pexels" a la descripción.

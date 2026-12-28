# Fábrica de Shorts (local)
Tema -> guion (Claude) -> voz (España o latina, gratis) -> clips/imágenes por escena -> subtítulos -> música -> mp4 vertical.

## Instalar (una vez, en tu PC)
1. Python 3.10+ y ffmpeg (Windows: `winget install Gyan.FFmpeg`).
2. `python fabrica/setup.py`
3. Imágenes/vídeo de fondo (elige una o ambas):
   - **Pexels (clips reales, gratis):** crea cuenta en pexels.com/api, saca la clave y define `PEXELS_API_KEY`. (Si ahora no emiten claves nuevas, usa la opción b.)
   - **fal.ai (imágenes con IA, ~0,02-0,05 $ por short):** crea cuenta en fal.ai, genera una API key y define `FAL_KEY`. Usa Flux schnell (`FAL_MODELO` para cambiar de modelo). Pon un límite de gasto en el panel de fal.
   - Vídeo generado con IA (Kling/Wan): 1-2,5 $ por short; no recomendado hasta validar el canal.
   - Tus propios clips: ponlos en `fabrica/medios/` y refiérelos con `"medio"` en el spec.

## Usar
En Claude Code, en esta carpeta: `/short <tu tema>` -> `fabrica/salida/<tema>.mp4`

## Estudio de Shorts (panel web, recomendado)
Todo desde un formulario: tema -> investigación con fuentes -> guion -> voz -> imágenes/animación -> subtítulos y música -> mp4 + título, descripción y hashtags.
1. Requisitos: los de arriba, más Claude Code instalado (comando `claude`) y la variable `FAL_KEY`.
2. Arranca el panel: `python fabrica/estudio/servidor.py` (se abre en http://127.0.0.1:8765, solo accesible desde tu PC).
3. Pestañas: **Crear**, **Biblioteca** (todos tus vídeos con textos para copiar) y **Resultados** (apunta los números de YouTube Studio y compara qué formato, gancho o nicho rinde mejor).
El panel lanza `claude -p` con `.claude/commands/short.md` y permisos limitados a Bash, Read, Write, Edit, Glob, Grep, WebSearch y WebFetch.

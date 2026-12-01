# Fábrica de Shorts (local)
Tema -> guion (Claude) -> voz (España o latina, gratis) -> clips/imágenes por escena -> subtítulos -> música -> mp4 vertical.

## Instalar (una vez, en tu PC)
1. Python 3.10+ y ffmpeg (Windows: `winget install Gyan.FFmpeg`).
2. `python fabrica/setup.py`
3. Imágenes/vídeo de fondo (elige una o ambas):
   - **Pexels (clips reales, gratis):** crea cuenta en pexels.com/api, saca la clave y define `PEXELS_API_KEY`. (Si ahora no emiten claves nuevas, usa la opción b.)
   - **fal.ai (imágenes/vídeo con IA, de pago por uso):** `claude mcp add --transport http --scope user fal https://mcp.fal.ai/mcp-relay` (comprueba la URL actual en fal.ai/docs).
   - Tus propios clips: ponlos en `fabrica/medios/` y refiérelos con `"medio"` en el spec.

## Usar
En Claude Code, en esta carpeta: `/short <tu tema>` -> `fabrica/salida/<tema>.mp4`

---
name: remasterizar-video
description: >-
  Remasteriza un video existente (completo o por tramo horario, ej. "del 2:57 al
  3:57") usando ffprobe y ffmpeg: limpieza de bloques y ruido, desentrelazado
  automático, escalado Lanczos a 1080p, ajuste de color/nitidez y limpieza y
  normalización de audio. Activar cuando el usuario adjunte o indique la ruta
  de un video (o carpeta) y pida remasterizarlo, mejorarlo, limpiarlo,
  escalarlo a 1080p o procesar un tramo específico. NO usar para crear videos
  desde cero con código, animaciones o IA generativa (usar `remotion-create`,
  `hyperframes` o `gemini-omni-flash-api`), ni cuando pida super-resolución
  neural con modelos externos.
---

# Remasterizar Video

Skill determinista para mejorar calidad visual y de audio de videos existentes a partir de una ruta (archivo o carpeta) y un tramo horario opcional (por ejemplo: *"del 2:57 al 3:57"* o *"completo"*).

La IA decide el preset y valida los criterios; los scripts Python en `scripts/` ejecutan `ffprobe`/`ffmpeg` de forma segura, sin sobrescribir el original.

## Reglas epistémicas y de seguridad
- **Cero datos inventados:** reporta únicamente resoluciones, FPS, códecs, bitrates, pesos y duraciones observados en la salida JSON de `scripts/inspeccionar_video.py` o `scripts/remasterizar_video.py`.
- **Original intacto:** nunca sobrescribas el archivo fuente. Si falta un dato primario (por ejemplo, bordes negros sin medir), márcalo como *"por verificar"* o ejecuta `--cropdetect`.
- **Transparencia técnica:** si el video fuente tiene resolución muy baja o compresión extrema, aclara que `ffmpeg` limpia bloques/ruido y perfila bordes, pero no reconstruye detalles perdidos con IA.
- **Confidencialidad estricta (cero inspección multimedia):** nunca abras el video, su audio ni fotogramas extraídos con herramientas de lectura/visión (`read_file` o capturas); trabaja exclusivamente con metadatos técnicos de `ffprobe` y procesamiento por `ffmpeg`.

## Flujo de trabajo

### Paso 1 — Inspección técnica (`scripts/inspeccionar_video.py`)
Ejecuta siempre primero el inspector sobre la ruta entregada por el usuario (acepta ruta exacta de video o carpeta):

```bash
python "C:\Users\pedro\.gemini\config\skills\remasterizar-video\scripts\inspeccionar_video.py" --entrada "<RUTA_VIDEO_O_CARPETA>"
```

Opciones útiles si el usuario pide recorte o aceleración:
- `--cropdetect`: muestrea 3 s al 20 % del video para detectar bordes negros.
- `--check-gpu`: lista encoders H.264 compilados en `ffmpeg`.

### Paso 2 — Selección de tramo y preset
Consulta [presets y filtros](references/presets-y-filtros.md) si necesitas ajustar parámetros:
- **Preset `A` (Natural / Conservador):** mantiene resolución original, limpieza suave (`deblock` + `hqdn3d`), nitidez adaptativa (`cas=0.35`) y `loudnorm`, CRF `19`.
- **Preset `B` (Remaster 1080p + Color/Audio — por defecto):** `deblock` + `hqdn3d`, escalado `lanczos` a 1080p preservando relación de aspecto, ajuste sutil de contraste/color (`eq`), nitidez `cas=0.45`, limpieza de audio (`highpass`, `afftdn`, `loudnorm` a 48 kHz), CRF `18`.
- **Preset `C` (Rápido / Ligero):** optimizado para menor peso y tiempo (`-preset fast`, CRF `21`).

Regla de decisión rápida:
- Si el usuario entrega **video + tramo horario** (ej. *"2:57 a 3:57"*) sin pedir menú de opciones, ejecuta directamente el **Preset `B`** (salvo que indique `A` o `C`).
- Si el usuario pide el **video completo** y dura más de 5 minutos, muestra primero el diagnóstico de `inspeccionar_video.py` y propón probar un tramo corto de 15–60 s antes del render completo (o confirma CRF/peso estimado).

### Paso 3 — Ejecución y verificación (`scripts/remasterizar_video.py`)
1. Opcionalmente valida el comando con `--simular` antes de correr:
   ```bash
   python "C:\Users\pedro\.gemini\config\skills\remasterizar-video\scripts\remasterizar_video.py" --entrada "<RUTA>" --inicio "2:57" --fin "3:57" --preset B --simular
   ```
2. Ejecuta la remasterización (genera el MP4 junto al original y devuelve la comparativa JSON verificada con `ffprobe`):
   ```bash
   python "C:\Users\pedro\.gemini\config\skills\remasterizar-video\scripts\remasterizar_video.py" --entrada "<RUTA>" --inicio "2:57" --fin "3:57" --preset B
   ```
   - Acepta `--inicio` y `--fin` en formato `MM:SS`, `HH:MM:SS`, `SS` o `2m57s`, o `--duracion` en lugar de `--fin`.
   - Para video completo, omite `--inicio`, `--fin` y `--duracion`.
   - Si `inspeccionar_video.py` detectó bordes negros y el usuario quiere quitarlos, pasa `--crop W:H:X:Y`.

### Paso 4 — Entrega al usuario
Presenta:
1. Enlace clicable `file:///` al archivo generado.
2. Tabla comparativa breve (original vs. remasterizado) usando exclusivamente los datos JSON devueltos por `remasterizar_video.py`.
3. Pregunta breve de ajuste (nitidez, color, audio o pase al video completo si fue una prueba de tramo).

Consulta un caso completo en [ejemplo de uso](ejemplo/ejemplo-uso.md).

# Presets y Filtros de `remasterizar-video`

Referencia técnica de las cadenas de filtros aplicadas por `scripts/remasterizar_video.py`.

## Comparativa de Presets

| Preset | Uso recomendado | Resolución | Filtros de Video | Filtros de Audio | CRF / Preset x264 |
|---|---|---|---|---|---|
| **A** | Videos ya nítidos con ruido o volumen bajo | Original | `deblock` suave + `hqdn3d` ligero + `cas=0.35` | `loudnorm` (-16 LUFS, 48 kHz) | CRF `19` / `medium` |
| **B** *(default)* | Videos comprimidos (720p o menos) para modernizar | Escalado `lanczos` a 1080p (aspecto intacto) | `deblock` + `hqdn3d` + `scale` + `eq` sutil + `cas=0.45` | `highpass=80` + `afftdn` + `loudnorm` (-16 LUFS, 48 kHz) | CRF `18` / `medium` |
| **C** | Entregas rápidas o archivos livianos | Original (o 1080p si `<720p`) | `hqdn3d` ligero + `cas=0.35` | `loudnorm` (-16 LUFS, 48 kHz) | CRF `21` / `fast` |

## Reglas automáticas aplicadas por el script
1. **Desentrelazado (`--deinterlace auto`)**: solo añade `bwdif=mode=send_frame:parity=auto:deint=all` si `ffprobe` reporta `field_order` distinto de `progressive` / `unknown`.
2. **Relación de aspecto sin deformación**: en Preset `B`, el cálculo de dimensiones conserva proporciones para horizontales (16:9 → `1920x1080`, 4:3 → `1440x1080`) y verticales (9:16 → `1080x1920`), siempre en múltiplos de 2.
3. **Audio opcional**: si el archivo no tiene pista de audio, omite `-af` y pasa `-an` automáticamente.
4. **Frecuencia de audio fija (`-ar 48000`)**: evita que `loudnorm` deje el MP4 final a `96000 Hz`.

## Cuándo complementar con otras herramientas
- **Video muy borroso o `<480p` con caras pixeladas**: recomendar preprocesado con IA (ej. Real-ESRGAN / Video2X) antes de pasar por `ffmpeg`.
- **Subtítulos animados, títulos modernos, reencuadre 9:16 con fondo difuminado**: pasar el archivo ya remasterizado a un proyecto **Remotion**.

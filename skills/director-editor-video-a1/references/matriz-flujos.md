# Matriz de Decisión: Los 5 Flujos del Estudio A1

Usa esta matriz en la **Fase 2** para elegir siempre el motor más eficiente según lo que el usuario necesita.

| Flujo | Cuándo elegirlo | Sub-skills y herramientas que activa | Coste Flow | Ventaja clave |
|---|---|---|---|---|
| **Flujo 1 · Código y 3D** | Explicativos, cifras, gráficos, líneas de tiempo, demos de software/web, infografías, texto exacto. | `hyperframes`, `hyperframes-cli`, `media-use`, `threejs-*` (13 skills), `remotion-*` (si pide plantillas React en lote), `webapp-testing`, `FFmpeg`. | **0 créditos** | 100 % exacto en texto/datos, determinista y editable en HyperFrames Studio sin gastar tokens. |
| **Flujo 2 · Cine 2.5D desde Imágenes** | Tráilers, intros épicas, storytelling visual desde fotos propias o ilustraciones 2K sin gastar créditos de video IA. | `shot-director`, `still-to-film`, `hyperframes`, `Nano Banana 3` (opcional, 0 cr. para crear los stills), `FFmpeg`. | **0 créditos** | Profundidad WebGL, paralaje real, partículas vivas y cortes clavados al BPM musical. |
| **Flujo 3 · Clonado de Estilo Viral** | El usuario trae 1–3 URLs de YouTube/TikTok/Reels y quiere replicar esa estética exacta en serie. | `yt-dlp --no-check-certificates`, `watch`, `rea-video`, `hyperframes` + `threejs-*` → genera `.agents/skills/<estilo>/SKILL.md`. | **0 créditos** | Crea una skill propia aislada por carpeta para producir decenas de videos consistentes con 1 línea. |
| **Flujo 4 · Cine IA, Producto y UGC** | Personas reales/ficticias, productos con luz fotorrealista, anuncios UGC, escenas imposibles de grabar. | `flow` MCP (`flow_status`, `flow_character`, `flow_generate`, `flow_wait`, `flow_retry`, `flow_narrate`, `flow_assemble`, `flow_transcribe`, `flow_captions`). | **0 cr. stills** / **5–30 cr. clip** | Nano Banana 3 en 2K ilimitado + 50 créditos diarios gratis (hasta 5 clips de 10 s en 360p/día). |
| **Flujo 5 · Híbrido Nivel Agencia** | Comerciales de alto impacto que exigen fotorrealismo IA + tipografía vectorial impecable, logos, precios y datos. | `flow` MCP (clips de fondo/producto) + `hyperframes` / `threejs-*` (capas gráficas encima) + `shot-director` + `webapp-testing`. | **Moderado** | Calidad de anuncio de televisión: la IA hace la imagen realista y el código hace texto/logos perfectos. |

## Reglas rápidas de desempate
- **¿El video necesita mucho texto legible, números o UI real?** Nunca lo dejes solo a video IA → usa **Flujo 1** o **Flujo 5 (Híbrido)**.
- **¿El presupuesto es 0 créditos pero quiere acabado cinematográfico?** Usa **Flujo 2** (stills 2K gratis en Nano Banana 3 + paralaje 2.5D en `still-to-film`).
- **¿Quiere probar rápido en Google Flow sin quemar los 50 créditos gratis?** Haz borradores en **Omni 1.2 Flash 360p** (1 cr./s) y sube a **720p** (3 cr./s) solo los planos aprobados (manteniendo clips ≤ 10 s, porque del segundo 11 al 15 cada segundo cuesta el doble).

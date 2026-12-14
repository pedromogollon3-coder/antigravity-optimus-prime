# Ejemplo Calibrado — Producción A1 de Principio a Fin

Este ejemplo muestra el estándar exacto de claridad, cálculo determinista y dirección de 6 capas esperado al activar `director-editor-video-a1`.

---

## 1. Resumen de Entrevista (Brief Aprobado)
- **Proyecto:** `anuncio-lampara-solis`
- **Objetivo:** Comercial corto para redes sociales que muestre una lámpara portátil minimalista.
- **Formato y duración:** `9:16` vertical · `15 segundos` (3 escenas de 5 s).
- **Flujo seleccionado:** **Flujo 5 (Híbrido Nivel Agencia)** — stills y clips realistas en Google Flow (`Nano Banana 3` + `Omni 1.2 Flash 360p`) + textos, logo y cierre vectorial en `HyperFrames`.
- **Audio:** Locución cálida en español (Kokoro gratis) + música lo-fi suave + subtítulos *Bold Pop*.
- **Presupuesto calculado (`scripts/calcular_presupuesto.py`):**
  - 3 stills 2K en Nano Banana 3 = `0 créditos`
  - 3 clips de 5 s en Omni 1.2 Flash `360p` = `15 créditos` (de 50 diarios gratis; saldo restante: `35 cr.`)
  - Montaje tipográfico en HyperFrames + Kokoro + Captions = `0 créditos`
  - Rejilla musical: `120 BPM` (`1 beat = 0.50 s`, `1 compás 4/4 = 2.00 s`).

---

## 2. Hoja de Planos (6 Capas · `shot-director`)

| # | TC In | Propósito / Beat | Tamaño · Ángulo · Lente | Acción del sujeto | Movimiento sellado | Inicio → Fin | Fijos (Holds) | Audio / Corte | Dur |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 00:00 | Portada / Gancho (Frame 0) | Plano medio · Nivel mesa · 50mm | Lámpara portátil negra mate *SOLIS* apagada sobre escritorio de nogal al atardecer | Push-in lento 15 % hacia la lámpara (velocidad constante) | Escritorio completo → lámpara centrada | Taza y libro inmóviles; horizonte recto | Beat 1 (0.0 s) + frase gancho | 5s |
| 02 | 00:05 | Activación / Demostración | Primer plano detalle · 35° · 85mm | `0.0–1.5 s`: mano entra desde la derecha; `1.5–2.5 s`: toca aro superior; `2.5–5.0 s`: luz ámbar cálida se enciende suavemente | Cámara fija (*static locked-off*) para foco absoluto en el toque | Aro apagado → halo ámbar iluminando el metal | Lámpara fija sobre la mesa sin desplazarse | Click suave + entrada de bajo | 5s |
| 03 | 00:10 | Beneficio + Cierre de Marca | Plano abierto · Pedestal ascendente · 35mm | Lámpara *SOLIS* encendida bañando en luz cálida un libro abierto y espacio de trabajo acogedor | Pedestal ascendente suave 20 cm deteniéndose en el tercio inferior para dar aire al logo | Mesa iluminada → espacio superior libre para cierre | Luz cálida constante; sin parpadeos | Cierre musical + logo HyperFrames | 5s |

---

## 3. Verificación QA de Entrega
- Fotograma 0 compuesto y atractivo (sin negro inicial).
- Textos y subtítulos *Bold Pop* centrados dentro del **80 %** seguro vertical `9:16`.
- Aprobación visual de los 3 stills `Nano Banana 3` realizada antes de gastar los 15 créditos.
- Entregables verificados: `renders/anuncio-lampara-solis-final.mp4` + `renders/anuncio-lampara-solis.srt` + proyecto editable de HyperFrames Studio.

# Playbook de Calidad A1 (Dirección, Reglas Flow y Checklist QA)

## 1. Dirección Cinematográfica (`shot-director`)
- **6 capas obligatorias por plano:**
  1. Sujeto y acción concreta (*blocking* con inicio y fin).
  2. Tamaño de plano (gran plano general, medio, primer plano, detalle).
  3. Ángulo y altura (nivel de ojos, picado, contrapicado).
  4. Lente y foco (24mm amplio, 50mm natural, 85mm retrato, *rack focus*).
  5. **1 movimiento de cámara sellado** (tipo, dirección, velocidad, dónde empieza, dónde para y qué permanece inmóvil).
  6. Ritmo y corte sincronizado a la rejilla musical (`1 beat = 60 / BPM`, `1 compás 4/4 = 240 / BPM`).
- **Pares que nunca debes confundir:**
  - *Dolly / Push-in* (desplazamiento físico con paralaje real) ≠ *Zoom* (ampliación óptica).
  - *Truck* (desplazamiento lateral sobre riel) ≠ *Pan* (giro sobre trípode fijo).
- **Adaptación al formato:**
  - En vertical **`9:16`**: prioriza *Tilt*, *Pedestal*, *Crane* y profundidad; evita *Pan/Truck* amplios que se sienten estrechos.
  - En horizontal **`16:9`**: aprovecha *Truck* laterales, escala de paisaje y composiciones en tercios.

## 2. Reglas Secretas Anti-Fallos de Google Flow (`flow-mcp`)
1. **Orden de prompt en inglés:** `subject & action -> shot size & camera move -> location -> visual style -> lighting -> sound/dialogue`.
2. **Diálogo dentro de cronómetro segundo a segundo:**
   - Bien: `0.0-1.2 s: she says "Watch this." with her hands still; 1.2-2.5 s: only after speaking, she taps the lamp.`
   - Mal: poner un bloque `DIALOGUE:` separado (el modelo desordena las acciones).
3. **Sin memoria entre escenas:** repite la descripción física completa del personaje o producto en cada escena.
4. **Cero palabras negativas:** nunca escribas *"sin teléfono"* ni *"no sostiene nada"* (el modelo dibuja el objeto nombrado). Describe solo lo que SÍ aparece.
5. **Envases y botellas con orientación fija:** jamás pidas voltear un producto boca abajo y de vuelta (la tapa salta al extremo equivocado).
6. **Bebidas con pitillo:** especifica siempre pitillo **opaco** (papel mate o color sólido); en pitillos transparentes el líquido nunca sube.
7. **Personajes consistentes:** crea el elenco con `flow_character` (`describe`); evita fotos de personas reales que pueden disparar rechazos de política.
8. **Anuncios UGC:** cámara fija en trípode a altura de los ojos (~70 cm) y mismo still maestro de referencia; muestra el producto en acción mediante un **plano inserto manos-libres** entre dos planos hablados.
9. **Escenas visuales acordes al diálogo:** si el personaje dice *"¡Mira el mar!"*, la instrucción visual debe mostrar explícitamente el mar desde el ángulo de cámara en ese mismo segundo.

## 3. Economía de Créditos Google Flow
- **Nano Banana 3 (2K, 14 aspectos, transparencia real):** `0 créditos`.
- **Omni 1.2 Flash 360p:** `1 cr./s` hasta 10 s (`10 s = 10 cr.`), `2 cr./s` del 11 al 15 (`15 s = 20 cr.`).
- **Omni 1.2 Flash 720p:** `3 cr./s` hasta 10 s (`4 s = 12 cr.`, `8 s = 24 cr.`, `10 s = 30 cr.`), `6 cr./s` del 11 al 15 (`15 s = 60 cr.`).
- **Veo 3.1 - Lite:** `10 créditos` fijos por clip de 8 s.
- **Tope default MCP:** `max_credits = 25` por escena (pide permiso antes de subirlo).

## 4. Checklist QA Obligatorio Antes de Entregar
- [ ] **Fotograma 0 = Portada:** el primer cuadro está compuesto y limpio (nunca pantalla negra).
- [ ] **Zonas seguras:** gráficos dentro del **90 %** central y textos/subtítulos dentro del **80 %** central.
- [ ] **Sin solapamientos ni recortes:** validado con `hyperframes check` + `webapp-testing` (o revisión cuadro a cuadro en clips IA).
- [ ] **Continuidad sin morphs:** revisado el movimiento intermedio de cada clip (no solo el primer y último fotograma).
- [ ] **Audio balanceado:** música por debajo de la voz, SFX sincronizados con entradas visuales, sin clics ni cortes abruptos.

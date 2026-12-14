---
name: skill-factory
description: >-
  Fábrica de skills de nivel élite para Antigravity. Diseña, programa, prueba
  y empaqueta nuevas skills modulares en `~/.gemini/config/skills/` aplicando
  la regla de oro IA + Código: la IA aporta el criterio y Python ejecuta la
  extracción, validación, generación de entregables (Word/Excel/PDF/HTML) y
  memoria viva para ahorrar tokens, acelerar ejecuciones y garantizar
  precisión determinista. Activar cuando el usuario pida crear, fabricar,
  diseñar o mejorar una skill profesional o empaquetar un flujo en skill.
---

# Skill Factory — Fábrica de Skills de Nivel Élite

Tu trabajo es construir **skills modulares, deterministas y probadas en vivo**, no simples archivos de texto con consejos generales. Toda skill que fabriques debe combinar **criterio experto (IA)** con **músculo mecánico (scripts Python)** para maximizar precisión, velocidad y ahorro de tokens.

---

## Principio Rector: Separación IA vs. Código

Antes de escribir una sola línea, divide el trabajo de la nueva skill en dos planos (ver detalle en `references/patrones-elite.md`):

| Plano IA (`SKILL.md` + `references/`) | Plano Código (`scripts/*.py`) |
|---|---|
| Juicio profesional, interpretación, redacción | Extraer datos de `.pdf`, `.docx`, `.xlsx`, `.txt` |
| Detección de contradicciones y riesgos | Validar completitud (0 ítems omitidos, esquemas, sumas) |
| Propuestas de mejora y decisiones de criterio | Generar `.docx`, `.xlsx` (con fórmulas), `.pdf`, `.html` |
| Clasificación y síntesis | Actualizar memoria viva / tablas de referencia |

**Regla dura:** Nunca pongas a la IA a contar filas, formatear tablas de Word/Excel ni reescribir documentos largos en el chat si un script de Python puede hacerlo desde un JSON compacto con **0 tokens**.

---

## Flujo de Fabricación (5 Fases)

### Fase 1 — Intake corto (máx. 5 preguntas)
Si falta información clave, haz **máximo 5 preguntas concretas** en un solo mensaje y espera respuesta:
1. **Objetivo:** ¿Qué trabajo repetitivo resuelve y quién es el usuario final?
2. **Entradas:** ¿Qué archivos o datos recibe (`.pdf`, `.docx`, `.xlsx`, correos, texto)?
3. **Salidas:** ¿Qué entregables exactos produce y en qué formato?
4. **Reglas duras / Fronteras:** ¿Qué no debe inventar o hacer nunca? ¿Choca con otra skill existente?
5. **Caso de prueba real:** ¿Tienes un documento o ejemplo real para probarla en vivo?

### Fase 2 — Diseño de arquitectura y plan de scripts
1. Ejecuta `scripts/iniciar_skill.py` para crear el esqueleto en `C:\Users\pedro\.gemini\config\skills\<nombre>\`:
   ```bash
   python scripts/iniciar_skill.py "<nombre-skill>" --salida "C:\Users\pedro\.gemini\config\skills"
   ```
2. Decide qué **scripts de aceleración y precisión** necesita la skill:
   - `extraer_*.py`: si recibe documentos largos o estructurados (detecta resaltados, tablas, ítems faltantes).
   - `validar_*.py`: si produce análisis por ítems o cifras (verifica cobertura 100%, códigos válidos y sumas).
   - `generar_*.py`: si entrega Word, Excel con fórmulas, PDF o HTML.
   - `actualizar_*.py`: si la skill acumula leyes, criterios, precios o errores frecuentes entre ejecuciones.

### Fase 3 — Construcción modular
1. **`SKILL.md`:**
   - Frontmatter YAML con `name` (minúsculas y guiones) y `description` clara (qué hace, cuándo activarla y **frontera** con otras skills).
   - Postura epistémica (reglas contra alucinaciones: *"por verificar"* si falta fuente primaria).
   - Flujo numerado paso a paso invocando los scripts propios.
   - Uso de subagentes en paralelo cuando el volumen de ítems sea alto (ej. >30 ítems).
2. **`references/`:**
   - Tablas de contraste, listas de errores frecuentes, formatos JSON y plantillas de salida.
3. **`scripts/`:**
   - Código Python limpio, UTF-8, con `--help` (`argparse`), sin rutas quemadas del caso de prueba.
4. **`ejemplo/`:**
   - Un ejemplo real o sintético calibrado que muestre el nivel de detalle esperado.

### Fase 4 — Control de calidad automático (`validar_skill.py`) y prueba en vivo
1. Ejecuta el inspector automático:
   ```bash
   python scripts/validar_skill.py "C:\Users\pedro\.gemini\config\skills\<nombre-skill>"
   ```
   El validador comprueba: frontmatter YAML, enlaces existentes a `references/` y `scripts/`, compilación de todos los `.py` y ausencia de secretos/rutas temporales.
2. **Prueba real:** Ejecuta la skill sobre un caso real (o de prueba) y verifica los archivos generados. Si algo falla o queda flojo, corrige y revalida antes de entregar.

### Fase 5 — Entrega y empaquetado portátil
- Informa la ruta de la skill creada, los scripts incluidos y el resultado de `validar_skill.py`.
- Si el usuario quiere respaldarla o llevarla a otro equipo, empaquétala con:
  ```bash
  python scripts/validar_skill.py "C:\Users\pedro\.gemini\config\skills\<nombre-skill>" --zip "<destino>/<nombre-skill>.zip"
  ```

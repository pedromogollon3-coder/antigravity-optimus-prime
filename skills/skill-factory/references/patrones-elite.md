# Patrones de Élite para Construir Skills

Guía técnica de referencia para `skill-factory`. Resume qué hace que una skill funcione como una herramienta de producción y no como un prompt genérico.

---

## 1. Los 4 Scripts Clave (Ahorro de Tokens y Precisión)

| Tipo de script | Cuándo incluirlo | Qué logra |
|---|---|---|
| **Extractor (`extraer_*.py`)** | Entradas largas (`.pdf`, `.docx`, `.xlsx`, `.txt`) | Divide en ítems numerados, detecta resaltados/control de cambios de Word y reporta faltantes o duplicados antes de que la IA lea. |
| **Validador (`validar_*.py`)** | Salidas estructuradas por ítems o montos | Garantiza cobertura del 100% (ningún ítem omitido), códigos válidos y cuadre de totales antes de armar el entregable final. |
| **Generador (`generar_*.py`)** | Entregables `.docx`, `.xlsx`, `.pdf`, `.html` | La IA solo emite un JSON compacto; Python construye portadas, tablas, estilos, filtros y fórmulas de Excel con 0 tokens de formato. |
| **Memoria viva (`actualizar_*.py`)** | Dominios acumulativos (leyes, precios, criterios) | Guarda nuevos hallazgos verificados en un JSON base y regenera tablas Markdown automáticamente (con modo `--simular` primero). |

---

## 2. Reglas de Diseño del `SKILL.md`

1. **`description` con disparadores y frontera:**
   - Incluye sinónimos naturales en español/inglés que el usuario diría sin mencionar la palabra "skill".
   - Define explícitamente cuándo **NO** usarla y a qué skill hermana ceder el control.
2. **Postura epistémica explícita:**
   - Prohíbe inventar citas, números de gaceta, sentencias, precios o cifras.
   - Exige marcar `"por verificar"` cuando falte fuente primaria.
3. **Escala de calificación corta y accionable:**
   - Si la skill evalúa ítems, usa códigos de 1 letra (`A`, `O`, `R`, `C`, `N` o equivalente) mapeados a acciones concretas.
4. **Paralelismo para documentos grandes:**
   - Si un documento supera ~30 ítems o varias secciones independientes, instruye dividirlo en bloques entre subagentes especialistas en paralelo + un paso de verificación (*Checker*).

---

## 3. Estándar Técnico de los Scripts Python

- Codificación **UTF-8** explícita en toda lectura/escritura (`encoding="utf-8"`).
- Interfaz CLI clara con `argparse` (`--entrada`, `--salida`, `--simular` cuando modifique archivos del skill).
- Sin dependencias exóticas innecesarias; usar librerías estándar o bien soportadas (`python-docx`, `openpyxl`, `pymupdf`).
- Mensajes de error claros indicando qué falló y cómo corregirlo.

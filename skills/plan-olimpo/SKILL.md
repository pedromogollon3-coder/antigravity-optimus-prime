---
name: plan-olimpo
description: >-
  Protocolo integral «Plan Olimpo» que integra Antigravity (orquestador), Hermes Agent en
  paralelo (Qwen 4 Max + DeepSeek V4 Pro en segundo plano) y la biblioteca jurídica en
  NotebookLM / Gemini Notebook (cuadernos Olimpo 00 a Olimpo 05 + cuaderno Leyes) como
  fuente prioritaria de verificación legal estricta sobre el ordenamiento jurídico de
  Venezuela (574 leyes y 30 reglamentos). Activar cuando el usuario diga «Plan Olimpo»,
  «activa el Plan Olimpo», pida auditorías presupuestarias/jurídicas profundas, dictámenes
  complejos o verificación estricta de ordenanzas y leyes venezolanas.
---

# Plan Olimpo — Protocolo Integral (Antigravity + Hermes Dual + NotebookLM + Mesa de Edición)

## 0. Fase 0 Obligatoria — Reunión de Arranque (Plan + Velocidad + Aprobación)
Siempre que el usuario convoque el **Plan Olimpo** con una tarea nueva (auditoría, informe de gestión, dictamen técnico/jurídico, tesis, artículo científico, comunicación u ordenanza), **antes de ejecutar herramientas pesadas o redactar el entregable definitivo**:
1. **Analizar el encargo** (objetivo, destinatario, carpeta/archivos y cuadernos Olimpo aplicables).
2. **Presentar un Plan de Trabajo conciso** indicando:
   - Fases y entregables exactos (p. ej. Word comentado, hoja ejecutiva, dictamen o capítulo).
   - Qué cuaderno(s) de NotebookLM se consultarán y qué registro de `mesa-edicion-olimpo` se aplicará (*Académico/Tesis*, *Jurídico*, *Técnico* o *Literario*).
   - **Velocidad recomendada (obligatorio declarar explícitamente):**
     - **Velocidad 1 — Rápida (consumo mínimo):** Oficios, comunicaciones, cuadros cortos, pulido de 1–3 páginas → Solo Antigravity (`Neon Medium`) + `mesa-edicion-olimpo` (+ consulta puntual a NotebookLM si cita norma).
     - **Velocidad 2 — Redacción Seria (consumo moderado):** Informes de gestión, capítulos de tesis, artículos científicos → Antigravity (`High`) + NotebookLM (citas verificadas) + `mesa-edicion-olimpo` por secciones.
     - **Velocidad 3 — Plan Olimpo Completo (artillería pesada):** Ordenanzas de presupuesto completas, expedientes multi-archivo, dictámenes de alto riesgo → Hermes Dual en paralelo (`qwen4-max` + `deepseek-v4-pro`) + NotebookLM + Python (`Decimal`) + `mesa-edicion-olimpo` + cirugía OOXML.
3. **Esperar revisión y aprobación explícita del usuario** antes de iniciar la ejecución *(salvo que el usuario indique expresamente desde el inicio «ejecuta directo sin esperar plan»)*.

## 1. Arquitectura y Carpetas Locales
Raíz local del repositorio de trabajo:
`C:\Users\pedro\Documents\Concejo Municipal\Plan Olimpo\`
- `00_Indice_Maestro/` — Catálogo maestro depurado de 574 leyes + 30 reglamentos (`Indice_Maestro_Leyes_Venezuela.xlsx` y `.md`) y compendios históricos.
- `01_Municipal_Presupuesto/` — Núcleo Municipal, Presupuesto y Control.
- `02_Tributario_Economico/` — Tributario, Económico y Financiero.
- `03_Laboral_Social/` — Laboral, Función Pública y Social.
- `04_Constitucional_Territorio/` — Constitucional, Poder Popular y Territorio.
- `05_Codigos_General/` — Códigos y Derecho General.
- `06_Ordenanzas_Guaicaipuro/` — Ordenanzas Municipales vigentes, reglamentos internos y acuerdos de cámara del Municipio Bolivariano de Guaicaipuro.
- `scripts/` — Scripts Python deterministas de ingesta, extracción de texto y validación.

## 2. Tabla de Enrutamiento Automático en NotebookLM (`notebooklm` MCP)
Antes de consolidar cualquier informe, dictamen u observación normativa, consultar primero el cuaderno correspondiente mediante `ask_question(notebook_id=..., source_format="footnotes", ...)`:

| Materia / Tipo de Consulta | `notebook_id` activo en MCP | Fuentes | URL en Gemini Notebook |
|---|---|---|---|
| **Olimpo 01 + Índice Maestro: Municipal, Presupuesto, Ordenanzas, Control Fiscal, LOPA/LOAP, Catálogo 604 normas** | `leyes` *(activo por defecto)* | 19 | `https://notebook.google.com/notebook/1ffcf5fb-4adb-45b6-8280-f81cb55fff16` |
| **Olimpo 02: Tributario, Económico y Financiero (COT, IVA, Aduanas, SENIAT, BCV, Hidrocarburos, Minas)** | `olimpo-02-tributario-econ-mico` | 14 | `https://notebook.google.com/notebook/a7afd977-6fe9-49e8-9bf1-8a64a674c509` |
| **Olimpo 03: Laboral, Función Pública y Social (LOT, LOPT, LOPCYMAT, LEFP, RAC, Seguridad Social, Salud, Educación)** | `olimpo-03-laboral-funci-n-p-bl` | 17 | `https://notebook.google.com/notebook/d2ee0200-66f6-4f95-b11b-a016b0b20e20` |
| **Olimpo 04: Constitucional, Poder Popular y Territorio (Consejos Comunales, Urbanismo, Territorio, Catastro, Ambiente)** | `olimpo-04-constitucional-poder` | 12 | `https://notebook.google.com/notebook/a08eb414-e288-4cd7-be21-879547c57a5c` |
| **Olimpo 05: Códigos y Derecho General (CC, CPC, CCom, Penal, COPP, Amparo, TSJ, Expropiación, Propiedad Horizontal)** | `olimpo-05-c-digos-y-derecho-ge` | 19 | `https://notebook.google.com/notebook/ea607046-e38e-4fb5-8cde-fd012121ed08` |
| **Olimpo 06: Ordenanzas Municipales de Guaicaipuro (Presupuesto, Tributos, Reglamentos internos y Acuerdos de Cámara)** | `olimpo-06-ordenanzas-municipal` | 2+ | `https://notebook.google.com/notebook/abe08aad-e675-448d-a485-f5297aa0075c` |

> **Regla de verificación estricta:**
> 1. Siempre verificar primero con `list_notebooks()` cuáles cuadernos Olimpo están registrados.
> 2. Priorizar siempre los cuadernos de NotebookLM registrados; solo recurrir a fuentes locales o búsqueda externa cuando la norma aún no esté cargada en el cuaderno correspondiente, dejándolo indicado explícitamente en el informe.
> 3. Cero citas de artículos «de memoria».

## 3. Flujo Operativo de 4 Pasos (Plan Olimpo)
1. **Clasificación y enrutamiento (Antigravity):** Identificar los archivos del expediente, las reglas locales aplicables y el/los cuaderno(s) Olimpo que corresponden a la materia.
2. **Doble auditoría en paralelo en segundo plano (Hermes CLI UTF-8):**
   - **Instancia 1 (`qwen4-max`):** barrido masivo de Word/Excel/PDF, aritmética determinista con Python (`Decimal`), partidas contra Clasificador ONAPRE, erratas y consistencia de nombres → escribe en archivo aislado propio (`hallazgos_qwen.*`).
   - **Instancia 2 (`deepseek-v4-pro`, `--provider deepseek`):** fiscal lógico/jurídico, contradicciones entre artículos, remisiones rotas, trampas de clasificación y lectura de «abogado de la contraparte» → escribe en archivo aislado propio (`hallazgos_deepseek.*`).
   - *Nota técnica Windows:* Usar launcher Python en UTF-8 invocando `C:\Users\pedro\AppData\Local\hermes\bin\hermes.exe chat --query-file - --oneshot --format stream-json --source tool` (evita el límite de 3 min del MCP y protege tildes/ñ). Añadir `--yolo` solo con autorización del usuario. Ambos procesos solo leen los originales y jamás editan el mismo `.docx` a la vez.
3. **Tribunal de Verificación Legal y Numérica (Antigravity + NotebookLM):**
   - Contrastar toda cita legal y artículo contra el cuaderno Olimpo correspondiente (`source_format="footnotes"`).
   - Verificar todas las cifras y cruces en Python (`Decimal`).
   - Descartar duplicados y falsos positivos entre Qwen y DeepSeek.
4. **Mesa de Edición Final (`mesa-edicion-olimpo` + `humanizer`):**
   - Antes de emitir cualquier informe, dictamen, exposición de motivos o comentario extenso, aplicar los 4 filtros de `mesa-edicion-olimpo` (limpieza anti-IA, cirugía gramatical en español culto, blindaje conceptual/normativo y segunda pasada de ritmo) calibrados al registro requerido (Académico/Tesis, Jurídico, Técnico o Literario).
5. **Entrega blindada (Cirugía OOXML + Hoja Ejecutiva):**
   - Nunca rehacer un Word oficial desde cero: trabajar sobre una **copia** (`*_CON_COMENTARIOS.docx`; si está abierto, `_v2`, `_v3`) inyectando comentarios nativos (`word/comments.xml`) y sombreado amarillo (`#FFFF00`) preservando 100% membretes, negritas, tablas y firmas. Validar con `zipfile`, `lxml` y `python-docx`.
   - Si el destinatario no es técnico (concejales/autoridades), generar además una hoja ejecutiva de **1 sola página** en español llano.

## 4. Chequeos Presupuestarios Municipales Fijos (Concejo Municipal)
Al auditar ordenanzas de ingresos y gastos municipales, comprobar de oficio:
- Coherencia interna y cruzada entre **Cuadro A** (Ingresos), **Cuadro B** (Créditos por Sectores/Programas/Fuentes) y **Cuadro C** (Transferencias).
- Integridad de fuentes: alertar si transferencias nacionales (ej. `3.05.01.03.01` Transferencias Corrientes Internas de la República) se mezclan en «Ingresos Propios» dejando «Otras Fuentes» en cero.
- **8% del Concejo Municipal:** verificar que se calcule exactamente sobre **`3.01.00.00.00` Ingresos Ordinarios**.

## 5. Elección Inteligente de Lenguaje (Rust vs. Python)
Para cualquier código o utilidad nueva dentro del Plan Olimpo:
- **Usar Rust** para herramientas CLI definitivas o de uso recurrente, descargadores concurrentes masivos (p. ej. descarga/indexación de Gacetas Oficiales), procesamiento intensivo/paralelo de grandes lotes de archivos o datos, servidores/bots de larga duración, o cuando convenga distribuir un ejecutable `.exe` rápido e independiente.
- **Usar Python** (o PowerShell cuando corresponda) para scripts rápidos de un solo uso, manipulación directa de documentos Office/PDF (`python-docx`, `openpyxl`, `lxml`, `pypdf`, cálculos exactos con `Decimal`), ciencia de datos/IA o prototipos de iteración rápida.
- **En casos intermedios:** indicar brevemente en una línea cuál lenguaje conviene más y por qué antes de implementar.

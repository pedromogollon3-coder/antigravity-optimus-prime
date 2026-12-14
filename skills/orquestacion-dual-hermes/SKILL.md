---
name: orquestacion-dual-hermes
description: >-
  Protocolo de orquestación en segundo plano con dos instancias paralelas de Hermes Agent
  (Qwen 4 Max + DeepSeek V4 Pro) coordinadas por Antigravity y respaldadas por NotebookLM
  (cuaderno "Leyes") como fuente prioritaria de verificación legal estricta para auditorías
  pesadas de documentos, presupuestos, ordenanzas, expedientes y dictámenes jurídicos.
  Activar cuando el usuario pida delegar una auditoría pesada en Hermes, correr Qwen y
  DeepSeek en paralelo, hacer doble verificación con Hermes en segundo plano, o consolidar
  hallazgos jurídicos/presupuestarios en Word sin dañar el formato original.
---

# Protocolo de Orquestación Dual: Antigravity + Hermes (Qwen 4 Max & DeepSeek V4 Pro) + NotebookLM (`Leyes`)

## 1. Cuándo usar este protocolo
- **NO usar** para preguntas rápidas, ediciones puntuales o tareas de menos de 2 minutos (resolver directo en Antigravity).
- **SÍ usar** para expedientes pesados, auditorías presupuestarias completas, revisiones de ordenanzas/contratos largos o dictámenes donde aporta valor real tener **dos motores independientes en paralelo** y **verificación normativa estricta contra el cuaderno `Leyes`**.

## 2. Arquitectura en paralelo (cero colisiones de archivos)
Cuando se despliegan dos instancias de Hermes simultáneamente en segundo plano:

1. **Instancia 1 — `qwen4-max` (Auditor documental y de tablas):**
   - Barrido exhaustivo de múltiples archivos (Word, Excel, PDF), validación de partidas/clasificadores, sumas con Python (`Decimal`), ortografía/erratas en mayúsculas y consistencia de nombres.
   - Salida exclusiva en archivo propio (p. ej. `scratch/hallazgos_qwen.json` o `revision_qwen.md`).
2. **Instancia 2 — `deepseek-v4-pro` (`--provider deepseek`, Fiscal lógico / jurídico):**
   - Contradicciones internas entre artículos, remisiones rotas, coherencia normativa, «trampas» de clasificación entre cuadros y lectura de «abogado de la contraparte».
   - Salida exclusiva en archivo propio (p. ej. `scratch/hallazgos_deepseek.json` o `revision_deepseek.md`).
3. **Regla estricta de aislamiento de escritura:**
   - Ambas instancias **solo leen** los archivos originales del usuario; **nunca** editan el mismo `.docx` simultáneamente ni sobreescriben el archivo original.
   - En repositorios Git de código, usar `--worktree` para aislar cambios.

## 3. Verificación jurídica prioritaria con NotebookLM (`Leyes`)
Antes de consolidar cualquier informe, dictamen u observación normativa generada por Antigravity, Qwen 4 Max o DeepSeek V4 Pro:
- **Prioridad obligatoria al cuaderno `Leyes`:** Consultar primero el servidor MCP `notebooklm` sobre el cuaderno **`Leyes`** (`id: leyes`, URL `https://notebook.google.com/notebook/1ffcf5fb-4adb-45b6-8280-f81cb55fff16`) mediante `ask_question(notebook_id="leyes", source_format="footnotes", ...)` para verificar el texto exacto de artículos, competencias, plazos y citas textuales.
- **Respaldo ordenado (fallback):** Únicamente si una ley, decreto u ordenanza aún **no** está cargada dentro del cuaderno `Leyes`, se puede complementar con documentos locales de la carpeta o búsqueda externa, dejando constancia expresa de que esa norma no provenía de `Leyes`.
- **Cero citas de memoria:** Ningún artículo citado en un informe final debe quedar sin contrastar contra `Leyes` o el documento normativo real en disco.

## 4. Ejecución técnica en Windows (sin corte de 3 minutos)
El puente MCP `hermes-bridge` corta a los 3 minutos (`context deadline exceeded`). Para barridos pesados:
- Usar un launcher Python en `scratch/` que invoque `C:\Users\pedro\AppData\Local\hermes\bin\hermes.exe` en **UTF-8** vía `stdin` (`--query-file -`) para no corromper tildes ni `ñ` en PowerShell 5.1:
  - Qwen: `hermes.exe chat --query-file - --oneshot --format stream-json --source tool -m qwen4-max --in "<WORKDIR>"`
  - DeepSeek: `hermes.exe chat --query-file - --oneshot --format stream-json --source tool -m deepseek-v4-pro --provider deepseek --in "<WORKDIR>"`
- Añadir `--yolo` solo cuando el usuario haya autorizado la ejecución desatendida de scripts de auditoría.
- Lanzar cada instancia en segundo plano con `run_command` (`WaitMsBeforeAsync: 5000`, `NotificationTimeoutSeconds: 240`) y esperar la notificación reactiva del sistema (cero bucles de polling).

## 5. Consolidación y cirugía limpia por Antigravity
Al terminar ambas instancias:
1. **Cruce y verificación normativa:** Antigravity lee ambas salidas (`qwen` y `deepseek`), contrasta toda cita legal contra **NotebookLM (`Leyes`)**, elimina duplicados y descarta falsos positivos.
2. **Verificación determinista:** Toda cifra, suma, porcentaje o cruce entre cuadros se valida en Python con `Decimal` (cero cálculo mental).
3. **Cirugía OOXML en Word (nunca rehacer desde cero):**
   - Trabajar siempre sobre una **copia** (`*_CON_COMENTARIOS.docx`; si está abierto en Word, guardar como `_v2.docx`, `_v3.docx`).
   - Inyectar comentarios nativos (`word/comments.xml` + `commentRangeStart`/`End`/`Reference` + `[Content_Types].xml` + `word/_rels/document.xml.rels`) y sombreado amarillo (`#FFFF00`) cuando aplique, preservando 100% membretes, fuentes, negritas, tablas y firmas.
   - Validar el `.docx` resultante con `zipfile`, `lxml` y `python-docx` antes de entregarlo.
4. **Entregable ejecutivo opcional:** Cuando el destinatario no sea técnico (ej. concejales o autoridades), generar una hoja ejecutiva de **1 sola página** en español llano con KPIs visuales y cifras clave.

## 6. Reglas de verificación presupuestaria municipal (Concejo Municipal)
Al auditar ordenanzas de ingresos y gastos municipales, verificar siempre de oficio:
- **Coherencia interna y cruzada** entre Cuadro A (Ingresos), Cuadro B (Créditos por Sectores/Programas/Fuentes) y Cuadro C (Transferencias).
- **Integridad de fuentes de financiamiento:** alertar si transferencias nacionales (p. ej. `3.05.01.03.01` Transferencias Corrientes Internas de la República) se mezclan impropiamente dentro de «Ingresos Propios» dejando «Otras Fuentes de Financiamiento» en cero.
- **Asignación del Concejo Municipal:** verificar que se respete el **8%** calculado sobre **`3.01.00.00.00` Ingresos Ordinarios** (y alertar si fue dividido con Contraloría o calculado sobre una base incorrecta).

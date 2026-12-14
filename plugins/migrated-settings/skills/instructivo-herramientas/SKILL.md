---
name: instructivo-herramientas
description: Experto en crear instructivos, manuales de usuario y guías paso a paso en PDF para hojas de cálculo de Excel (.xlsx, .xls, .xlsm, LibreOffice), para artefactos o aplicaciones (páginas HTML, calculadoras, dashboards, formularios, apps web, programas locales con .bat) y para flujos de trabajo. Audita la herramienta real, sigue la ruta cronológica del trabajo del usuario, dibuja diagramas a color con cajas y flechas, toma capturas de cada hoja o pantalla con globos numerados, explica qué llenar en cada campo, incluye un caso resuelto con cifras verdaderas y archivos de práctica, escenarios frecuentes, solución de problemas y lista de verificación, con diseño didáctico (portada, índice, cajas de consejo/atención, tablas). Úsala SIEMPRE que el usuario pida un instructivo, manual, guía de uso, tutorial, "manual para dummies", documentación para usuarios finales, "cómo se usa", "explica cómo utilizar" o capacitación sobre una hoja de Excel, plantilla, libro de cálculo, artefacto, calculadora, aplicación, sistema o flujo de trabajo que él tenga o que se acabe de crear, aunque no diga "PDF" ni "instructivo". También para actualizar un instructivo existente tras cambios en la herramienta.
---

# Instructivos expertos para hojas de Excel y artefactos

Un buen instructivo hace que una persona que nunca vio la herramienta la use bien la primera vez, y que pueda comprobar por sí misma que el resultado es correcto. Para lograrlo no basta con describir: hay que **auditar la herramienta real**, **mostrarla** (capturas), **enseñar con un caso resuelto** con cifras verdaderas y **anticipar los errores** del usuario. Esta skill recoge un método probado que produjo un instructivo de 30 páginas muy bien valorado para una herramienta de cálculo de prestaciones sociales.

Escriba en el idioma del usuario (por defecto, español con tildes correctas y trato de "usted"). El formato de salida por defecto es **PDF**; si el usuario pide Word, use la skill de docx con la misma estructura.

**Dos reglas que el usuario valora por encima de todo** (aprendidas con el instructivo de Expedientes de Contratación, noviembre 2026, el modelo de referencia más reciente):
1. **Ruta cronológica.** El cuerpo del instructivo sigue el orden real del trabajo del usuario, desde su punto de partida (p. ej. "tengo las cotizaciones en la mano") hasta el resultado final (p. ej. "imprimo el expediente"): un capítulo por parada, numerados en ese orden, y un diagrama `Ruta` al inicio que muestre las paradas. Lo de consulta (casos especiales, menús alternativos, configuración, mensajes, problemas) va al final. Si el usuario no dijo el punto de partida y el de llegada, dedúzcalos de su forma de trabajar o pregúnteselos.
2. **Visual y colorido.** Diagramas vectoriales con cajas de color, flechas y rombos (`scripts/diagramas_lib.py`), capturas con globos numerados y tablas que expliquen cada número. Un instructivo de 25 páginas lleva del orden de 8–12 diagramas.

## Flujo de trabajo

Siga las fases en orden. Las fases 1 y 2 son las que separan un instructivo experto de uno genérico: no las salte.

### Fase 1 — Auditar la herramienta (antes de escribir una sola línea)

El instructivo solo puede citar celdas, botones y resultados que existen. Un instructivo que menciona "la celda C9" cuando el dato está en C10 destruye la confianza del usuario.

**Hojas de Excel:**
1. Si es `.xls`, conviértalo a `.xlsx` en una copia de trabajo (Excel COM `SaveAs(…, 51)` o `soffice --headless --convert-to xlsx`). No toque el original.
2. Ejecute `python scripts/inventario_excel.py "<libro>.xlsx" --salida inventario.md` y léalo: hojas, nombres definidos, **celdas de entrada** (azules/amarillas o con lista desplegable), validaciones, errores.
3. Lea las fórmulas clave de cada hoja de resultados (openpyxl sin `data_only`) para entender **cómo** se calcula cada resultado, no solo qué muestra. Ese "cómo" es lo que el instructivo enseña.
4. Obtenga valores calculados: abra con `data_only=True` un archivo guardado por Excel/LibreOffice. Si lo generó openpyxl, recalcule primero (Excel COM `CalculateFull()` + guardar, o el `recalc.py` de la skill xlsx).
5. Arme un **mapa de la herramienta**: hoja → función → qué debe hacer el usuario (llenar / verificar / solo consultar), y la lista de entradas con celda exacta, tipo de dato y opciones.

**Artefactos / apps HTML:** lea el código completo y liste pantallas o secciones, controles (campos, botones, selectores, pestañas), qué valida cada campo, qué se guarda y dónde (localStorage, base compartida, nada), mensajes de error y estados vacíos. Detalles en `references/artefactos.md`.

### Fase 2 — Ejemplo resuelto (o caso práctico) con cifras verdaderas

Elija un caso realista (si el archivo trae datos de ejemplo, úselos). Si la herramienta no calcula (visor, organizador, formulario), haga un **caso práctico**: genere archivos de muestra ficticios del dominio del usuario y entréguelos en una carpeta «Práctica - <Herramienta>» junto al instructivo (ver `references/artefactos.md`). Rastree cada cifra importante desde las entradas hasta el resultado final, apoyándose en las fórmulas reales, y verifique que el número que escribirá coincide con el que muestra la herramienta. **Nunca invente ni redondee cifras "a ojo"**: si una cifra del instructivo no coincide con la herramienta, el usuario concluirá que una de las dos está mal. Anote las cifras clave para verificarlas al final con `qa_pdf.py --cifras`.

### Fase 3 — Capturas reales

- Excel: `python scripts/export_capturas.py "<libro>.xlsx" --salida capturas`. Para hojas muy largas limite el área: `--area "Hoja=$A$1:$U$44"`. Sale `capturas/img_<Hoja>_<n>.png` ya recortado.
- HTML, estado inicial: `python scripts/export_capturas.py app.html --salida capturas`.
- HTML con datos, modos, errores o vista móvil: arnés de demostración + `python scripts/capturas_html_estados.py app_demo.html --estados estados.json --salida capturas` (procedimiento completo en `references/artefactos.md`). No use `--screenshot` de Chrome headless para esto: congela el reloj y la app se queda en "Cargando…".
- Tamaño en el PDF: capturas de pantalla completa con `maxh=8.5` (caben dos secciones por página); barras y encabezados recortados con `maxh=1.6–2.2`.
- Mire cada captura antes de usarla. Si ve `####`, textos cortados o datos de ejemplo absurdos, corríjalos en la herramienta (o avise al usuario) y vuelva a capturar: el instructivo hereda los defectos visibles de la herramienta.

### Fase 3b — Diagramas

Planifique los diagramas junto con el guion y constrúyalos con `scripts/diagramas_lib.py` (vea el catálogo ejecutando `assets/ejemplo_diagramas.py`, que produce un PDF muestrario con cada uno). Se insertan como cualquier bloque: `doc.story.append(Ruta([...])); doc.espacio(10)`.

| Diagrama | Para qué |
|---|---|
| `Ruta` | Mapa de las paradas del trabajo; abre el instructivo y ordena los capítulos. |
| `Flujo` | Proceso corto en fila (abrir el programa, del botón al resultado). |
| `Decision` | Elegir entre dos caminos que terminan en el mismo lugar (p. ej. con o sin una herramienta auxiliar). |
| `MapaCarpeta` | Qué hay en la carpeta, con etiquetas USO DIARIO / SE LLENA SOLO / CONFIGURAR UNA VEZ / NO TOCAR. |
| `DocumentoAFormulario` | De dónde sale cada dato (un documento de origen) y a qué campo va. Muy valorado. |
| `Matriz` | Estados u opciones contra sus efectos, con ✓/✗. |
| `Pasos` | Orden de llenado de secciones y quién hace cada una (Usted / Automático / Ya viene lleno). |
| `Semaforo` | Resultado de validar: verde, amarillo (avisos), rojo (errores) y bucle de corrección. |
| `Union` | Dos fuentes que se combinan en un proceso (p. ej. perfil + expediente → documento). |
| A medida | Herede de `Diagrama` y use `caja`, `flecha` (con codos y rótulo), `rombo`, `circulo`, `etiqueta`, `check`, `equis`. |

Colores con sentido fijo: verde = uso diario / correcto; amarillo = automático / aviso; azul = usted lo hace / configurar; rojo = no tocar / error; morado = viene de otra fuente; gris = opcional. Renderice cada diagrama y mírelo antes de usarlo: textos montados o cajas que se tocan se corrigen en las coordenadas.

### Fase 4 — Redactar el guion

Use la estructura de `references/estructura.md` (léala ahora). Adáptela: omita secciones que no apliquen y agregue las que la herramienta necesite. Aplique el estilo de `references/estilo.md`: explica el *porqué*, tablas "Celda | Campo | Qué ingresar | Observaciones", cajas de CONSEJO / ATENCIÓN / IMPORTANTE / BASE LEGAL, fórmulas en bloques de código, escenarios frecuentes y solución de problemas.

### Fase 5 — Construir el PDF

Copie `assets/plantilla_instructivo.py` a una carpeta de trabajo, rellénela con el contenido y ejecútela. Usa `scripts/instructivo_lib.py`, que ya resuelve portada, índice automático con números de página, marcadores, encabezado/pie, tablas con cebra, cajas, capturas con marco y pie de figura.

Reglas aprendidas a la fuerza:
- **Escriba las tildes directamente** en el `.py` (UTF-8). No escriba sin tildes "por seguridad" para corregir después con reemplazos masivos: rompen nombres de hojas (`Liquidacion`), rutas de archivo y nombres definidos, y dejan errores como "comisiónes".
- Los nombres de hojas, celdas, archivos y nombres definidos se citan **exactamente** como están en la herramienta (aunque no lleven tilde), preferiblemente en cursiva o como `Hoja!C9`.
- En celdas de tabla, el marcado `<b>…</b>` funciona; el resto del texto se escapa solo. En párrafos, escriba `&amp;`, `&lt;`, `&gt;` para mostrar `&`, `<`, `>`.
- Bloques `code()`: líneas de máximo ~85 caracteres o se cortan feo. Use `\n` para separar líneas.
- Columnas con fechas o montos: ancho mínimo 2,2 cm. Los anchos de cada tabla deben sumar 17 cm (A4).
- Puede escribir los iconos reales de los botones (➖ ➕ ⟲ ✔ ⚠ ⬅ ➡): la biblioteca usa una fuente de símbolos de respaldo. Si al construir aparece "AVISO: caracteres sin glifo", reemplace esos caracteres por el nombre del botón.
- No agregue `KeepTogether` propios alrededor de `imagen()` ni de títulos: la biblioteca ya pega cada título a su bloque y la imagen a su pie; anidarlos deja medias páginas en blanco.
- Antes de un título seguido de un diagrama alto, agregue `doc.story.append(CondPageBreak(<alto del bloque> * cm))`: el título solo se pega al primer párrafo, y el diagrama puede quedar en la página siguiente dejando el título suelto.
- Si `qa_pdf.py` informa una imagen separada de su pie (o el pie aparece arriba de la página siguiente), baje su `maxh` hasta que quepa entera.

### Fase 6 — Control de calidad (obligatorio)

1. `python scripts/qa_pdf.py "<instructivo>.pdf" --salida qa --cifras "<cifra1>" "<cifra2>"`.
2. Corrija en la fuente: marcado crudo, tildes faltantes (revise cada caso; los nombres de hoja o archivo sin tilde son correctos), encabezados huérfanos, páginas con más de la mitad en blanco, cifras no encontradas, y cualquier "AVISO: caracteres sin glifo" de la construcción.
3. **Mire los montajes** `qa/montaje_*.png` (y amplíe las páginas dudosas renderizándolas a mayor resolución): iconos convertidos en cuadros vacíos, tablas desbordadas, fechas partidas en dos líneas, capturas ilegibles. El control automático no detecta todo: la revisión visual es obligatoria.
4. Relea las celdas citadas contra el inventario de la Fase 1.
5. Regenere hasta que todo esté limpio.

### Fase 7 — Entrega

Guarde el PDF junto a la herramienta (nombre: `Instructivo - <Nombre de la herramienta>.pdf`), con la carpeta de práctica si la creó, y entréguelo al usuario. En la respuesta resuma en pocas líneas qué cubre (secciones principales, nº de páginas, que incluye capturas y ejemplo resuelto) y cualquier advertencia real (por ejemplo, datos que la herramienta aún no tiene y que afectan el ejemplo). Si durante la auditoría encontró defectos en la herramienta, dígalo: el usuario valora saberlo.

## Recursos de la skill

| Recurso | Cuándo usarlo |
|---|---|
| `references/estructura.md` | Fase 4: esqueleto de secciones y qué poner en cada una (Excel y artefactos). |
| `references/estilo.md` | Fase 4: voz, recursos didácticos, cómo escribir cada tipo de tabla y caja. |
| `references/artefactos.md` | Cuando la herramienta es un artefacto/app HTML en lugar de Excel. |
| `scripts/inventario_excel.py` | Fase 1: radiografía del libro (entradas, nombres, validaciones, errores). |
| `scripts/export_capturas.py` | Fase 3: capturas PNG recortadas por hoja de Excel, o del estado inicial de una página HTML. |
| `scripts/capturas_html_estados.py` | Fase 3: capturas de una app HTML en varios estados (con datos, modos, errores, móvil). |
| `scripts/instructivo_lib.py` | Fase 5: biblioteca de maquetación (no hace falta leerla; la plantilla muestra su uso). |
| `scripts/diagramas_lib.py` | Fase 3b: diagramas a color (Ruta, Flujo, Decision, MapaCarpeta, Matriz, Semaforo, Pasos, Union, DocumentoAFormulario y primitivas). |
| `assets/ejemplo_diagramas.py` | Fase 3b: muestrario ejecutable de todos los diagramas, con textos de ejemplo para copiar. |
| `assets/plantilla_instructivo.py` | Fase 5: punto de partida con todos los componentes. |
| `scripts/qa_pdf.py` | Fase 6: control de calidad y montajes para revisión visual. |

Dependencias: `reportlab`, `pymupdf`, `Pillow`, `openpyxl`; para apps HTML con estados, `playwright` (usa el Chrome/Edge instalado). Instálelas con pip si faltan. Las capturas de Excel usan Microsoft Excel en Windows o LibreOffice en otros sistemas.

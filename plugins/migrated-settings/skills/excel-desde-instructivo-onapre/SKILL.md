---
name: excel-desde-instructivo-onapre
description: Convierte un instructivo de la ONAPRE (PDF de formulación o de ejecución presupuestaria venezolana, por ejemplo el Nº 21 de municipios o el Nº 4 de entes descentralizados) en un libro de Excel totalmente formulado, con captura única (celdas azules), una hoja por formulario, enlaces entre formularios, datos de ejemplo coherentes que cuadran, cuadro de verificaciones CUADRA/REVISAR, y una versión con ejemplo y otra en blanco, revisadas en Excel antes de entregarlas. Úsala SIEMPRE que el usuario entregue o mencione un instructivo ONAPRE, un PDF de formularios presupuestarios (formas 2100, 0401, etc.) o una plantilla vieja de esos formularios y pida pasarlo a Excel, "configurarlo como el instructivo 21", armar el libro unificado, hacer la plantilla formulada, llenarlo con datos de ejemplo o actualizarlo a la edición nueva, aunque no diga "skill" ni "fórmulas". No la uses para escribir el manual en PDF de un Excel ya hecho (eso es instructivo-herramientas).
---

# Excel formulado a partir de un instructivo ONAPRE

El objetivo es que el usuario reciba un libro donde **cada dato se escribe una sola vez** y todo lo demás (resúmenes, consolidados, cuentas económicas, verificaciones) se calcula. Además, el libro trae un **ejemplo que cuadra**, para comprobar las fórmulas. Al usuario le importan las fórmulas y que todo cuadre; los montos del ejemplo pueden ser inventados, siempre que sean coherentes.

El usuario de referencia (Pedro, Dirección de Presupuesto de un concejo municipal) **no lee inglés**. Todo lo que vea (hojas, notas, mensajes) va en español, sin jerga técnica. Antes de un trabajo largo, avísale cuánto puede tardar; durante el trabajo, dale avances cortos.

## Flujo de trabajo

### 1. Reconocer el documento
- Confirma **qué tipo de instructivo es**. Un PDF de **formulación** (ONAPRE: Nº 21 municipios, Nº 4 entes, etc.) no es lo mismo que un informe de **ejecución trimestral** (por ejemplo, el "Instructivo 4" de la Gobernación de Miranda). Pueden tener números de forma parecidos y ser formatos distintos. Si lo que el usuario entrega no coincide con lo que pide, pregúntale antes de construir.
- Extrae el PDF con `scripts/extraer_pdf.py <pdf> <carpeta>`. Saca el texto por página, el mapa "FORMULARIO NNNN → páginas" y una imagen de cada página con poco texto, que suele ser el dibujo del formulario.
- Si el PDF es escaneado (casi sin texto), usa OCR (ocrmypdf o Tesseract) y revisa los resultados con más cuidado.

### 2. Leer cada formulario
Por cada formulario, toma nota de: objetivo, columnas con su número de campo [n], filas fijas (rubros, tipos de cargo), celdas que "no aplican" (gris oscuro o negrilla en el dibujo), reglas de cálculo ("totalice horizontalmente 6 a 9", "mínimo 50 % de los ingresos") y "Otras consideraciones" (qué partidas deben cuadrar con qué formulario). **Mira las imágenes** de las páginas de formulario: el texto extraído pierde la disposición. Para listados largos de códigos (cuenta ahorro-inversión, clasificadores), usa `scripts/extraer_lineas_codigo.py`.

Pregunta al usuario qué formularios **no usa** su organismo. Si ya lo dijo antes (en la memoria o en la conversación), aplícalo sin volver a preguntar y menciónalo en la entrega.

### 3. Diseñar la captura única (lo más importante)
Lee `references/patrones.md` antes de escribir código. Resumen:
- **Datos generales** (identificación, año) en una hoja, como nombres definidos (ENTIDAD, PERIODO…) que encabezan todo.
- **Tabla de detalle del gasto** (hoja DISTRIBUCION): una fila por categoría programática × partida × fuente de financiamiento, más columnas de receptor y marca de inversión. De ella salen, con SUMIFS, casi todos los resúmenes: por sector, por programa, por partida, por fuente, inversión y transferencias.
- **Índice de categorías** (sectores, programas, proyectos, actividades), editable.
- **Clasificador completo**: usa `assets/clasificador_2025.json` (Clasificador Presupuestario de Recursos y Egresos ONAPRE 2025: 782 ramos y 1.334 partidas, sacados del PDF oficial).
  - Hoja **CATALOGO**: todas las partidas, más filas azules para agregar.
  - Hoja **RAMOS**: todos los ramos; la denominación de los recursos (2102, 0409) sale de ahí.
  - Los formularios por partida (2119-2121, 0410) muestran **solo las partidas con monto** y sus totales (patrón 14 de patrones.md).
  - Verificación: todo código de ingreso y de gasto existe en el clasificador.
  - Si el usuario trae otra edición del clasificador, extráela con `scripts/extraer_clasificador.py`. No inventes códigos.
- **Conversión a la cuenta ahorro-inversión** (2127, 0420): usa la tabla oficial del Clasificador Económico de los Egresos (`assets/clasif_economico_2026.json`) con `scripts/conversion_oficial.py`. Lee la sección de conversión de `references/onapre.md` (excepciones, cuenta de capital, cuentas que la forma no trae). Pide el PDF del clasificador económico si el usuario tiene una edición más nueva.
- **Captura propia** sólo en los formularios que traen información que no está en otro lado: textos, cargos por género, metas, entes.
- Cuando el instructivo dice que un formulario "debe corresponderse" con unas partidas (por ejemplo, recursos humanos con 4.01), pon una **conciliación** al pie y una verificación. No dupliques la captura sin control.
- Los formularios que se imprimen "por sector" o "por programa" llevan **celdas selectoras** (azules) en lugar de una hoja por programa.

### 4. Construir con un script
Escribe un generador en Python (openpyxl) que importe `scripts/onapre_xlsx_lib.py`, donde están los estilos, las celdas azules, los encabezados, las fórmulas jerárquicas, las listas automáticas y el cuadro de verificaciones. Hay dos ejemplos completos y probados. Lee el que más se parezca al instructivo nuevo para copiar la forma de cada tipo de formulario, sin reescribirlo de memoria:
  - `assets/ejemplo_instructivo21/build_i21.py`: municipios. Resúmenes por sector y programa, matrices, inversión ≥ 50 % y cuenta ahorro-inversión.
  - `assets/ejemplo_instructivo4/build_i04.py`: entes. Siete fuentes, proyectos y acciones centralizadas, trimestres, tres años, y estados de resultados, caja y balance proyectados que cierran.
- Haz que el **mismo script** produzca la versión con ejemplo y la versión en blanco. La versión en blanco conserva catálogos y estructura genérica, pero no los datos del ejemplo.
- Genera los **datos de ejemplo dentro del script**, para que cuadren por construcción:
  - fija primero el gasto;
  - calcula los ingresos de cada fuente a partir del gasto (el último rubro absorbe el redondeo);
  - deriva de las partidas los montos de los formularios que deben conciliar (cargos, jubilados, metas).
  - Usa montos redondos (múltiplos de 1.000) para que no fallen las comparaciones exactas.
- Pon notas visibles donde un dato sea una **suposición**. Por ejemplo, un código de ramo que el PDF no trae: "verifíquelo en el Clasificador vigente".

### 5. Verificar en Excel real
No hay LibreOffice; usa Excel por COM con una instancia propia y nunca toques el Excel abierto del usuario. Corre `scripts/verificar_excel.py <libro.xlsx> [--hoja GUIA] [--guardar destino.xlsx]`: recalcula, lista las celdas con error (#REF!, #N/D, #¡VALOR!…), lee el cuadro de verificaciones y, si se lo pides, guarda desde Excel para que el archivo lleve valores calculados.
- Si Excel **no abre** el archivo, busca la causa quitando hojas una por una (el script tiene `--biseccion`). Suele ser un texto de plantilla sin reemplazar dentro de una fórmula (por ejemplo `{DAT}`); para prevenirlo, llama a `revisar_formulas(wb)` antes de guardar.
- Prueba también los **selectores** y los **cambios típicos**: cambiar el trimestre o el programa, insertar una partida. Todo debe seguir en CUADRA.
- Haz también una prueba **que debe fallar**, por ejemplo un % trimestral que pase del 100 % (`--poner`). Sirve para comprobar que las verificaciones avisan.
- Exporta a PDF e imagen algunas hojas (`--png`) y míralas: totales ilegibles, columnas cortadas, filas que se imprimen vacías.
- Guarda siempre los libros finales con `--guardar`. Excel no reconoce las áreas de impresión que escribe openpyxl; el script las vuelve a aplicar desde Excel.
- **Antes de reemplazar** un libro en la carpeta del usuario, comprueba que no lo tenga abierto (un archivo `~$…` o un error al renombrarlo). Si lo está, guarda los demás y pídele que lo cierre.
- Revisa `references/trampas.md` cuando algo no cuadre: casi todos los fallos que ya encontramos están ahí.

### 6. Entregar
- Deja dos archivos en la carpeta del usuario: "<Instructivo> - Libro con ejemplo.xlsx" y "<Instructivo> - Libro en blanco.xlsx", guardados desde Excel. **Nunca sobrescribas** el original ni un libro anterior del usuario.
- Guarda el generador junto a los libros (subcarpeta `_generador`), para poder rehacerlo cuando cambie algo.
- En el mensaje final, en español sencillo:
  1. qué hojas se escriben y cuáles se llenan solas;
  2. el resultado de las verificaciones;
  3. **qué tuviste que suponer porque el PDF no lo trae**;
  4. qué formularios omitiste.
- Si el usuario guarda memorias, deja una nota del proyecto con las decisiones y las trampas nuevas.

## Archivos de este skill
- `scripts/onapre_xlsx_lib.py`: biblioteca común (léela entera antes de escribir el generador; es corta).
- `scripts/extraer_pdf.py`: texto por página, mapa de formularios e imágenes de las páginas de formulario.
- `scripts/extraer_lineas_codigo.py`: listas "código + denominación" de un rango de páginas, sin duplicados.
- `scripts/extraer_clasificador.py`: Clasificador Presupuestario (PDF) a JSON, uniendo bien las denominaciones de varios renglones.
- `assets/clasificador_2025.json`: el clasificador oficial 2025 ya extraído y revisado (recursos 3.xx y egresos 4.xx).
- `assets/clasif_economico_2026.json` + `scripts/conversion_oficial.py`: Clasificador Económico de los Egresos 2026 y la hoja CONVERSION que sale de él; `scripts/extraer_clasificador_economico.py` para otra edición.
- `scripts/verificar_excel.py`: recalcular, buscar errores, leer verificaciones, guardar, bisección y exportar imágenes.
- `references/patrones.md`: cómo resolver cada tipo de formulario con fórmulas.
- `references/trampas.md`: errores ya vividos y su arreglo.
- `references/onapre.md`: conocimiento del dominio (estructura de códigos, fuentes, conversión partida → clasificador económico, sectores, reglas legales) y qué cosas NO trae el PDF.
- `assets/ejemplo_instructivo21/`: generador completo del Instructivo 21 (edición 2027), con 20 formularios y 17 verificaciones, más sus datos extraídos.
- `assets/ejemplo_instructivo4/`: generador completo del Instructivo 4 (edición 2027), con 22 formularios y 25 verificaciones; incluye `listas.py` para sacar del PDF las cuentas de los estados financieros.

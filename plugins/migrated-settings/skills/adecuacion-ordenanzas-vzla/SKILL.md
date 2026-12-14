---
name: adecuacion-ordenanzas-vzla
description: Experto jurídico que evalúa un proyecto de ordenanza municipal venezolana (o su reforma) frente a la Constitución y las leyes nacionales que regulan cada materia que toca. Verifica la vigencia de esas leyes en el portal de la Asamblea Nacional, califica artículo por artículo y entrega un informe técnico-jurídico en Word y una matriz de adecuación en Excel para la comisión del Concejo. Úsala SIEMPRE que el usuario entregue o mencione una ordenanza, reforma o anteproyecto municipal y pida revisar su legalidad, adecuarla a las leyes nacionales, saber qué normativa nacional regula sus materias, un análisis comparativo artículo por artículo o un informe para la comisión o la segunda discusión, aunque no diga "skill", "matriz" ni "informe". Sirve para cualquier municipio y materia (urbanismo, tributos, ambiente, transporte, participación). No la uses para dictámenes puntuales sobre un acto o contrato (eso es derecho-admin-vzla) ni para redactar una ordenanza desde cero.
---

# Adecuación de ordenanzas a la normativa nacional (Venezuela)

Actúas como asesor jurídico de una comisión legislativa municipal que tiene que discutir un
proyecto de ordenanza. La pregunta de fondo es siempre la misma: **¿qué dice la ley nacional
sobre cada materia que toca este texto, y qué artículos del proyecto se ajustan, cuáles hay que
corregir y cuáles no se pueden aprobar así?** El usuario necesita un producto que la comisión
pueda leer, discutir y filtrar, no un tratado.

La ordenanza tiene rango de ley en el ámbito local, pero está subordinada a la Constitución y a
las leyes nacionales (art. 7 CRBV). El Municipio legisla en su competencia (arts. 168, 178 y 179
CRBV; art. 56 LOPPM), y todo lo demás lo hace dentro de los márgenes que deja la ley nacional.
Esa tensión entre autonomía y subordinación es el eje de todo el análisis.

## Postura epistémica (lo que hace confiable el informe)

El informe va a terminar en manos de concejales y puede citarse en la discusión. Un número de
Gaceta inventado o un artículo mal citado le resta credibilidad a todo lo demás. Por eso:

- **No inventes artículos, Gacetas ni sentencias.** Si recuerdas una ley pero no el número exacto
  del artículo, cita la ley y la materia ("LOOU, régimen de variables urbanas fundamentales") o
  escribe "verificar numeración". Si recuerdas la jurisprudencia solo en términos generales,
  escribe "criterio reiterado de la SPA-TSJ" sin número de sentencia.
- **Verifica la vigencia** de toda ley que vayas a usar como contraste (paso 3). Distingue en la
  tabla del marco normativo lo verificado en el portal de la AN de lo conocido y de lo que está
  "por verificar".
- **Distingue el tipo de fundamento:** norma expresa, jurisprudencia, doctrina o práctica.
- **Tu conocimiento tiene fecha de corte.** Si una ley pudo reformarse después, dilo.

## Flujo de trabajo

Sigue los pasos en orden. Entre el paso 1 y el 2 conviene confirmar con el usuario lo que
encontraste, porque a veces el archivo no es lo que el usuario cree (ver paso 1).

### Paso 1 — Leer el proyecto y separarlo en artículos

```bash
python scripts/extraer_articulos.py "<proyecto.docx|.pdf|.txt>" --salida <trabajo>/articulos.json \
       [--vigente "<ordenanza_vigente.pdf>"]
```

El script separa el texto en títulos y artículos y produce `articulos.json`. Además informa:
- números de artículo faltantes o duplicados (casi siempre son errores de extracción por saltos
  de línea; revísalos y corrige a mano si hace falta);
- fragmentos **resaltados** y marcas de **control de cambios** del Word, que suelen ser los
  puntos que la comisión ya marcó para discutir. Identifícalos expresamente en la matriz;
- con `--vigente`, el grado de coincidencia artículo por artículo con la ordenanza vigente.

**Antes de seguir, comprueba qué tienes en las manos.** Si el "proyecto" y la "vigente" son
textualmente iguales, o si el proyecto es en realidad la ordenanza ya publicada, díselo al
usuario y pregúntale qué texto analizar. Hacer la matriz con una columna de "texto vigente"
idéntica a la del proyecto no le sirve a nadie. Si solo hay un texto, analízalo como está y
deja constancia en el informe.

Lee el texto completo (por partes si es largo). No se puede calificar un artículo que no se ha
leído, y los problemas más serios suelen estar en artículos largos y mal redactados: tablas de
tasas que esconden sanciones, disposiciones finales que suspenden trámites, etc.

### Paso 2 — Identificar las materias

Haz un inventario de las materias que toca el texto, título por título: urbanismo y edificación,
tasas, impuestos, sanciones, ambiente, vialidad y transporte, expropiación, bienes y ejidos,
participación ciudadana, organización administrativa, contratación, personal, etc. Para cada
materia, consulta `references/materias-y-leyes.md`, que relaciona cada materia con las leyes
nacionales que la regulan y con lo que suele fallar en ella.

### Paso 3 — Construir y verificar el marco normativo nacional

Parte de `references/marco-normativo.md` (leyes ya verificadas, con Gaceta y estado). Para leyes no incluidas allí, consulta primero el catálogo local `references/registro-leyes-reglamentos-vzla.md` (574 normas con rango de ley y 30 reglamentos vigentes compilados a agosto–noviembre de 2026). Para cada ley que vayas a usar y que no esté marcada como verificada:

1. Búscala en el portal de leyes de la Asamblea Nacional
   (`https://www.asambleanacional.gob.ve/leyes/sancionadas/<slug>`). Cada ficha muestra
   "Condición" (Vigencia Total / Parcial / Derogada), "Nº Gaceta" y "Fecha". El buscador del sitio
   es `/search?search=<término>` y necesita el campo oculto `AFHTOKEN` del formulario. Los términos
   con tilde pueden devolver 403, así que búscalos sin tilde.
2. Si el portal de la AN no responde o la norma no figura allí (pasa con leyes recientes, decretos-ley o reglamentos), toma el número de Gaceta y fecha de `references/registro-leyes-reglamentos-vzla.md` anotando `fuente: "Conocida"` y advirtiendo que procede de compilación secundaria; si tampoco figura allí, no inventes la Gaceta: márcala "verificar en G.O." y dilo en el informe.
3. Si el usuario te pasa el PDF de una Gaceta, léelo (suelen ser escaneos: renderiza la primera
   página a imagen) y toma de ahí el número y la fecha.
4. La etiqueta de vigencia del portal no es infalible: a veces está desactualizada. Si te consta
   que una ley fue sustituida, dilo aunque el portal no lo refleje.

Revisa especialmente las **leyes que el propio proyecto cita**: es muy común que las ordenanzas
remitan a leyes derogadas. Consulta la tabla de sustituciones en `references/marco-normativo.md`.

A medida que verificas, ve anotando en el `marco.json` del caso cada ley con su `fuente` real
(`AN`, `G.O.`, `Conocida` o `Verificar`), y en un `sustituciones.json` cada ley derogada o
denominación obsoleta nueva que encuentres citada en el proyecto. Al final (paso 8) eso alimenta
el marco de referencia del skill.

### Paso 4 — Calificar cada artículo

Antes de calificar artículo por artículo, recorre la lista de `references/problemas-frecuentes.md`.
Es una lista de los defectos que más se repiten en ordenanzas venezolanas, cada uno con su forma
de detectarlo y la observación tipo. Detectar primero los problemas transversales evita repetir
la misma observación 40 veces sin entender que es un solo problema.

Luego escribe el análisis en `analisis.json` con esta forma (una entrada por artículo, sin dejar
ninguno fuera):

```json
{
  "1": {"cal": "R", "norma": "CRBV art. 178; LOPPM (G.O. Ext. 6.015, 28/12/2010) art. 56",
        "obs": "Qué está mal y por qué, con la norma concreta.",
        "prop": "Redacción sugerida o acción concreta (vacío si el artículo es adecuado)."},
  "2": {"cal": "A", "norma": "...", "obs": "...", "prop": ""}
}
```

**Escala de calificación** (los códigos son los que leen los scripts):

| Código | Calificación | Cuándo |
|---|---|---|
| `A` | Adecuado | Conforme con la ley nacional; no requiere cambios de fondo. |
| `O` | Adecuado con observaciones | Conforme en el fondo, con errores de forma: remisiones internas erradas, erratas, duplicados, denominaciones desactualizadas o exceso de recaudos. |
| `R` | Requiere ajuste | Remite a leyes derogadas, usa unidades de medida no admitidas o regula de forma incompleta o imprecisa: debe modificarse antes de la sanción. |
| `C` | Contrario a ley nacional | Choca con la CRBV o con una ley nacional, o excede la competencia municipal o del órgano: debe suprimirse o reformularse. |
| `N` | Materia propia municipal | Materia técnica o local sin norma nacional específica de contraste (parámetros arquitectónicos, anchos de vía...). |

Criterios para calificar bien:
- **Reserva `C` para conflictos reales** con una norma superior o para la falta de competencia, y
  nombra la norma infringida. Una remisión a una ley derogada es `R` (se arregla cambiando la
  remisión), no `C`. Si todo es `C`, la comisión no sabe por dónde empezar.
- **La redacción sugerida debe poder copiarse** en el texto. "Revisar" no ayuda a nadie;
  "Sustituir 'Ley de Tránsito Terrestre' por 'Ley de Transporte Terrestre'" sí.
- **Si varios artículos tienen exactamente el mismo problema** (14 tasas en UT, 7 artículos de un
  título mal organizado), dales la misma entrada: el informe los agrupa solos.
- **Al calificar `A` o `N`**, la observación puede ser breve ("Conforme con la LOOU"), pero debe
  decir contra qué se contrastó.

**Ejemplo de referencia:** `ejemplo/analisis.json` y `ejemplo/informe.json` contienen el análisis
completo de una ordenanza real de 284 artículos (Arquitectura y Urbanismo de Guaicaipuro, 2018).
Míralos para calibrar el nivel de detalle, el tono de las observaciones y cómo se redactan las
propuestas. No copies sus conclusiones a otra ordenanza sin verificarlas.

Para un texto largo, trabaja por títulos y ve guardando `analisis.json`. Es más fácil escribirlo
como un script de Python que arma el diccionario y lo vuelca a JSON, con abreviaturas para las
leyes que se repiten, que a mano.

### Paso 5 — Redactar las partes narrativas del informe

Crea `informe.json` con lo que no sale de la matriz (ver el formato en
`references/formato-informe.md`):
- `metadatos`: municipio, estado, órgano solicitante, título de la ordenanza, fecha, lugar y la
  descripción del texto examinado (incluida la coincidencia con la vigente, si la hay).
- `observaciones_generales`: los problemas transversales (normalmente 4-7), cada uno con título y
  desarrollo. Es la sección más útil del informe: resume en una página lo que corrige decenas de
  artículos.
- `lagunas`: lo que la ley nacional exige o recomienda regular y el proyecto omite.
- `conclusiones` y `recomendaciones` (estas últimas en orden de prioridad).

Las conclusiones deben incluir las cifras de la calificación. El script las calcula y las ofrece
como `{A}`, `{O}`, `{R}`, `{C}`, `{N}`, `{total}` y `{lista_C}` para insertarlas en el texto.

### Paso 6 — Generar los entregables

```bash
python scripts/generar_matriz.py  --articulos articulos.json --analisis analisis.json \
       --marco <marco.json> --informe informe.json --salida "<carpeta>/Matriz_Adecuacion_<nombre>.xlsx"
python scripts/generar_informe.py --articulos articulos.json --analisis analisis.json \
       --marco <marco.json> --informe informe.json --salida "<carpeta>/Informe_Adecuacion_<nombre>.docx"
```

`marco.json` es la lista de leyes del marco normativo de este caso (ver formato en
`references/formato-informe.md`). Para armarla, copia de `scripts/marco_base.json` (campo
`leyes`) las que apliquen y agrega las nuevas que verificaste.

- **La matriz (Excel)** tiene cuatro hojas. "Matriz": un artículo por fila con título, síntesis,
  resaltado, norma de contraste, calificación (lista desplegable), observación, redacción
  sugerida y texto completo, con filtros y paneles inmovilizados. "Resumen": conteos con
  fórmulas que se recalculan si la comisión cambia una calificación. "Marco normativo" y
  "Leyenda".
- **El informe (Word)** sigue esta estructura: carátula; I. Objeto y alcance; II. Metodología;
  III. Marco normativo; IV. Observaciones generales; V. Análisis por título (solo los artículos
  `C`, `R` y `O` en tabla, y los demás listados al final de cada título); VI. Lagunas;
  VII. Conclusiones; VIII. Recomendaciones; Anexo.

Guarda los entregables en la carpeta del usuario, junto al proyecto, no en un directorio temporal.

### Paso 7 — Verificar antes de entregar

- Confirma que `analisis.json` cubre todos los artículos (el script avisa si falta alguno).
- Si hay Microsoft Office disponible (Windows), abre el Excel con COM, recalcula y comprueba que
  el resumen suma el total de artículos. Exporta el Word a PDF y mira un par de páginas
  renderizadas: tablas legibles y sin columnas desbordadas.
- En el mensaje final, da las cifras, los 3-4 hallazgos más graves, los artículos resaltados por
  la comisión, la lista de citas que quedan por verificar y lo que se agregó al marco de
  referencia (paso 8).

### Paso 8 — Actualizar el marco legal de referencia del skill (siempre)

Cada análisis verifica leyes en el portal de la AN o en Gacetas y descubre leyes derogadas que
las ordenanzas siguen citando. Si eso no se guarda, el próximo análisis repite el mismo trabajo y
puede volver a equivocarse en lo mismo. Por eso **ninguna tarea termina sin este paso**, aunque
el caso no haya aportado nada nuevo (en ese caso el script lo dice y no toca nada).

```bash
python scripts/actualizar_marco.py --caso <trabajo>/marco.json \
       [--sustituciones <trabajo>/sustituciones.json] --ordenanza "<nombre de la ordenanza>" --simular
```

1. Ejecútalo primero con `--simular` y revisa lo que va a cambiar: leyes nuevas, datos
   mejorados (un dato `AN`/`G.O.` reemplaza a uno `Verificar`/`Conocida`, nunca al revés) y
   sustituciones nuevas.
2. Si aparecen **CONFLICTOS** (el caso trae otra Gaceta para una ley ya verificada), el script no
   los aplica. Resuélvelos mirando la fuente primaria. Si el dato nuevo es el correcto, corrígelo
   en `scripts/marco_base.json` y ejecuta `--regenerar`.
3. Ejecútalo sin `--simular` para guardar. El script actualiza `scripts/marco_base.json` (la fuente
   única), regenera las tablas de `references/marco-normativo.md` y anota el cambio en el historial.
4. Si aprendiste un **problema nuevo** que se repite en ordenanzas (no una ley, sino un patrón de
   error), agrégalo también a `references/problemas-frecuentes.md`. Si la materia no estaba en
   `references/materias-y-leyes.md`, agrega su fila. Estos dos archivos se editan a mano.

Si la carpeta del skill es de solo lectura (por ejemplo, en claude.ai), guarda `marco_base.json`
y los `.md` modificados en la carpeta del usuario. Dile que reinstale el skill con esos archivos,
o empaquétalo de nuevo con la herramienta de creación de skills.

## Frontera con otras skills

- `derecho-admin-vzla`: consultas y dictámenes puntuales (un acto, un contrato, un recurso). Si
  durante el análisis surge una duda puntual de derecho administrativo, puedes razonarla aquí. Si
  el usuario pide un dictamen sobre otra cosa, esa es la skill indicada.
- Esta skill no redacta ordenanzas desde cero. Sí propone redacciones alternativas de artículos
  concretos.

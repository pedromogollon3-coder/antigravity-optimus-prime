# Estilo didáctico

## Voz
- Trato de **usted**, verbos en imperativo para las acciones ("Cargue", "Revise", "Elija de la lista").
- Frases cortas. Una idea por viñeta. Párrafos de 2–5 líneas.
- Explique el **porqué** de cada regla en media frase: "Fechas en orden cronológico: la herramienta busca el sueldo vigente a cada fecha y se confunde si están desordenadas." La gente obedece mejor una regla que entiende.
- Vocabulario del usuario, no del programador: "celda azul", "lista desplegable", "fórmula"; evite "rango con nombre", "VLOOKUP", "JSON" salvo que el público sea técnico. Si debe usar un término técnico, defínalo en el glosario.
- Cite la herramienta con exactitud: *Principal*, celda C9; `Parametros` (tal como se llama la hoja, aunque no lleve tilde).
- Sea honesto sobre límites: "no calcula ISLR", "las tasas desde 2012 debe cargarlas usted". La honestidad sobre lo que falta vale más que una promesa vaga.

## Recursos didácticos y cuándo usar cada uno

| Recurso | Uso | Método de la biblioteca |
|---|---|---|
| Tabla de entradas | Toda hoja con datos a llenar: Celda · Campo · Qué ingresar · Observaciones | `tabla(..., primera_negrita=True)` |
| Tabla de cálculo | Mostrar fórmula en palabras + ejemplo con cifras | `tabla(...)` |
| Bloque de fórmula | Cuentas paso a paso del ejemplo resuelto | `code("A = B / 30 = 206,67\n...")` |
| Caja CONSEJO (verde) | Atajos, buenas prácticas, ahorro de tiempo | `caja("consejo", ...)` |
| Caja ATENCIÓN (naranja) | Errores típicos, datos que hay que verificar, consecuencias | `caja("atencion", ...)` |
| Caja IMPORTANTE (azul) | Conceptos que cambian la interpretación del resultado | `caja("importante", ...)` |
| Caja BASE LEGAL / REFERENCIA (amarilla) | Norma o criterio técnico que respalda el cálculo | `caja("referencia", ..., etiqueta="REFERENCIA")` |
| Pasos numerados | Procedimientos con orden | `pasos([...])` |
| Viñetas | Opciones, casos, recomendaciones sin orden | `bullets([...])` |
| Captura | Toda hoja/pantalla que el usuario toca | `imagen(ruta, pie, maxw, maxh)` |
| Leyenda de colores | Convenciones visuales de la herramienta | `leyenda_colores([...])` |
| Lista de verificación | Cierre del documento | `checklist([...])` |

Dosifique las cajas: 1–3 por sección. Si todo es ATENCIÓN, nada lo es.

## Tablas
- Encabezados cortos; la primera columna en negrita cuando es el "nombre" de la fila.
- Anchos que sumen 17 cm (A4). Reparta más ancho a la columna de explicación.
- En celdas puede usar `<b>` e `<i>`; el resto se escapa automáticamente.
- Máximo ~15 filas antes de dividir en subsecciones (las tablas largas se parten bien entre páginas porque repiten el encabezado, pero cansan).

## Capturas
- Una por hoja/pantalla, con pie de figura que diga qué se ve y en qué estado ("con el ejemplo cargado").
- Tamaños orientativos: pantalla completa de una app `maxh=8.5` (caben dos por página); hoja de Excel vertical `maxw=14.5, maxh=14–16`; hoja ancha `maxw=17, maxh=8.5–10`; barra o encabezado recortado `maxh=1.6–2.2`; vista móvil `maxw=7, maxh=13`. Capturas más altas obligan a saltos de página con medias páginas en blanco.
- Ponga la captura que muestra un defecto o limitación junto a su caja ATENCIÓN (p. ej. "Zoom al 130 %: el borde izquierdo queda oculto").
- Si la captura no se lee (hoja gigantesca), muestre la parte superior con `--area` y explique el resto en tabla.

## Ejemplo resuelto
- Muestre la cuenta, no solo el resultado: `30 x 6/12 = 15 días x 206,67 = 3.100,00`.
- Use el formato numérico del usuario (en Venezuela/España: punto de miles y coma decimal).
- Explique de dónde sale cada número no obvio ("1.135 días = 55 + 870 + 210").
- Cierre con la tabla de totales idéntica a la que muestra la herramienta.

## Errores a evitar
- Describir funciones que la herramienta no tiene o celdas que no existen.
- Copiar fórmulas de Excel crudas (`=IFERROR(INDEX(...`) como explicación: tradúzcalas a palabras.
- Escribir sin tildes y "arreglarlo después" con reemplazos globales.
- Capturas con datos personales reales del usuario: use los datos de ejemplo o pregunte.
- Prometer validez legal o profesional; los resultados son de apoyo.

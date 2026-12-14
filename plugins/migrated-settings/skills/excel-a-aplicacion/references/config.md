# Configuración de la aplicación (`config.json`)

Todas las claves son opcionales. Los nombres de hoja deben ser exactamente los del libro: `construir.py` lo comprueba.

```json
{
  "titulo": "Instructivo Nº 4 · Formulación 2027",
  "subtitulo": "Texto bajo el título si no hay subtituloCelda",
  "sigla": "I4",
  "clave": "i4-2027",
  "archivoExcel": "Instructivo 4 (2027) - Libro con datos.xlsx",
  "captura": "BDD7EE",
  "subtituloCelda": ["0401", 4, 1],
  "inicio": { "hoja": "GUIA", "pasos": [6, 17] },
  "verificacion": { "ok": "CUADRA", "general": "TODO CUADRA" },
  "grupos": [
    { "nombre": "Datos del ente", "hojas": ["0401", "0402"] },
    { "nombre": "Captura", "hojas": ["CATEGORIAS", "DISTRIBUCION"] }
  ],
  "titulos": { "0401": "Identificación del ente" },
  "codigos": { "DISTRIBUCION": "DIST" }
}
```

| Clave | Para qué sirve |
|---|---|
| `titulo`, `subtitulo`, `sigla` | Barra superior, portada y pestaña del navegador. La sigla va en el cuadro del logo (2 a 4 letras). |
| `clave` | Identificador único. Separa los datos guardados de cada app en el navegador y se valida al abrir un .json. **No cambiarla** después de entregar la app: se perderían los datos guardados. |
| `archivoExcel` | Nombre del archivo exportado. Se le agrega la fecha y la hora. |
| `captura` | Solo como nota, para recordar qué `--captura` se usó al extraer. |
| `subtituloCelda` | `[hoja, fila, columna]` **empezando en 0**. Su valor (por ejemplo, el nombre del ente) aparece bajo el título y en la portada, y se actualiza al escribirlo. B5 es `[hoja, 4, 1]`. |
| `inicio.hoja` | La hoja guía. No aparece en el menú principal, sino como "Libro original" al final. |
| `inicio.pasos` | `[primera, última]` en filas **de Excel, empezando en 1**, con el orden de trabajo. Opcionalmente van las columnas (empezando en 0) de la etiqueta y del texto: `[6, 17, 1, 2]`, que es el valor por omisión de columnas B y C. Cada paso recibe botones a las hojas que nombra. |
| `verificacion.ok` | Texto que significa "está bien" (por omisión `CUADRA`). Es verificación toda fórmula que contenga ese texto entre comillas. Su descripción es el último texto de la fila a la izquierda y la diferencia es la celda de fórmula justo a la izquierda. |
| `verificacion.general` | Fórmula del resultado general (por omisión `TODO ` + ok). No se lista como verificación. |
| `grupos` | Secciones del menú, en orden. Si se omite, la app arma "Para escribir" y "Se calculan solas". Las hojas que no estén en ningún grupo salen en "Otras hojas". Las hojas ocultas no salen. |
| `titulos` | Nombre corto de cada hoja en el menú y en el encabezado. |
| `codigos` | Texto del cuadrito de código en el menú. Por omisión es el nombre de la hoja si tiene hasta 6 letras; si no, sus 4 primeras letras en mayúscula. |

## Cómo vincula las verificaciones con las hojas

La app busca en la descripción de cada verificación los nombres de hoja, sin distinguir acentos (por ejemplo "0409" o "DISTRIBUCIÓN"). Con eso pone los botones "Ir a", los globos rojos del menú y la etiqueta de cada hoja. Si las descripciones no nombran hojas, las verificaciones solo se ven en el inicio.

## Separadores de FIXED

`FIXED` (en español, DECIMAL) devuelve texto con los separadores del Excel donde se calculó. El motor usa `1.234,50`. Si el libro viene de un Excel en inglés, agrega `"separadores": ",."` al **plano** (no a la config) antes de comprobar y construir.

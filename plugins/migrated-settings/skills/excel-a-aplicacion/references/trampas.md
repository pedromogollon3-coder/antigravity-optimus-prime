# Trampas: diferencias entre HyperFormula y Excel

Cada vez que `comprobar.js` muestre diferencias, busca aquí primero. Cuando resuelvas una nueva, agrégala con el síntoma, la causa y el arreglo.

## Ya resueltas en `motor.js`

| Síntoma | Causa | Arreglo |
|---|---|---|
| Se cae al construir con "Value of the formula cell is not computed" | Un nombre definido que apunta a un rango (`LINEAS_0420` = `'0420'!$G$7:$G$628`) no registra la dependencia | Se sustituye el nombre por su referencia en el texto de cada fórmula (fuera de las comillas) |
| `#NAME? Named expression FALSE not recognized` | HyperFormula no acepta `TRUE`/`FALSE` sueltos | Se reemplazan por `TRUE()`/`FALSE()` |
| VLOOKUP/COUNTIF no encuentran códigos como `4.01.01.00.00`; "01" sale como 1 | HyperFormula convierte los textos con forma de número o fecha | Todo texto constante se carga con apóstrofo (`'01`), también al escribir desde la app |
| `#NAME?` en LOOKUP | HyperFormula no trae LOOKUP | Plugin LOOKUP vectorial: último valor ≤ clave. Cubre el truco `LOOKUP(2,1/(cond),rango)` |
| `#VALUE! Incorrect criterion` en `SUMPRODUCT(...COUNTIF(rango, OTRO_RANGO)...)` | COUNTIF con un rango como criterio no devuelve arreglo | Se reescribe a `COUNTIFVEC` (plugin), que devuelve un conteo por criterio con igualdad exacta |
| `#VALUE! Cell range not allowed` en SUMPRODUCT con comparaciones | Faltaba la aritmética de arreglos | `useArrayArithmetic: true` |
| `#NAME?` en N, FIXED, CONCAT, TEXTJOIN | No existen en HyperFormula 2.7 | Plugins en `PluginVarias`. FIXED usa separadores en español (ver config.md) |
| `#NAME?` con `_xlfn.IFS(` | Excel guarda así las funciones nuevas | Se quitan los prefijos `_xlfn.` y `_xlws.` |
| SUMIFS/COUNTIF con criterio `""` dan 0 o menos que Excel (I-21, hoja 2104 fila 69) | En Excel `""` cuenta las celdas en blanco **y** las fórmulas que devuelven `""`; HyperFormula solo las en blanco | Esas llamadas pasan a SUMIFSX/COUNTIFSX/SUMIFX/COUNTIFX (plugin con la regla de criterios de Excel). Solo cuando un criterio es literalmente `""`; si llega `""` desde una celda, revisar a mano |
| `comprobar.js` reporta miles de diferencias contra valores vacíos | openpyxl da None igual para "fórmula que da vacío" y "fórmula nunca calculada" | `extraer.py` lee el XML: las fórmulas sin `<v>` quedan sin `x` y no se comparan; se avisa cuántas son |
| Se cae con useColumnIndex | Error de HyperFormula con fórmulas de arreglo | No usar `useColumnIndex` |
| Fechas que salen como `2026-01-01T00:00:00` | openpyxl devuelve datetime | `extraer.py` las pasa a número de serie de Excel; la app las muestra dd/mm/aaaa |

## Funciones que HyperFormula 2.7 no trae (agregar si aparecen)

INDIRECT, XLOOKUP, UNIQUE, SORT, LET, AGGREGATE, RANK, entre otras. `analizar.py` las marca. Para agregar una:
1. En `motor.js`, añade un método a `PluginVarias` y su entrada en `implementedFunctions` (tipos de argumento: NUMBER, STRING, BOOLEAN, ANY, RANGE; `defaultValue`, `optionalArg`, `repeatLastArgs`). Si devuelve un arreglo, necesita `arraySizeMethod` (ver COUNTIFVEC).
2. Añádela a `AGREGADAS` en `analizar.py`.
3. Pruébala con un plano mínimo en Node y luego con `comprobar.js`.

INDIRECT con texto armado no se puede seguir como dependencia. Si el libro lo usa mucho, avisa al usuario: la app recalcularía mal al editar.

## Otras diferencias a vigilar

- **Redondeo:** el motor usa `precisionRounding: 15` y `smartRounding: false`. Las comparaciones de `comprobar.js` toleran 1e-6 relativo.
- **Mayúsculas en búsquedas:** se usa `caseSensitive: false`, como Excel, y `accentSensitive: true`.
- **Celdas vacías:** `evaluateNullToZero: true`. En Excel, `=A1` con A1 vacía da 0.
- **Comodines** (`*`, `?`) en SUMIFS/COUNTIF funcionan igual que en Excel.
- **Errores:** dos errores cuentan como iguales aunque el tipo sea distinto (Excel #N/A frente a #VALUE!). Si importa, revisarlo a mano.
- **Fórmulas matriciales de varias celdas** (CSE con `ref` de rango): `extraer.py` solo toma la esquina. Si aparecen diferencias en el resto del rango, hay que repartir la fórmula.
- **Nombres locales a una hoja** (que no sean Print_Area/Print_Titles): no se sustituyen. Pásalos a globales en el libro o agrega su sustitución en `motor.js`.
- **Carga lenta:** el piloto con 25.000 fórmulas tarda unos 20 s en armarse y menos de 1 s en recalcular cada edición. Mientras tanto la app muestra los valores guardados por Excel, en gris si los datos ya cambiaron. Lo más pesado suelen ser los COUNTIF/SUMIFS con comodín sobre catálogos de miles de filas.

## Excel por COM (verificación)

- Usa siempre `DispatchEx` (instancia propia) y `Visible = False`. Nunca te conectes al Excel abierto del usuario.
- En la PC de Pedro (octubre de 2026), `Workbooks.Open` se quedó detenido con libros grandes, incluso el original, mientras que uno pequeño abría en 8 s. Ejecuta en segundo plano con tiempo límite y abre con el cálculo en manual antes (ver `verificar_excel.py`). Si se detiene, cierra solo tus instancias y pídele al usuario que lo abra él.

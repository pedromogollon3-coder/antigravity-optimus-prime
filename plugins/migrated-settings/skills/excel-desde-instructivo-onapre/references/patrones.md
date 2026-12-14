# Patrones para formular formularios ONAPRE

Cada patrón dice qué problema resuelve y cómo está hecho en `assets/ejemplo_instructivo21/build_i21.py` (busca la sección indicada).

## Índice
1. Captura única y colores
2. Tabla de detalle (DISTRIBUCION)
3. Jerarquía de códigos sin referencias circulares
4. Formularios-matriz con filas o columnas que salen de un índice
5. Listas automáticas (inversión, transferencias)
6. Selectores para formularios "por sector/programa"
7. Formularios con varios años (real, estimado, presupuestado)
8. Conciliaciones y verificaciones
9. Cuentas económicas (ahorro-inversión-financiamiento)
10. Ejecución trimestral (si el instructivo es de ejecución)
11. Datos de ejemplo coherentes
12. Estados financieros proyectados (resultados, caja, balance, inversiones)
13. Varios años y trimestres en formulación (entes)
14. Clasificador completo y formularios que muestran sólo lo usado

---

## 1. Captura única y colores
- Azul (`cap()`): se escribe. Negro: fórmula. Gris oscuro (`NEGRO`): no aplica según el dibujo del formulario. Banda azul clara: subtotales.
- Los datos generales viven en una hoja (2100, 0401…) y se exponen como **nombres definidos** (ENTIDAD, CODMUN, MUNICIPIO, PERIODO). Cada hoja los usa en su encabezado con `encabezado()`.
- Si un dato aparece en dos formularios, se escribe en el que lo "origina" y el otro lo toma con fórmula. Si el instructivo exige que dos cosas capturadas por separado coincidan, se pone una conciliación (patrón 8).

## 2. Tabla de detalle del gasto (DISTRIBUCION)
Una fila = un crédito: `Sector | Programa | Sub-prog | Proyecto | Actividad u obra | Partida | Denominación (VLOOKUP al catálogo) | fuente1..fuenteN | Total | Receptor | Inversión S/N | Observaciones`, más columnas auxiliares:
- `Clave` = S|P|Sub|Proy|Act (para validar contra el índice y buscar el nombre de la obra).
- `¿Inversión?` (regla automática con posibilidad de forzarla con S/N) y `Nº` correlativo, para la lista de inversión.
- `¿Transf.?` (4.07 con receptor) y `Nº`, para la lista de transferencias.
- `Código económico`: búsqueda del prefijo más largo en la hoja CONVERSION (`LOOKUP(2,1/((rango<>"")*(LEFT(partida,LEN(rango))=rango)),econ)`). Funciona en cualquier Excel sin fórmulas matriciales.
- `Tipo de gasto` (CORRIENTE/CAPITAL según la partida).

Ventaja: el usuario agrega créditos agregando filas. Todos los resúmenes son `SUMIFS(columna, condiciones…)` (helper `sumifs()` de la biblioteca).

## 3. Jerarquía de códigos sin referencias circulares
Para un catálogo editable (2102 ingresos, CATALOGO de partidas):
- `RAÍZ` = el código sin los segmentos finales "00" (fórmula `F_RAIZ` de la biblioteca).
- `TIPO` = "T" (total) si algún otro código empieza por `RAÍZ&".*"`, y "D" (detalle) si no. **Hay que restar 1**, porque un código que termina en .00 se cuenta a sí mismo (`F_TIPO`).
- `CRITERIO` = `RAÍZ&".*"` si es total, o el código exacto si es detalle.
- El monto que se muestra se calcula con `SUMIFS` **desde otra columna o desde otra hoja**: la columna de captura (en 2102), la tabla DISTRIBUCION (en 2119-2121) o una columna auxiliar con sólo los valores de detalle (en 2127). Si un total suma un rango que lo incluye a él mismo, Excel lo marca como referencia circular aunque el criterio lo excluya.
- Cuando la jerarquía es fija y conocida (por ejemplo, las 507 líneas de la 2127), decide en Python qué filas son totales y escribe la fórmula adecuada en cada una.

## 4. Formularios-matriz con filas o columnas dinámicas
- Las filas copian el catálogo por posición (`='CATALOGO'!A6`). El código se parte en PART/GEN/ESP/SUB con LEFT/MID. Los valores son SUMIFS con el criterio de esa fila del catálogo.
- Columnas "Sector 01, 02, … hasta el 15" o "Programas del sector": en el índice de categorías, una columna auxiliar numera las filas que cumplen la condición (`=IF(condición,MAX(arriba)+1,"")`). El encabezado de la columna j es `INDEX(códigos, MATCH(j, numeración, 0))`. Sin fórmulas dinámicas: funciona en Excel 2010.
- Resúmenes por sector y programa (2104): la misma numeración, pero para filas de nivel S o P.

## 5. Listas automáticas (inversión, transferencias, etc.)
En DISTRIBUCION, una columna `Nº` = `IF(cumple, MAX($Nº$cabecera:Nº_fila_anterior)+1, "")`. En el formulario, una columna oculta `J = MATCH(k, Nº, 0)` y cada campo `INDEX(col, J)`. **Añade `&""` a los INDEX de texto**, porque una celda vacía devuelve 0. El total y la regla legal (por ejemplo, inversión ≥ 50 % de los ingresos, art. 231 LOPPM) van arriba o al pie.

## 6. Selectores
Para formularios que se presentan uno por sector o por programa (2115, 2120, 2121), usa celdas azules con el sector, el programa o el proyecto; el nombre aparece al lado (INDEX/MATCH con la clave). Todas las SUMIFS de la hoja usan esas celdas. Las numeraciones del índice que dependen del selector apuntan a esas celdas.

## 7. Formularios con varios años
Recursos humanos (2107/0403) y jubilados (2108/0404) piden año real, último estimado y presupuestado. Los tres bloques son captura. Las celdas que el dibujo marca en gris oscuro van como NEGRO (no capturables). Hay subtotales por rubro y total. El año presupuestado se concilia con las partidas que el instructivo lista en "Otras consideraciones" (patrón 8).

## 8. Conciliaciones y verificaciones
- **Conciliación al pie de un formulario**: concepto | partidas | según formulario | según partidas | diferencia.
- **Cuadro de verificaciones** en la hoja GUIA (`hoja_guia()` de la biblioteca): cada verificación es una fórmula de diferencia o de conteo, redondeada a 2 decimales, con estado CUADRA/REVISAR y un RESULTADO GENERAL. Verificaciones que nunca faltan:
  - total de ingresos = total de gastos, y lo mismo por cada fuente;
  - ningún monto escrito en filas de total;
  - partidas de DISTRIBUCION que existen en el CATÁLOGO;
  - categorías que existen en el índice;
  - partidas con conversión económica;
  - cada resumen = total de gastos;
  - conciliaciones de recursos humanos y de jubilados;
  - mínimos legales;
  - costo de metas = gasto del programa;
  - la cuenta económica cierra.

## 9. Cuenta ahorro-inversión-financiamiento
- Copia las líneas del PDF tal cual (código económico + denominación), sin duplicados. Las líneas sin código (resultados) se calculan:
  - **Ahorro** = corrientes − gastos corrientes.
  - **Resultado financiero** = ahorro + ingresos de capital − gastos de capital.
  - **Superávit** = MAX(0, resultado); **déficit** = MAX(0, −resultado).
- **Ingresos**: cada línea de detalle suma los montos de 2102 cuyo "código económico" coincide.
- **Gastos**: suma DISTRIBUCION por su código económico (hoja CONVERSION, tabla oficial editable, con cuenta corriente y cuenta de capital). Las líneas de detalle de la forma llevan su código en una columna oculta (nombre definido LINEAS_2127 / LINEAS_0420) para verificar que todo código usado existe.
- Verifica tres cosas: todo el ingreso llega, todo el gasto llega, y resultado + fuentes − aplicaciones = 0.
- Revisa los rótulos del PDF: en el Instructivo 21 de 2027, la línea 1.1.0 dice "INGRESOS CORRIENTES" pero su código abarca también 1.1.3 (capital).

## 10. Ejecución trimestral
Si el instructivo es de ejecución (compromiso, causado y pagado por trimestre):
- **Selector de trimestre** (nombre TRIMN; evite nombres iguales a funciones, como TRIM, que confunden al leer las fórmulas).
- **Captura por partida**: aprobado, modificaciones de cada trimestre, y compromiso/causado/pagado **sólo de ese trimestre**. Lo acumulado se calcula con `IF(TRIMN>=k,…)` y lo del trimestre con `CHOOSE`.
- **Reglas que hay que decir al usuario**: programado = aprobado/4; ejecutado = causado (en caja = pagado; en ingresos = recaudado).
- **Balance y caja**: el saldo inicial del trimestre = saldo final acumulado − movimiento del trimestre. El balance cierra si se capturan los saldos del año anterior y la incorporación del saldo de caja no se cuenta como ingreso de caja.

## 11. Datos de ejemplo coherentes
12. Estados financieros proyectados (resultados, caja, balance, inversiones)
13. Varios años y trimestres en formulación (entes)
- Fija primero el gasto: lista de créditos con montos redondos por fuente. Cuida que la inversión pase el mínimo legal.
- Los ingresos de cada fuente salen del gasto de esa fuente, repartidos con pesos entre los rubros; el último rubro absorbe el redondeo.
- Cargos, jubilados y metas se derivan de las sumas de partidas, para que las conciliaciones den cero.
- La identidad del ejemplo puede ser la del organismo del usuario. Usa marcadores ("(Nombre y apellido)") para las personas: no inventes nombres reales.

## 12. Estados financieros proyectados (resultados, caja, balance, inversiones)
Así está en `assets/ejemplo_instructivo4/build_i04.py`, formularios 0415 a 0418. El año real y el último estimado se capturan; el año presupuestado se calcula.
- **Estado de resultados (0416)**: las cuentas son contables (5.x ingresos, 6.x gastos), no presupuestarias.
  - Cada línea de detalle lleva 1 o 2 columnas azules **"origen"** con el prefijo del ramo o la partida que la alimenta (5.1.7.01 ← 3.05.01; 6.1.1 ← 4.01). Así el usuario puede corregir la asociación.
  - La depreciación sale de 0415.
  - Los descuentos (6.4.3.01) restan en ingresos.
  - Las líneas de inventario (1.1.3…) son informativas.
  - Verificación: ingresos y gastos corrientes del estado = recursos y egresos corrientes del presupuesto. Así se detecta una asociación faltante.
- **Caja (0417)**: el PDF lista a la vez una cuenta y algunas de sus hijas (4.05.00.00.00 y 4.05.02, 4.05.03…).
  - Cada fila suma su prefijo **menos las filas hijas que también aparecen**, para no contar dos veces.
  - Los rótulos de sección suman sus filas.
  - Saldo inicial: el del año real se escribe; el de cada período siguiente es el saldo final del anterior.
  - Verificaciones: todo el recurso y todo el egreso llegan a la caja, y el saldo de cada trimestre no es negativo.
- **Balance (0418)**:
  - **Totales por posición**, no por prefijo de código. Las cuentas "Menos: depreciación / provisión" (2.2.4.01.xx y 2.2.5.xx dentro del activo) restan y no convierten en total a la fila anterior. Las filas "Neto" son informativas.
  - **Saldo del trimestre** = último estimado + movimientos acumulados:
    - bancos = saldo final de caja;
    - activos fijos e intangibles = + inversión bruta de 0415 − ventas;
    - depreciación acumulada = + depreciación de 0415;
    - cuentas por cobrar = − 3.11.02 / 3.11.03;
    - cuentas por pagar = + 3.12 − 4.11;
    - transferencias de capital recibidas = + 3.05.02.xx;
    - resultado del ejercicio = acumulado de 0416;
    - resultados acumulados = anterior + resultado del año anterior;
    - capital = + 3.13 − 4.12.
  - Con eso el balance **cierra por construcción** mientras el presupuesto use esos conceptos. Si aparece otro (venta de activos, préstamos, transferencias de capital otorgadas), la verificación de cierre avisa.
  - Verificaciones adicionales: caja y bancos (real y estimado) = saldo final de caja; resultado del ejercicio = 0416; inversión acumulada (0415) = saldos de esas cuentas.
- **Inversiones (0415)**: cada cuenta de activo lleva una partida asociada (4.04.09 → 1.2.3.01.08…). Columnas: inversión bruta trimestral, venta, acumulada, depreciación y neta. Verificación: suma de la inversión bruta = 4.04 + 4.05.01.

## 13. Varios años y trimestres en formulación (entes)
- **Año real y último estimado por partida**: en el CATÁLOGO (dos columnas azules sólo en filas de detalle). Por ramo: en la captura de 0409.
- **Trimestres del gasto**: % por fila en DISTRIBUCION; en blanco = 25 %, y el IV trimestre es el resto. Los recursos se capturan directamente por trimestre.
- **Formularios por estructura (0410)**: dos selectores (tipo P/AC y código); en blanco, el consolidado. Criterio `IF(C7="","*",C7)`.
- **Conciliaciones de los tres años** (0403, 0404): contra CATALOGO (real y estimado) y DISTRIBUCION (presupuestado).

## 14. Clasificador completo y formularios que muestran sólo lo usado
- **CATALOGO** = las 1.334 partidas oficiales (código y denominación fijos, sin color), más ~40 filas azules al final para partidas nuevas.
  - Columnas de cálculo: TIPO, RAÍZ, CRITERIO (patrón 3); MONTO (SUMIFS de DISTRIBUCION con el criterio, así los totales suman sus hijas); y una **numeración por formulario**: `=IF(monto<>0,MAX(arriba)+1,"")`.
  - Si el formulario depende de un selector (2120 sector; 2121 sector, programa y proyecto; 0410 estructura), la numeración repite el SUMIFS con esas condiciones.
  - En el Instructivo 4 hay además año real y último estimado: azules sólo en las filas de detalle (gris en los totales). La columna USADA marca las filas con monto en cualquiera de los tres años.
- **Formulario**: fila k = `MATCH(k, numeración, 0)` en una columna oculta; código, denominación y criterio con INDEX. Como el catálogo está ordenado, cada total aparece antes que sus hijas.
  - Las filas sin partida no llevan bordes (formato condicional con borde sólo si la fila está usada).
  - Área de impresión: hasta la última fila que usa el ejemplo, más una nota para ampliarla. Las áreas de impresión dinámicas (DESREF/OFFSET) no funcionan en Excel en español.
- **RAMOS** = los 782 ramos oficiales. En 2102 / 0409 el usuario escribe sólo el código; la denominación es `VLOOKUP` a RAMOS, más una columna "detalle" opcional que se agrega entre paréntesis (sirve cuando el mismo ramo va en dos líneas con fuentes distintas).
  - Verificación: todo código de 2102 / 0409 existe en RAMOS, y todo código de DISTRIBUCION existe en CATALOGO.
- **Rendimiento**: con 1.334 filas y SUMIFS sobre 400 filas, Excel recalcula en segundos. Los rangos van fijos ($A$6:$A$1379), no a columnas completas.

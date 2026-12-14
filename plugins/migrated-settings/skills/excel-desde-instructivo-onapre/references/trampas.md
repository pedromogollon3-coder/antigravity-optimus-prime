# Trampas ya vividas (y su arreglo)

| Síntoma | Causa | Arreglo |
|---|---|---|
| Excel dice "Error en el método Open" y no abre el .xlsx | Texto de plantilla sin reemplazar dentro de una fórmula (`{DAT}!$C$21` quedó escrito porque la cadena no era f-string): la fórmula es inválida | Antes de guardar, `revisar_formulas(wb)` de la biblioteca. Si ya pasó: bisección (`verificar_excel.py --biseccion`) y luego una copia sin cada celda sospechosa |
| Nombre definido igual a una función (`TRIM`) | Excel lo acepta y abre el libro (comprobado), pero se confunde con la función al leer las fórmulas | Usar nombres que no sean funciones: TRIMN, PERIODO, ENTIDAD |
| Filas de detalle marcadas como "total" (T) | El código 3.01.03.10.00 tiene raíz 3.01.03.10 y el patrón "3.01.03.10.*" lo encuentra a él mismo | En el COUNTIF que decide el tipo, restar 1 cuando el código ≠ raíz |
| Un subtotal suma un rango que lo incluye a él mismo | Referencia circular aunque el criterio lo excluya | Sumar desde otra columna u otra hoja (patrón 3 de patrones.md) |
| Aparece 0 o " - 0" donde debería ir vacío | INDEX de una celda vacía devuelve 0 | Añadir `&""` a los INDEX de texto |
| `SUMIFS(…,B:B,"")` no suma las filas de sector | La columna B traía 0 (el mismo problema de INDEX) | Igual: `&""` |
| `CUADRA` con diferencia -0,00 en rojo | Ruido de coma flotante | Envolver la verificación en ROUND(…,2) |
| Totales ilegibles (rojo sobre azul oscuro) | Formato `[Red]` en filas de total con fondo oscuro | Formato sin rojo (`NUMT`) para filas de fondo oscuro (la biblioteca lo cambia sola) |
| "¡No está en el catálogo!" en DISTRIBUCION | Partida escrita con otro formato (401.01…, coma, punto final) | Validar el formato x.xx.xx.xx.xx; limpiar los códigos al importar plantillas viejas |
| Montos absurdos en el ejemplo tomado de un libro viejo | Celdas huérfanas o mezcla de bolívares antes y después de la reconversión (por ejemplo, 62 millones en una partida que no suma en ningún total) | Ignorar valores fuera de escala; usar sólo los montos que entran en los totales |
| Una sub-específica "00" queda como total | 4.01.01.18.00 y 4.01.01.18.02 son hermanas, no madre e hija | Al importar un libro viejo, decidir qué es total por la fórmula original (SUM o +F…), no sólo por el código |
| Columnas de inversión, transferencias o metas que no cuadran con el gasto | Montos no múltiplos de 1.000 redondeados al repartir | Usar montos redondos y que el último rubro absorba la diferencia |
| Una fila de texto largo se imprime cortada | Excel no ajusta el alto de filas con fórmula al abrir | `shrink_to_fit` o columnas más anchas; alto fijo en filas de captura de texto |
| El PDF trae páginas repetidas en un listado de códigos | Error de maquetación del PDF (la 2127 de 2027 repite un bloque) | Quitar duplicados por código conservando la primera aparición |
| Un formulario fuente del instructivo es imagen | La página del formulario tiene 1 imagen y casi nada de texto | Ver la imagen (`extraer_pdf.py` la guarda en PNG) y leer filas y columnas a mano |
| Dos números de forma iguales con contenido distinto | Instructivo ONAPRE de formulación frente a instructivo estadal de ejecución | Confirmar con el usuario antes de construir |
| En el balance, una cuenta de detalle aparece como total y su saldo no suma | La sigue su "Menos: depreciación/provisión" y el algoritmo de bloques la tomó como hija | Una fila es total sólo si tiene hijas que no son contrapartidas; las hijas deben empezar por su código |
| El balance no cierra por un monto igual a una depreciación | El PDF repite un código (2.2.5.01.01 para edificios y para expropiados) y el ejemplo o el movimiento se aplicó a las dos filas | Datos de ejemplo y movimientos sólo en la primera aparición de cada código |
| Caja (o una lista resumida) suma de más | El PDF lista una cuenta y también algunas de sus hijas | Cada fila = su prefijo menos sus filas hijas listadas |
| `'MergedCell' object attribute 'value' is read-only` | Un encabezado combinado ocupa una fila donde empiezan los datos | Contar bien las filas que usa cada bloque de encabezado (p. ej. `cab_fuentes` usa 5) |
| La partida asociada no se encuentra por el nombre | La primera palabra del rótulo trae una coma ("Conservación,") | Quitar la puntuación al usar palabras del rótulo como clave |
| Un subtotal de una lista de proyectos dice "(10) SUB TOT" | Rótulo en una columna estrecha | Combinar las celdas del rótulo |
| Un código económico de la tabla de conversión no existe en la cuenta del ente | La 0420 y la 2127 no tienen las mismas líneas, y ninguna trae todas las del clasificador | `conversion_oficial.py` sube cada cuenta a la línea de detalle de la forma y marca en rojo las que no tienen; la verificación de DISTRIBUCION avisa si se usan |
| Una denominación larga se ve truncada ("empresariales") | Texto ajustado (wrap) con alineación vertical abajo: Excel muestra el último renglón si la fila no es alta | En celdas calculadas usar `shrink_to_fit` y alineación vertical centrada, o alto de fila suficiente |
| El PDF exportado tiene páginas en blanco aunque el área de impresión está bien | `ExportAsFixedFormat` ignora el área si no se pasa `IgnorePrintAreas=False`; además, Excel no reconoce las áreas que escribe openpyxl | `verificar_excel.py` ya pasa ese argumento y vuelve a aplicar las áreas desde Excel antes de guardar |
| Área de impresión con DESREF/OFFSET | No se puede asignar por COM con Excel en español y no se respeta | Área fija hasta lo que usa el ejemplo y una nota para ampliarla |
| Nombres del clasificador mezclados con el renglón vecino | En el PDF la denominación de varios renglones a veces se centra o se baja respecto al código | `extraer_clasificador.py` usa la separación vertical (12,6 pt dentro de una denominación, 15 o más entre partidas). El índice del skill clasificador-presupuestario-vzla tiene algunos nombres desalineados (4.01.07.30-33, 4.01.07.72-73, 4.01.07.92): manda el JSON revisado |
| Un código supuesto de ingreso no existe o es otro concepto | Se adivinó la numeración (p. ej. "patente de industria y comercio = 3.01.02.05.03") | Buscar siempre en `assets/clasificador_2025.json`; la verificación de ramos lo detecta |
| Excel no deja reemplazar el libro final | El usuario lo tiene abierto (`~$…` en la carpeta) | Guardar los demás y pedirle que lo cierre; nunca forzar |
| Una partida aparece asignada a una cuenta económica que no le corresponde (p. ej. 4.03.18 IVA en servicios no personales) | En el PDF del clasificador económico la lista sigue a "4.03.00.00.00 Servicios No Personales **Excepto:**": son excepciones | Descartar las partidas que cuelgan de una línea con "Excepto" dentro de la misma cuenta (lo hace `conversion_oficial.py`) |
| La búsqueda del prefijo devuelve la cuenta general en vez de la específica | `LOOKUP(2,1/…)` devuelve la **última** fila que coincide, no la más larga | Ordenar CONVERSION de lo general a lo específico (orden numérico de la partida); las filas que agregue el usuario al final deben ser más específicas |
| `LOOKUP` de una celda vacía devuelve 0 | Columna C (cuenta de capital) vacía | Comparar `LEN(valor&"")>1` antes de usarla (ver `formula_cuenta`) |

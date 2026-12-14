# Criterios editoriales del guacho

El guacho no resume el informe: **prepara a una autoridad para una reunión concreta**.
Del mismo informe de 60 páginas salen guachos distintos si el ministro va a una rueda de
prensa, a una reunión con un gobernador que reclama o a rendir cuentas al Presidente.
Por eso la primera pregunta siempre es *¿para qué reunión es?*

## La prueba de los 30 segundos

El ministro lo lee en el carro o mientras saluda. En 30 segundos debe poder:
1. decir la idea central (franja `mensaje`);
2. citar 3–4 cifras sin equivocarse (`kpis`);
3. saber qué está mal y qué pedir (`alertas`);
4. no quedarse callado ante la pregunta incómoda (`preguntas`).

Todo lo que no sirve a una de esas cuatro cosas sobra.

## Orden de lectura (de arriba abajo)

1. Encabezado: de qué es la reunión, cuándo, con quién.
2. Mensaje central (BLUF: la conclusión primero).
3. Cifras clave.
4. Uno a tres gráficos que explican esas cifras.
5. Estado de obras/proyectos o hitos, si aplica.
6. Nudos críticos.
7. Mensajes para la intervención y preguntas probables.

La página 2 (si existe) lleva detalle: semáforo largo, cronograma, tabla, más preguntas.
La página 1 debe valer sola.

## Selección de cifras

- Prefiera cifras que **se dicen en voz alta**: «412 mil familias», no «411.873 familias».
  Redondee con criterio y deje la cifra exacta en la trazabilidad (campo `nota` o `ref`).
- Una cifra sin comparación no dice nada. Acompáñela de meta, año anterior o promedio
  (`variacion`, `nota`, `antes_despues`, línea de `meta`).
- Si el informe trae 40 indicadores, escoja los que responden al propósito de la reunión.
  Criterios: magnitud (impacto en población), novedad (lo que cambió), sensibilidad política
  (lo que preguntarán), y que el ministro pueda atribuirse o explicar.
- Unidades siempre visibles. Montos con moneda (Bs., US$). Porcentajes con su base.
- Fecha de corte en el pie. Un dato viejo dicho como actual hace quedar mal a la autoridad.

## Fidelidad (no negociable)

- Ninguna cifra que no esté en el informe. Si un % se calcula (p. ej. logrado/meta), la `ref`
  lo dice: `"ref":"calc. p. 6 / p. 8"`.
- Cada bloque con datos lleva `ref`. El script genera `_trazabilidad.md`; si quedan datos
  «SIN REFERENCIA», corríjalo antes de entregar.
- Verifique la aritmética: partes que deben sumar el total, % que cuadran con sus valores,
  variaciones bien calculadas. Si el informe se contradice, use el dato más reciente o el del
  cuadro oficial y avise al usuario de la discrepancia.
- `mensaje`, `puntos` y `preguntas` son redacción propia, pero cada afirmación de hecho dentro
  de ellos debe venir del informe. Las preguntas probables sí son una anticipación: dígale al
  usuario que son sugeridas para que las ajuste.
- No adjetive ni haga propaganda («histórico», «sin precedentes») salvo que el informe lo
  sostenga con datos. Al ministro le sirve más un dato sobrio que un adjetivo.

## Redacción

- Frases cortas, verbos activos, sin siglas sin explicar (salvo las que el ministro usa a diario).
- Títulos de bloque descriptivos: «Familias atendidas por estado (miles)», no «Gráfico 1».
- Mensajes para la intervención: escritos para decirse, en primera persona del plural si
  conviene («Hemos incorporado…»), ≤ 20 palabras.
- Nudos críticos: el problema en una línea + la acción concreta que el ministro puede pedir.

## Carga visual

El guacho es visual por diseño: **al menos el 60 % de la hoja debe ser gráfico, cifra o
color**, no texto corrido. Reglas prácticas:
- Página 1 con mínimo: `mensaje` + `kpis` + **dos** bloques gráficos (barras, dona, medidor,
  tendencia, antes_despues, semaforo, hitos o proceso).
- Si un dato puede ser gráfico, que sea gráfico. Una tabla solo si no hay otra forma.
- Un color de acento por gráfico (`destacar`) para guiar la mirada a lo importante.
- Íconos en las KPI ayudan a reconocer el tema de un vistazo; úselos.
- Rojo, ámbar y verde significan estado. No los use como adorno.

## Densidad

- 1 página es el estándar. 2 solo si el usuario lo pide o si la reunión trata varios temas.
- Si el script reporta escala < 0,86, la letra quedó pequeña: quite un bloque o recorte texto
  antes de bajar la calidad de lectura. Un guacho con letra de 7 pt no se lee en un carro.
- Si reporta escala máxima (espacio libre), aproveche con otro gráfico útil, no con relleno.

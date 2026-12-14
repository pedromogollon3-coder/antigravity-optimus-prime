---
name: guacho
description: Convierte cualquier informe (PDF, Word, PowerPoint, Excel o texto pegado) en un «guacho», la ayuda memoria ministerial de una hoja carta con gran carga visual (mensaje central, cifras con íconos, barras, dona, medidores, tendencias, semáforo de obras, cronograma, flujos, nudos críticos, mensajes para la intervención y preguntas probables) que la autoridad lee en 30 segundos antes de una reunión. Entrega PDF para imprimir, HTML, PNG y la trazabilidad de cada cifra. Usar SIEMPRE que el usuario pida un guacho (o huacho), ayuda memoria, tarjeta informativa, minuta ejecutiva, briefing, one-pager, ficha ejecutiva, pase presidencial o ministerial, «resumen visual para el ministro o el jefe» o «una hoja para la reunión», o quiera volver un informe largo una hoja con gráficos y cifras clave, aunque no diga «guacho». No usar para infografías de redes, presentaciones de varias láminas ni resúmenes en texto dentro del chat.
---

# Guacho

Un guacho es la ayuda memoria que se le entrega a una autoridad (ministro, viceministro,
presidente de ente) antes de una reunión: **una hoja carta, mayormente visual**, con la
idea central, las cifras que debe citar, el estado de lo que importa, los problemas que
debe conocer y lo que le pueden preguntar. En otros países se llama tarjeta informativa
(México), minuta (Chile), ayuda memoria (región andina), *briefing note* o *placemat*.

Esta skill toma un informe largo y produce ese guacho. El trabajo tiene dos mitades:
**decidir qué va** (criterio editorial, lo hace usted) y **dibujarlo** (lo hace el script,
siempre igual de bien). Separarlas es lo que permite que el resultado sea consistente y
muy visual sin que tenga que diseñar cada gráfico a mano.

## Recursos

- `scripts/extraer_texto.py` — vuelca PDF/DOCX/PPTX/XLSX a texto con marcas de página.
- `scripts/render_guacho.py` — convierte `guacho.json` en HTML + PDF + PNG + trazabilidad;
  ajusta la escala para llenar la hoja sin desbordar.
- `references/bloques.md` — **los 17 tipos de bloque visual y su JSON**, tabla de qué
  bloque usar según el dato, íconos y formatos numéricos. Léalo antes de escribir el JSON.
- `references/criterios-editoriales.md` — cómo escoger cifras, fidelidad, redacción,
  carga visual y densidad. Léalo antes de decidir el contenido.
- `assets/ejemplo_guacho.json` — guacho completo de referencia (una página, 11 bloques).

Requisitos: Python 3 con `playwright`, `pymupdf`, `pypdf`, `python-docx` (y `python-pptx` y
`openpyxl` si llegan esos formatos). Para el PDF usa el Chromium de Playwright o, si no está,
Edge o Chrome instalados.

## Flujo

### 1. Entender la reunión antes que el informe

El mismo informe produce guachos distintos según la reunión. Busque en el mensaje del usuario:
**para qué reunión es, con quién, cuándo, y qué quiere lograr la autoridad**. Si no lo dice,
no se detenga a interrogar: infiera lo razonable del informe (p. ej. «seguimiento de
gestión»), dígalo en una línea al entregar y ofrezca ajustarlo. Solo pregunte antes si el
informe trata temas tan distintos que no hay forma de saber cuál importa.

Datos del encabezado que no estén (fecha, lugar, participantes): omítalos, no los invente.

### 2. Leer el informe completo

```bash
python scripts/extraer_texto.py "<informe>" --salida "<trabajo>/informe.txt"
```

Lea el texto entero, no solo el resumen ejecutivo: las cifras más útiles suelen estar en
cuadros y anexos. Si el script avisa que el PDF es escaneado, lea esas páginas como imagen.
Si el usuario pegó el texto en el chat, trabaje con eso y use como referencia la sección o el
párrafo («§ 3.2»).

Mientras lee, anote en un borrador: cifras con su página, comparaciones disponibles (meta,
año anterior), series temporales, distribuciones, listas de obras con estado, fechas,
problemas y pendientes.

### 3. Decidir el contenido (criterio editorial)

Siga `references/criterios-editoriales.md`. En síntesis:
- **Una** idea central de ≤ 200 caracteres: la conclusión primero.
- **3–6 cifras** que se puedan decir en voz alta, cada una con su comparación.
- **2–4 gráficos** que expliquen esas cifras; escoja el bloque según el tipo de dato
  (tabla en `references/bloques.md` §4).
- Nudos críticos con la acción que la autoridad puede pedir.
- Mensajes para la intervención y preguntas probables con respuesta corta basada en datos.

La exigencia de carga visual es central para este usuario: la página 1 debe ser al menos
60 % gráficos, cifras y color. Si una sección está quedando en prosa, conviértala en
`kpis`, `antes_despues`, `avance`, `semaforo` o `proceso`.

### 4. Verificar las cifras antes de dibujarlas

Compruebe que las partes suman el total, que los % corresponden a sus valores y que las
variaciones están bien calculadas. Si el informe se contradice, escoja el dato del cuadro
oficial más reciente y anótelo para avisar al usuario. Ninguna cifra que no esté en el
informe; las calculadas llevan `"ref": "calc. p. X / p. Y"`.

### 5. Escribir `guacho.json`

Con la estructura de `references/bloques.md` (tome `assets/ejemplo_guacho.json` como
molde). Ponga `ref` en cada dato. Haga que los anchos de cada fila sumen 12.

### 6. Dibujar y revisar

```bash
python scripts/render_guacho.py "<trabajo>/guacho.json" --salida "<carpeta de entrega>" --nombre "guacho_<tema>"
```

El script imprime un informe JSON. Revíselo:
- `ERROR … no cabe` (código 2) → quite o acorte bloques, o pase detalle a una página 2.
- `escala < 0,86` → letra pequeña; recorte.
- `escala máxima` → sobra espacio; añada un gráfico útil o ensanche.
- avisos de cifras largas, demasiadas categorías, etc. → corrija el JSON.
- `datos_sin_referencia` > 0 → complete las `ref`.

Luego **mire el PNG** (`<nombre>_p1.png`) con Read. Busque: textos cortados o superpuestos,
barras ilegibles, filas con un bloque mucho más alto que su vecino (hueco grande),
cifras que no se entienden sin leer el informe. Corrija y vuelva a dibujar. Normalmente
bastan una o dos vueltas.

### 7. Entregar

Entregue el **PDF** (lo que se imprime) y mencione el HTML (se abre en cualquier navegador)
y la **trazabilidad** (`_trazabilidad.md`, para que el usuario verifique cada cifra contra el
informe antes de dárselo a su jefe). En el mensaje, breve:
- qué reunión supuso y qué priorizó;
- discrepancias del informe que encontró;
- que las preguntas probables son sugeridas y conviene ajustarlas;
- ofrezca cambiar tema de color (`azul`, `pizarra`, `vino`, `verde`), orientación o pasar a 2 páginas.

## Ajustes frecuentes

- **«Ponle el logo»**: `meta.logo` con la ruta del PNG/SVG.
- **«Más visual»**: cambie `texto`/`tabla` por gráficos; agregue íconos a las KPI; use
  `antes_despues` o `medidor` para cifras sueltas.
- **«Más corto»**: quite el bloque menos ligado al propósito de la reunión, no achique la letra.
- **«En horizontal»**: `meta.orientacion: "horizontal"`; reparta en filas de 4+4+4 o 6+6.
  La hoja apaisada tiene ~25 % menos alto: lo que llena una vertical queda denso; quite
  un bloque o pase preguntas y mensajes a la página 2.
- **Varios informes para una sola reunión**: un guacho, con `ref` que nombre el informe
  («Inf. Hidrocapital p. 4»).
- **Mismo informe, otra reunión**: rehaga desde el paso 1; cambian mensaje, cifras y preguntas.

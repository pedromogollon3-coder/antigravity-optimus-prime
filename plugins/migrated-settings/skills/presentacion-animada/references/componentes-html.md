# Componentes para `diapositivas.html` (reveal.js + JavaScript + HTML5)

`diapositivas.html` contiene **solo** los `<section>`, uno por diapositiva, en el mismo orden que el
PPTX. `scripts/ensamblar_html.py` los mete en `assets/base.html`, que ya trae el CSS y el
JavaScript de todo lo que sigue. El ejemplo completo, una presentación de 10 diapositivas, está en
`ejemplo/diapositivas.html`. Cópialo y adapta.

## Esqueleto

```html
<section class="deck" data-transition="slide">            <!-- slide | convex | zoom | fade | concave -->
  <header><div class="kicker">SECCIÓN</div><h2>Título de la diapositiva</h2></header>
  …contenido…
  <footer class="pie"><img data-logo alt="">Institución<span class="num">02</span></footer>
  <aside class="notes">Notas del orador copiadas del PPTX</aside>
</section>
```
- La portada es `<section class="portada"><div class="centro">…`. Lleva `.escudo` (logo con halo que pulsa),
  `h1`, `.sub`, `.pill` y `.firma`.
- El cierre es `<section class="cierre" data-fondo="cierre"><div class="centro">…`. El lienzo cambia a los
  colores `cierre_1/cierre_2` a pantalla completa. Lleva `.a`, `h2`, `img data-logo`, `.org` y `.fuentes`.
- El logo siempre va como `<img data-logo alt="…">`, sin `src`, porque el ensamblador lo pone una sola vez.

## Apariciones al clic (fragmentos)
Añade `class="fragment"` más un estilo: `subir`, `zoom` (con rebote), `izq`, `der`. Si no pones
estilo, aparece con desvanecer. `data-fragment-index="n"` agrupa varios en el mismo clic.

## Colores
Variables: `--acento`, `--alerta`, `--positivo`, `--peligro`, `--info`, `--texto`, `--tenue`.
- Clases de texto: `.acento`, `.alerta`, `.positivo`, `.peligro`, `.info` y `.tenue`.
- Clases de borde: `.b-acento`, `.b-peligro`…
- Clases de fondo: `.bg-acento`, `.bg-info`…

Asigna cada color del PPTX al papel que cumple: dorado → `acento`, rojo → `peligro`, etc.

## Dinamismo con JavaScript (se dispara al aparecer el fragmento)

| Atributo / clase | Qué hace |
|---|---|
| `<output data-count="1444389" data-pre="$ " data-post="" data-dec="0">` | cuenta desde 0 hasta la cifra (formato según `locale`). También sirve `<data>`. Escribe la cifra final dentro, como respaldo |
| `<svg class="barras fragment" data-grafico='{…}'>` | dibuja barras agrupadas que crecen escalonadas; los montos aparecen después. Al retroceder vuelven a 0 |
| `<meter … value="0" data-v="94357">` | el medidor se llena o vacía hasta `data-v` |
| `<span class="fragment" data-tachar="#id">` | en ese clic tacha y apaga, uno por uno, los `<li>` del elemento `#id` |
| `.flecha.fragment` con `<svg><path d="M4 15 H80 M68 5 L82 15 L68 25"/></svg>` | la flecha se dibuja (stroke-dashoffset) |
| `.mueve.fragment` con `<svg><line …/><polygon …/></svg>` | flecha punteada en movimiento continuo y que empuja |
| `.caida.fragment` (añade `.sube` para flecha hacia arriba) | recuadro de cifra con flecha que oscila |
| `.banner.fragment` | aviso que late 3 veces al aparecer |

`data-grafico` es JSON:

```json
{"categorias":["1 ene","31 mar"],
 "series":[{"nombre":"Alcaldía","color":"alerta","valores":[100.2,82.9]},
           {"nombre":"Protegido","color":"positivo","valores":[178.2,147.5]}],
 "prefijo":"$","sufijo":"k","decimales":1,"max":190}
```
`color` es un nombre de la paleta o un hex. `max` es opcional (por defecto, el mayor valor más un 8 %).
Pon la leyenda con `.leyenda` encima del gráfico. Hay dos opciones más:
- `"colores": ["info","info","info"]` dentro de una serie da color propio a cada barra; las que falten
  usan `color`. Sirve, por ejemplo, para pintar en azul los meses bajo un umbral y en naranja los que lo superan.
- `"lineas": [{"valor":1250,"color":"peligro","texto":"Proyecto: 1.250"}]` traza líneas de referencia después
  de las barras.

## Reutilizar imágenes del PPTX y las notas del orador
- `<img src="incrustar:inv/img/image-6-2.png">`: el ensamblador incrusta la imagen. `inventario.py` deja en
  `inv/img/` todas las imágenes del PPTX salvo el logo.
- **Gráficos que vienen como capas de imagen** (ejes, línea observada, proyección…): si el PPTX no trae los
  datos punto por punto, no los inventes. Superpón las capas con `class="abs fragment barrido"` y
  `style="--d:1.3s;left:…;top:…;width:…;height:…"` para que cada línea se dibuje de izquierda a derecha.
- **Posición exacta del original:** el lienzo de reveal (1280×720) equivale a 13,33×7,5 pulgadas, así que
  1 pulgada son 96 px. Con `.abs` y las coordenadas del inventario multiplicadas por 96 reproduces la
  diagramación de una diapositiva compleja, con los rótulos de los ejes en su sitio.
- Notas del orador: escribe `<aside class="notes" data-nota="N"></aside>` y añade
  `"inventario": "inv/inventario.json"` al config. El ensamblador copia las notas de la diapositiva N
  tal como están en el PPTX.

## Bloques de maquetación

| Bloque | Para |
|---|---|
| `.flujo` (definir `grid-template-columns` en línea: `1fr 110px 1fr …`) con `.card` y `.flecha` | cadena de cálculo A → B → C. `.card.destacada` para el resultado |
| `.rejilla` (columnas en línea) con `figure.card` que contiene `<time>`, `.det`, `<data>` y `<meter>` | serie de fechas o hitos. `.critica` marca el punto de quiebre |
| `.graf` = gráfico + `.card.caida` | gráfico con cifra de conclusión al lado |
| `.dos` = `.columnas` (dos `.col.fragment`, cada una con `<output>`, `.b` (altura en %) y `<span>`) + `.card.dif` | comparación de dos totales y su diferencia |
| `.par` con dos `article.card` y sus `ul` | dos columnas: fijo frente a recortable, antes frente a después |
| `.cadena` (columnas en línea) con `.card` y `.mueve` | proceso o dependencia entre actores |
| `.filas` con `.card.fila` (`.etq.bg-…` + `p`) | normas, criterios, requisitos |
| `ol.filas` con `li.card.prop` (`.num-c.bg-…` + texto) | propuestas o pasos numerados |
| `.lema`, `.remate`, `.nota`, `.llamado`, `.cierre-linea` | frases de remate centradas |

Elementos HTML5 que conviene usar: `section`, `header`, `footer`, `article`, `figure`, `ol`/`li`,
`output`, `data value`, `time datetime`, `meter`, `svg`, y el `canvas` de fondo que pone la plantilla.

Si una diapositiva necesita algo que no está aquí, escribe el HTML y pon el CSS extra en
`"css_extra"` del config.json. No edites `assets/base.html` para un caso puntual.

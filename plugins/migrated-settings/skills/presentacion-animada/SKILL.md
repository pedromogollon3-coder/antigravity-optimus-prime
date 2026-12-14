---
name: presentacion-animada
description: Toma una presentación de PowerPoint (.pptx) ya hecha y devuelve DOS entregables. El primero es una copia del .pptx, editable, con transiciones, apariciones al hacer clic y animaciones nativas: barras que crecen desde abajo, flechas que se dibujan y empujan, cifras que laten. El segundo es una versión web reveal.js de un solo archivo .html que funciona sin internet, con JavaScript y HTML5: contadores de cifras, gráficos SVG de barras que crecen, flechas en movimiento, medidores <meter>, fondo <canvas> y notas del orador. Ambos se verifican antes de entregar. Úsala SIEMPRE que el usuario adjunte o mencione un .pptx y pida animarlo, "darle dinamismo", "que las barras crezcan", "que las flechas se muevan", agregar transiciones o apariciones al clic, "ActionScript/JavaScript", "reveal.js", "versión web/HTML5 de la presentación" o "los dos entregables como la del Concejo", aunque no diga "skill". No la uses para crear una presentación desde cero sin .pptx de partida ni para editar el contenido o el diseño de las láminas (eso es la skill pptx).
---

# Presentación animada: PPTX animado + versión reveal.js

El usuario entrega un `.pptx` terminado y recibe, en la misma carpeta y sin tocar el original:

1. **`<nombre> - Presentacion ANIMADA.pptx`**: idéntico en contenido, todo editable, con transiciones y
   animaciones nativas que se pueden retocar en el Panel de animación.
2. **`<nombre> - reveal.js.html`**: la misma presentación como página web autónoma, donde la dinámica de
   barras y flechas la hace JavaScript.

Hay dos entregables porque PowerPoint no ejecuta JavaScript ni reveal.js. Lo que el usuario llama
"script" o "dinamismo" se logra en el PPTX con animaciones nativas y en la web con JavaScript.
Explícalo en una línea si el usuario pidió "JavaScript dentro del PowerPoint".

Rutas: `SKILL_DIR` es la carpeta de esta skill. Sus scripts están en `SKILL_DIR/scripts`.

## 0. Preparar

- Crea una carpeta de trabajo corta, por ejemplo `%USERPROFILE%\cc_ppt_trabajo\<nombre-corto>`, y copia
  allí el original como `orig.pptx`. En Windows, las rutas muy largas impiden ejecutar Python o LibreOffice
  desde dentro de ellas: usa rutas absolutas y no hagas `cd` a carpetas profundas.
- Los entregables finales se copian a la carpeta del `.pptx` original. El original nunca se sobrescribe.
- Si el usuario también pide **agregar una diapositiva** ("incluye un slide donde se especifique…"), haz
  eso primero con la skill **insertar-diapositiva** sobre la copia de trabajo, y usa su resultado como
  `orig.pptx` en todo lo que sigue. La versión web debe incluir también la lámina nueva.

## 1. Inventario y lectura

```bash
python SKILL_DIR/scripts/inventario.py orig.pptx inv
powershell -ExecutionPolicy Bypass -File SKILL_DIR/scripts/verificar_powerpoint.ps1 -Pptx orig.pptx -Salida orig_png
```
- `inventario.py` lista las formas de primer nivel de cada diapositiva con su **id** y un **rol sugerido**
  (barra, flecha, grupo:tarjeta, título, pie, imagen…). También guarda `inv/inventario.json`,
  `inv/paleta.json` y `inv/logo.png`.
- Mira los PNG del original (en una sola imagen con `magick montage`, si está ImageMagick) para entender
  qué cuenta cada diapositiva.
- Si una diapositiva es **una sola imagen** (casi sin formas nativas), no se puede animar por partes.
  Díselo al usuario y propón primero reconstruirla con formas nativas (skill pptx) antes de seguir.

## 2. Entregable 1: PPTX animado

1. Escribe `plan.json` siguiendo `references/efectos-pptx.md`. Ahí está el catálogo de efectos y las recetas.
   Usa `ejemplo/plan.json` como modelo. Lo que debe lograr el guion:
   - el encabezado entra solo; el contenido aparece en 2 a 5 clics, en el orden en que se cuenta la historia;
   - las **barras crecen** desde abajo una tras otra;
   - las **flechas se dibujan** hacia donde apuntan y, en los flujos, **empujan** en bucle;
   - las cifras clave y las frases de remate **laten**;
   - una transición distinta en cada diapositiva, sin repetir dos seguidas; la portada y el cierre se arman solos.
2. Aplica y verifica:
   ```bash
   python SKILL_DIR/scripts/animar_pptx.py orig.pptx plan.json animada.pptx
   python SKILL_DIR/scripts/verificar_pptx.py animada.pptx orig.pptx
   powershell -ExecutionPolicy Bypass -File SKILL_DIR/scripts/verificar_powerpoint.ps1 -Pptx animada.pptx -Salida anim_png
   ```
   - `verificar_pptx.py` falla si alguna diapositiva parece una imagen, no tiene transición o no tiene
     efectos, o si cambió algún texto. Corrige el plan, no el XML a mano.
   - Si está disponible la skill **pptx**, pasa también su `scripts/office/validate.py animada.pptx --original orig.pptx`.
   - El `.ps1` abre el archivo en PowerPoint real: si PowerPoint lo carga y cuenta los efectos, el archivo es
     válido. Revisa los PNG: deben verse igual que el original (las animaciones no cambian el estado final).

## 3. Entregable 2: versión reveal.js

1. Escribe `config.json` (modelo: `ejemplo/config.json`) con título, `locale` (es-VE por defecto), fuentes,
   colores tomados de `inv/paleta.json` y asignados por su papel (acento, alerta, positivo, peligro, info,
   fondos y cierre) y `"logo": "inv/logo.png"`.
2. Escribe `diapositivas.html` con un `<section>` por diapositiva, con los mismos textos, cifras y notas del
   orador. Usa los componentes de `references/componentes-html.md` y toma como modelo
   `ejemplo/diapositivas.html`. Cada barra del PPTX pasa a ser `data-grafico` o `.col`, cada flecha a `.flecha`
   o `.mueve`, cada cifra grande a `<output data-count>` y cada paso de animación a un `fragment`.
   Las cifras deben ser exactamente las del PPTX: el contador termina en `data-count`, así que revisa los decimales.
3. Ensambla:
   ```bash
   python SKILL_DIR/scripts/ensamblar_html.py config.json diapositivas.html presentacion.html
   ```
   El resultado incrusta reveal.js 5.1.0, el plugin de notas y el logo. No depende de internet.
4. Pruébalo en el navegador. El navegador integrado no abre `file://`, así que sírvelo con el servidor
   incluido, en segundo plano: `node SKILL_DIR/scripts/servir.js <carpeta de trabajo> <puerto>`. No uses
   `python -m http.server`: en Windows corta a veces la descarga de un HTML grande, y la página queda a medias
   sin que Reveal arranque. Navega directo a `http://localhost:<puerto>/presentacion.html` y:
   - espera a que `Reveal.isReady()` sea `true` antes de probar nada;
   - en cada diapositiva ejecuta `Reveal.slide(i, 0, 99)` (todos los fragmentos visibles), espera unos 5 s a que
     terminen las animaciones y toma una captura. Las capturas pueden ir un paso atrasadas: si muestran la
     diapositiva anterior o una transición a medias, repite antes de concluir que hay un error;
   - comprueba con JavaScript que cada `<output>`/`<data data-count>` terminó en la cifra del PPTX y que la consola
     no tiene errores;
   - busca texto cortado, cifras separadas de su unidad ("Bs" en una línea y el número en otra), elementos
     encimados, cifras en letra delgada y que el cierre ocupe toda la pantalla;
   - al terminar, detén el servidor.
5. **Datos que el PPTX no trae.** Si un gráfico del original es una imagen o unas formas sin rótulos, no inventes
   los valores. Puedes derivarlos de un modelo que la misma presentación cita (por ejemplo, una tasa diaria),
   solo después de comprobar que reproduce las cifras que sí aparecen en ella. Si no, reutiliza las capas de
   imagen del original con `barrido`. Di en la respuesta final de dónde salió cada valor.

## 4. Entregar

- Copia a la carpeta del original: `<nombre> - Presentacion ANIMADA.pptx` y `<nombre> - reveal.js.html`.
- Responde en español, en pocas líneas:
  - dónde quedó cada archivo (enlaces);
  - la tabla de `verificar_pptx.py`: formas nativas, imágenes, transición, efectos y clics por diapositiva;
  - qué se mueve en cada uno: barras, flechas, énfasis; en la web, contadores, medidores, canvas y la tecla S para notas;
  - qué no se probó. Por ejemplo, la exposición completa clic a clic en PowerPoint: recomienda ensayarla una vez.
- Borra la carpeta de trabajo solo si el usuario no la necesita. Contiene copias, no originales.

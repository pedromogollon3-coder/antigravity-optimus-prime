# Instructivos para artefactos y apps HTML

Un "artefacto" aquí es cualquier herramienta interactiva no-Excel: una página HTML publicada, un visor, una calculadora web, un dashboard, un formulario, una app React, un artefacto de claude.ai.

## Auditoría (Fase 1)
1. Obtenga el código: archivo local, o lectura del artefacto publicado con la herramienta de artefactos de la sesión (acción `read`). Léalo completo.
2. Liste:
   - **Pantallas / modos / pestañas** y cómo se llega a cada una.
   - **Controles**: campos (tipo, unidad, valor por defecto, mín./máx., obligatorio), botones (qué hacen exactamente, incluidos efectos secundarios como "avanza solo al siguiente"), selectores y sus opciones.
   - **Reglas ocultas** que el usuario sufrirá sin saberlo: filtros de formatos que ignoran archivos sin avisar, duplicados que se descartan, reordenamientos, atajos de teclado que secuestran teclas comunes (flechas), funciones desactivadas en ciertos modos.
   - **Cálculos**: funciones que transforman entradas en resultados, traducidas a palabras y fórmulas.
   - **Mensajes**: cada texto de error/aviso/estado vacío (cópielos literalmente para la tabla de mensajes).
   - **Persistencia**: ¿`localStorage` (solo este navegador), base compartida, exporta archivos, o **nada** (se pierde al recargar)? Va siempre en el instructivo.
   - **Dependencias externas**: librerías por CDN → requiere internet al abrir. Privacidad: ¿los datos salen del equipo?
   - **Responsive**: qué cambia en pantallas angostas (breakpoints en el CSS, p. ej. `@media (max-width: 900px)`).
3. Anote los **defectos** que encuentre (y confírmelos en las capturas): el instructivo da la solución alternativa y la respuesta final se los informa al usuario.

## Caso práctico en lugar de "ejemplo resuelto"
Si la herramienta no calcula (visor, organizador, formulario), el ejemplo resuelto se convierte en un **caso práctico**: un recorrido completo con datos de ejemplo y una tabla de lo que el usuario debe observar (p. ej. "Qué comparar | Panel A | Panel B | Resultado").
- **Genere archivos de muestra ficticios** coherentes con el dominio del usuario (PDF con reportlab, .docx con python-docx, .xlsx con openpyxl), con cifras cuadradas entre sí, e incluya uno defectuoso (PDF dañado, formato no admitido) para mostrar los mensajes de error.
- **Entréguelos junto al instructivo** en una carpeta «Práctica - <Herramienta>»: el usuario puede ensayar sin riesgo y verificar que obtiene lo mismo que el documento. Es uno de los recursos más valorados.
- Todas las cifras del caso deben salir de esos archivos (verifíquelas con `qa_pdf.py --cifras`).

## Capturas de estados (Fase 3)
`export_capturas.py app.html` solo sirve para el **estado inicial**: Chrome headless con `--screenshot` congela el reloj virtual y la app nunca termina de cargar datos (se queda en "Cargando…").

Para estados con datos use **un arnés de demostración + `capturas_html_estados.py`**:

1. Copie la app a la carpeta de trabajo (nunca modifique el original) y agregue antes de `</body>` un script que lea `location.hash`, cargue los archivos de muestra y llame a las funciones de la propia app para llegar a cada estado. Al terminar, ponga `document.title = 'LISTO'`:

```html
<script>
(async function () {
  const est = new URLSearchParams(location.hash.slice(1)).get('estado');
  if (!est) { document.title = 'LISTO'; return; }
  const espera = ms => new Promise(r => setTimeout(r, ms));
  // Cargar archivos de ejemplo como si el usuario los eligiera (fetch -> File)
  const nombres = ['01 Ejemplo.pdf', '02 Ejemplo.docx'];
  const fs = [];
  for (const n of nombres) {
    const b = await (await fetch('muestras/' + encodeURIComponent(n))).blob();
    fs.push(new File([b], n));
  }
  addFiles(fs);                       // función de la propia app
  await espera(1500);
  if (est === 'comparacion') { toggleCompareMode(); openInPanel('a', 0); openInPanel('b', 1); }
  await espera(2500);
  document.title = 'LISTO';
})();
</script>
```
   Para apps con formularios, el arnés puede rellenar campos (`el.value = ...; el.dispatchEvent(new Event('input'))`) y pulsar botones (`el.click()`).

2. Describa los estados en `estados.json` y ejecute:
```
python scripts/capturas_html_estados.py app_demo.html --estados estados.json --salida capturas
```
```json
[
  {"nombre": "vacio", "espera_ms": 1500},
  {"nombre": "con-datos", "hash": "#estado=con-datos", "esperar_titulo": "LISTO"},
  {"nombre": "comparacion", "hash": "#estado=comparacion", "esperar_titulo": "LISTO"},
  {"nombre": "movil", "hash": "#estado=comparacion", "esperar_titulo": "LISTO", "ancho": 420, "alto": 860},
  {"nombre": "barra", "hash": "#estado=con-datos", "esperar_titulo": "LISTO", "elemento": "#nav-bar"}
]
```
   El script sirve la carpeta por HTTP (fetch no funciona con `file://`), usa el Chrome/Edge instalado mediante Playwright (`pip install playwright`, sin descargar navegadores), acepta los diálogos `confirm()` y permite capturar un solo elemento (`"elemento"`) para barras de herramientas o encabezados.

3. Capture como mínimo: estado vacío, cada modo con datos, cada tipo de contenido, un error, la vista angosta/móvil y recortes de las barras de controles (para la tabla de controles).

### Trucos que funcionaron (instructivo de Expedientes, noviembre 2026)
- **Apps con servidor local** (un `.bat` que levanta Node/Python y abre el navegador): copie la carpeta completa del sistema a la carpeta de trabajo, ponga ahí solo los datos ficticios del caso práctico, arranque el servidor **de la copia** en otro puerto y pase la URL a `capturas_html_estados.py`. Así las capturas no muestran datos reales y las pruebas de error no estropean los archivos del usuario. Si un estado de error guarda cambios, ejecútelo al final y restaure el archivo de práctica después.
- **Use las funciones de la propia app en el campo `js`** (abrir, crear, validar, cambiar estado) en lugar de simular clics: es más estable. Con `"elemento": "#id-de-seccion"` se obtiene una captura por sección del formulario.
- **Globos numerados** sobre los controles: inyecte en `js` círculos naranjas con `position:fixed` en el `getBoundingClientRect()` de cada botón, y explique cada número en una tabla debajo de la captura.
- **Encabezados fijos** (`position: sticky`) tapan la parte de arriba de las capturas de elementos: póngalos en `static` dentro del `js` antes de capturar.
- **Paneles de texto largo** (resultados, consolas): captúrelos con una ventana más angosta (`--ancho 820`) para que el texto se parta en líneas cortas y salga legible en el PDF.
- **Rutas largas en pantalla** (carpetas temporales, nombre de usuario): reemplácelas en el DOM antes de capturar con `textContent.replace(/Archivo: .*?salida/, ...)`. Evite barras invertidas en el JS del JSON: se rompen al escapar; use `\` dentro de cadenas JS si las necesita.
- **Muestre el resultado final real**: convierta el documento generado (Word) a PDF con Word COM (`ExportAsFixedFormat(ruta, 17)`) y renderice con PyMuPDF las páginas clave para el capítulo "Reviso el resultado".
- **Archivos de práctica**: genere con reportlab los documentos de origen ficticios (cotizaciones, facturas…) con un pie "DOCUMENTO FICTICIO PARA PRÁCTICA", más el resultado ya resuelto para comparar y un LEAME con los pasos y las cifras que deben dar.
4. **Mire cada captura**: suelen revelar defectos visuales reales (contenido cortado con zoom, tablas anchas recortadas). Documente la solución alternativa con una caja ATENCIÓN junto a la captura que lo muestra.

## Estructura (Fase 4)
Use `estructura.md` con estos cambios:
- "Qué NO hace" es crucial: un "comparador" que no detecta diferencias, un visor que no guarda, formatos no admitidos.
- **La pantalla**: captura vacía + tabla Zona | Ubicación | Para qué sirve + tabla de botones del encabezado.
- **Una sección por modo o flujo**: captura + tabla **Control | Para qué sirve | Detalle** (use los iconos reales de los botones: ➖ ➕ ⟲ ✔ ⬅ ➡; la biblioteca los dibuja con una fuente de símbolos) + estados y mensajes.
- **Atajos de teclado** en tabla, con advertencia si secuestran teclas de uso común.
- **Mensajes y estados**: tabla Mensaje (literal) | Cuándo aparece | Qué hacer.
- **Dónde quedan sus datos** en lenguaje llano.
- **Uso en pantallas pequeñas** si hay diseño adaptable.
- Solución de problemas típica: no carga (sin internet/CDN), archivos que no aparecen (formato, duplicado), datos perdidos (recarga, otro navegador, ventana privada), contenido cortado, se ve distinto al original.

## Si el usuario prefiere la ayuda dentro de la app
Además del PDF, puede proponer una pestaña o panel "Ayuda" en el propio artefacto con un resumen (flujo en pasos + tabla de controles + problemas frecuentes), siempre que el usuario lo pida o acepte.

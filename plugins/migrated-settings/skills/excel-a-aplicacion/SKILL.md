---
name: excel-a-aplicacion
description: Convierte un libro de Excel con fórmulas en una aplicación web auténtica, de un solo archivo .html que funciona sin internet. Trae menú lateral con los formularios, celdas de captura editables, recálculo al instante con las mismas fórmulas del libro (motor HyperFormula comprobado celda por celda contra Excel), tablero de verificaciones CUADRA/REVISAR, guardado automático, impresión y exportación de vuelta al .xlsx original con los datos. Úsala SIEMPRE que el usuario quiera pasar una hoja o libro de Excel (plantilla, formulario, presupuesto, calculadora, libro de instructivo ONAPRE ya formulado) a una aplicación, programa, sistema, app, página o "algo con menús e interfaz", clonar el funcionamiento de un Excel, "que no tengan que usar Excel" o repetir lo del piloto del Instructivo 4, aunque no diga "skill", "HTML" ni "HyperFormula". No la uses para crear el Excel desde un PDF (eso es excel-desde-instructivo-onapre) ni para escribir el manual de uso (eso es instructivo-herramientas).
---

# Excel → aplicación

La aplicación reproduce el libro tal como es. Cada hoja es una pantalla con la misma disposición. Las celdas de captura se pueden escribir y todo lo demás lo calcula un motor que ejecuta **las mismas fórmulas de Excel**. No se reescribe la lógica a mano: se lee y se ejecuta. Por eso la regla de oro es que **el motor dé exactamente lo que da Excel** (0 diferencias en `comprobar.js`) antes de construir nada.

Piloto de referencia: Instructivo 4 ONAPRE 2027, con 28 hojas y 25.515 fórmulas, 0 diferencias. El usuario lo abrió en Excel y dio TODO CUADRA. Su configuración está en `assets/ejemplo_instructivo4/i4_config.json`. Segunda prueba: Instructivo 21, con 39.267 fórmulas, 0 diferencias y TODO CUADRA en Excel.

El usuario de referencia (Pedro) **no lee inglés**: todo lo que vea va en español y sin jerga. Avísale cuánto tarda cada paso largo y dale avances cortos.

## Requisitos

- Python con openpyxl, Node 18 o más nuevo y pywin32 solo para verificar en Excel.
- El motor viene incluido en `assets/hyperformula.full.min.js` (HyperFormula 2.7.1, licencia GPLv3). Sirve para uso propio o interno. Si la app se va a vender o distribuir como producto cerrado, avisa que hace falta la licencia comercial.
- **El libro debe estar guardado por Excel**, para que traiga los valores calculados. Si `analizar.py` avisa "fórmulas sin valor guardado", recalcúlalo con `scripts/recalcular_excel.py` o pídele al usuario que lo abra y lo guarde.

## Flujo

Trabaja en una carpeta `_app_<nombre>` junto al libro y deja ahí el plano, la configuración y la salida.

### 1. Analizar el libro
```
python -I scripts/analizar.py "Libro.xlsx" _app/config.json
```
Muestra las hojas, los colores candidatos a captura, las funciones (marca las que el motor no soporta), las palabras de verificación y los riesgos: macros, vínculos externos, gráficos, tablas dinámicas, fórmulas sin valor y nombres locales. También escribe una **configuración propuesta**.

- **Celdas de captura:** normalmente se reconocen por un color (en los libros de Pedro, azul `BDD7EE`) o porque están desbloqueadas en una hoja protegida. Si no hay un criterio claro, pregúntale al usuario cuáles se escriben.
- **Macros VBA:** la app no las ejecuta. Dile al usuario qué hacen y que habría que reprogramarlas aparte. No prometas que la app "hace lo mismo".
- **Funciones no soportadas:** lee `references/trampas.md`. Muchas se agregan al motor con un plugin pequeño, como se hizo con LOOKUP, N, FIXED, CONCAT y TEXTJOIN.

### 2. Ajustar la configuración (el criterio humano)
Lee `references/config.md`. Revisa la propuesta y deja:
- un **menú lógico**, en el orden en que se trabaja (Datos generales → Captura → Resultados → Tablas de referencia);
- **títulos cortos y claros** para cada hoja, una sigla y una clave única;
- la **hoja guía**, si existe, con las filas del orden de trabajo;
- la celda del **nombre de la entidad** para el subtítulo;
- las **palabras de verificación**, si el libro usa otras distintas de CUADRA.

En el piloto, la guía fue la hoja GUIA con los pasos en las filas 6 a 17. Si el libro no tiene guía, la app muestra en el inicio la lista de hojas y las verificaciones.

### 3. Extraer el plano
```
python -I scripts/extraer.py "Libro.xlsx" _app/plano.json --captura BDD7EE
python -I scripts/extraer.py "Libro en blanco.xlsx" _app/plano_blanco.json --captura BDD7EE   # si existe
```
Aplica tal cual los avisos del extractor: cero celdas de captura, fórmulas sin valor, nombres locales.

### 4. Comprobar el motor (obligatorio)
```
node scripts/comprobar.js _app/plano.json
```
La meta es **0 diferencias**. Si hay diferencias, el script muestra ejemplos por hoja y las funciones involucradas. Diagnostica con `references/trampas.md`, corrige `scripts/motor.js` (nunca el libro del usuario) y repite. Cada trampa nueva que resuelvas va a `references/trampas.md`. No sigas con diferencias sin explicarlas. Si alguna queda, dile al usuario cuál es y por qué.

### 5. Construir la aplicación
```
python -I scripts/construir.py --plano _app/plano.json --config _app/config.json --base "Libro en blanco.xlsx" --salida "Libro - Aplicación.html" [--blanco _app/plano_blanco.json]
```
`--base` es el .xlsx sobre el que se exporta. Usa el libro en blanco si existe; si no, el mismo libro, porque la exportación reescribe todas las celdas de captura. Deja la app junto al libro original.

### 6. Probarla en el navegador
El panel del navegador no abre bien rutas `file://` con acentos. Sírvela con un servidor local (`python -m http.server 8765 --bind 127.0.0.1 --directory <carpeta>`, por medio de `.claude/launch.json` y `preview_start`). Revisa:
1. Que el inicio cargue y que el estado pase de "Preparando cálculos…" a "Cálculos al día".
2. Que al cambiar un monto de captura se recalcule y aparezca "⚠ n por revisar" si corresponde. Después vuelve a cargar el ejemplo.
3. Las hojas más grandes: que abran en menos de 1 s, que los encabezados queden fijos y que los textos largos se vean.
4. La vista de celular (preset mobile): sin desborde horizontal de la página.
5. La exportación: `node scripts/probar_exportar.js _app/plano.json base.xlsx prueba.xlsx` debe reportar 0 fórmulas faltantes.

Al probar, borra el `localStorage` antes de recargar (`localStorage.clear()`): la app recupera los datos guardados y puede confundir la prueba.

### 7. Verificar en Excel
Abre el .xlsx exportado en Excel y confirma las verificaciones con `scripts/verificar_excel.py` (instancia propia de Excel; nunca toques el Excel abierto del usuario). **En la PC de Pedro, Excel por COM puede quedarse detenido al abrir libros grandes**: ejecútalo en segundo plano con un tiempo límite. Si se detiene, cierra solo las instancias que abriste tú (sin ventana con título y creadas en la sesión) y pídele al usuario que abra el archivo y te diga qué marca la verificación general.

### 8. Entregar
Dile al usuario, en español sencillo:
- dónde está la app y que se abre con doble clic, sin internet;
- qué tiene (menú, captura, avisos, exportar, imprimir, guardar copia);
- qué se comprobó: N fórmulas con 0 diferencias y el resultado de la verificación en Excel;
- los límites: carga inicial de unos segundos en libros grandes; los datos quedan guardados en ese navegador y para llevarlos a otro equipo se usa "Guardar copia de los datos"; las macros y gráficos no se incluyen.

Deja un `LEEME.md` en la carpeta `_app` con los comandos para reconstruirla.

## Qué hace la aplicación (para explicarlo)

- **Inicio:** portada, avance de las verificaciones, orden de trabajo con botones a cada hoja y la tabla de verificaciones con filtro y enlaces a las hojas que menciona cada una.
- **Hoja:** la misma cuadrícula de Excel (anchos, combinaciones, colores, formatos de número venezolanos 1.234,56, porcentajes y fechas dd/mm/aaaa). Tiene listas desplegables donde el libro tenía validación, búsqueda dentro de la hoja y encabezados fijos. Las filas vacías aparecen de una en una. Enter baja a la fila siguiente.
- **Barra superior:** estado del motor, cuántas verificaciones están por revisar y guardado automático. El menú Archivo trae exportar a Excel, imprimir, guardar o abrir una copia (.json), empezar en blanco y cargar el ejemplo.
- **Motor en segundo plano** (Web Worker): la pantalla no se congela mientras recalcula.

## Archivos

- `scripts/analizar.py`: diagnóstico y configuración propuesta.
- `scripts/extraer.py`: libro → plano JSON (colores del tema, fechas como número de serie, fórmulas matriciales, filas y columnas ocultas).
- `scripts/motor.js`: HyperFormula más los arreglos para que dé lo mismo que Excel.
- `scripts/comprobar.js`: compara el motor contra los valores de Excel.
- `scripts/exportar.js`: escribe los datos en el .xlsx base sin librerías (lee y escribe el ZIP).
- `scripts/probar_exportar.js`: prueba de la exportación sin abrir la app.
- `scripts/plantilla.html`: la interfaz.
- `scripts/construir.py`: arma el .html final.
- `scripts/recalcular_excel.py`: abre un libro en Excel, recalcula y lo guarda con valores.
- `scripts/verificar_excel.py`: lee las verificaciones en Excel.
- `references/config.md`: todas las opciones de la configuración.
- `references/trampas.md`: diferencias entre HyperFormula y Excel y cómo se resolvieron.
- `assets/ejemplo_instructivo4/i4_config.json`: configuración del piloto.

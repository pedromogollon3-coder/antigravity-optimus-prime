---
name: insertar-diapositiva
description: Agrega una diapositiva nueva a una presentación de PowerPoint (.pptx) que ya existe, con el mismo diseño del deck. Clona la lámina cuyo esquema mejor encaja con el contenido (flujo de cálculo, tarjetas, lista, gráfico), cambia los textos sin perder el formato, mide con las fuentes reales si cada texto cabe y reduce la letra o avisa si no, agrega las notas del orador, la ubica donde la pide la narrativa y corre los números de página escritos en el pie. Todo queda editable y verificado en PowerPoint. Úsala SIEMPRE que el usuario adjunte o mencione un .pptx y pida "incluir un slide/lámina/diapositiva donde se especifique…", "agrega una diapositiva con…", "inserta una lámina después de la 8", "añade una conclusión/propuesta/cifra al informe", aunque no diga "skill". Si además pide animarla o la versión reveal.js, usa esta primero y luego presentacion-animada. No la uses para crear un deck desde cero (skill pptx) ni para corregir el diseño de láminas existentes.
---

# Insertar una diapositiva nueva en un deck existente

El usuario tiene una presentación hecha y quiere una lámina más que hable el mismo idioma visual
que las otras. La forma más fiel de lograrlo es **clonar una diapositiva del propio deck** y cambiarle
los textos: hereda colores, fuentes, tarjetas, flechas, pie y logo sin redibujar nada.
`SKILL_DIR` es la carpeta de esta skill.

## 0. Preparar

- Copia el original a una carpeta de trabajo corta (por ejemplo `%USERPROFILE%\cc_ppt_trabajo\<nombre>`)
  como `orig.pptx`. El original nunca se sobrescribe: el script se niega a hacerlo.
- Mira el deck antes de decidir nada:
  ```bash
  python SKILL_DIR/scripts/insertar_diapositiva.py orig.pptx --listar
  powershell -ExecutionPolicy Bypass -File SKILL_DIR/scripts/renderizar.ps1 -Pptx orig.pptx -Salida orig_png
  ```
  Arma una sola imagen con los PNG (`magick montage … -tile 4x`) y lee las notas del orador. Sin entender
  la historia del deck no se puede ubicar bien la lámina nueva.

## 1. Decidir el contenido (lo más importante)

- **Verifica la aritmética** de lo que pide el usuario con Python antes de escribir nada. Ejemplo:
  8 % de 27.221.760.000 = 2.177.740.800; ÷ 12 = 181.478.400. Si no cuadra, díselo en vez de copiarlo.
- **Conéctala con lo que el deck ya dice.** Busca si la cifra nueva ya aparece de otra forma, por
  ejemplo un dozavo de "Bs 181,5 MM/mes" en otra lámina. Si coincide, menciónalo en la lámina o en las
  notas: así la diapositiva cierra el argumento en vez de traer un dato suelto.
- **Respeta las convenciones del deck**: cómo abrevia ("Bs 15.300 MM" frente a cifras completas),
  cuántos decimales usa, mayúsculas en las etiquetas, el rótulo de sección ("LA POSTURA").
  En las tarjetas pequeñas usa la cifra abreviada. La cifra completa va en un texto ancho o en las notas.
- **Origen de los datos.** Si una cifra no sale de este deck (viene de otro informe o del usuario), dilo
  en las notas y en tu respuesta. No la presentes como si el deck la hubiera calculado.
- **Ubicación:** donde la pide la narrativa. Por ejemplo, una propuesta concreta va antes de la lista de
  peticiones y después de los fundamentos. Si el usuario no dice dónde, decide tú y explícalo en una línea.

## 2. Elegir el modelo y escribir el spec

- Elige como **modelo** la diapositiva cuyo esquema se parece más al contenido nuevo. Una cadena
  A × B = C usa la lámina del flujo con flechas; varios puntos, la de lista numerada; dos cifras
  comparadas, la de columnas.
- `--listar N` muestra las formas del modelo con sus **ids**, también las que están dentro de grupos
  (con sangría), y cada corrida de texto con su tamaño y fuente.
- Escribe `spec.json` (el formato completo está en el encabezado del script):
  ```json
  {"modelo": 2, "despues_de": 8,
   "textos": {"3": "Título nuevo", "7": "Bs 27.222 MM",
              "21": ["El 8% de ", "Bs 27.221.760.000", " ya protegido…"]},
   "notas": "Explicación completa con las cifras exactas y su origen."}
  ```
  - Un texto plano reemplaza todas las corridas de esa forma con el formato de la primera. Una lista
    asigna una cadena por corrida y conserva las negritas y colores de cada una. Si el número de
    elementos no coincide, el script te muestra las corridas que hay.
  - Mantén los textos de largo parecido al original de cada caja. Cada forma que no cambies conserva
    el texto del modelo: revisa que no quede ninguno ajeno. Si sobra alguna, usa `"eliminar": [ids]`.
  - El número de página del pie **no** va en el spec: el script lo corre solo en todo el deck
    (solo toca números que coinciden con la posición anterior de su lámina).

## 3. Insertar y comprobar

```bash
python SKILL_DIR/scripts/insertar_diapositiva.py orig.pptx --spec spec.json -o con_nueva.pptx
```
- El script mide cada texto cambiado con la fuente real instalada. Si se parte, reduce la letra de esa
  caja hasta un 75 % y lo informa como "Ajuste". Si ni así cabe, da un **AVISO**: acorta el texto,
  abrevia la cifra o ensancha la caja con `{"texto": "...", "ancho": 2.3}` (pulgadas). No entregues
  con avisos pendientes.
- Al final imprime el orden del deck tal como lo verá PowerPoint. Confirma que la lámina nueva quedó
  donde querías.
- Valida y mira el resultado:
  ```bash
  python <skill pptx>/scripts/office/validate.py con_nueva.pptx --original orig.pptx   # si la skill pptx está disponible
  powershell -ExecutionPolicy Bypass -File SKILL_DIR/scripts/renderizar.ps1 -Pptx con_nueva.pptx -Salida nueva_png
  ```
  - Mira la lámina nueva a tamaño completo: textos partidos, cifras separadas de su unidad, tarjetas
    desbordadas, restos de texto del modelo.
  - Compara las demás con el original (`magick compare -metric RMSE`, emparejando las posiciones
    corridas). Solo debe cambiar el número de página.

## 4. Entregar

- Si el usuario solo pidió la lámina: copia `con_nueva.pptx` junto al original como
  `<nombre> - con diapositiva nueva.pptx`.
- Si también pidió animarla o la versión web: sigue con **presentacion-animada** usando `con_nueva.pptx`
  como `orig.pptx`. Su `plan.json` usa el **orden de presentación**: la lámina nueva es la posición donde
  la insertaste, aunque su archivo interno se llame `slide11.xml`. Para la lámina nueva sirve el mismo
  guion de animación que el del modelo, porque conserva sus ids.
- En la respuesta:
  - dónde quedó;
  - qué dice la lámina y por qué va en esa posición;
  - las cuentas verificadas y de dónde sale cada cifra;
  - qué ajustes de letra hizo el script;
  - qué no se probó.

## Detalles técnicos que ya resuelve el script

- Copia la parte y sus relaciones (sin las notas ni los comentarios del modelo), la registra en
  `[Content_Types].xml` y en la presentación en su posición, genera un `creationId` nuevo y actualiza
  `docProps/app.xml`.
- Las formas dentro de grupos se miden con la escala del grupo.
- Tras insertar, el número del archivo (`slideN.xml`) ya no coincide con la posición. En python-pptx,
  `slide.part.partname` puede devolver un nombre equivocado en estos casos: lee el XML con
  `slide.part.blob`, que sí corresponde a la lámina.
- Si el modelo tiene un gráfico nativo, la copia comparte sus datos. El script avisa; en ese caso conviene
  otro modelo o rehacer el gráfico.

---
name: red-semantica-a-diapositiva
description: Convierte un JSON de red semántica (nodos y relaciones de una categoría con sus subcategorías y citas, o una meta-red entre categorías) en una diapositiva de PowerPoint editable (.pptx) y/o en un diagrama de Lucid (Lucidchart). Úsala SIEMPRE que el usuario entregue o mencione un archivo red_*.json, un JSON con "red_semantica", "nodos" y "relaciones", una red de códigos/categorías (C1, C2... con subcategorías 1A, 1B... y citas in vivo, como las exportadas de ATLAS.ti) o entregue una IMAGEN (jpg/png/captura) de una red semántica o diagrama de códigos y quiera reconstruirla (se arma el JSON desde la imagen), y pida una diapositiva, lámina, diagrama, "pásalo a PowerPoint", "mándalo a Lucid" o "haz lo mismo con estas", aunque no diga "skill". Sirve para uno o varios JSON a la vez. No la uses para mapas conceptuales hechos desde cero sin JSON ni para otros tipos de diapositivas.
---

# Red semántica (JSON) → diapositiva editable / Lucid

El usuario (Pedro, investigación cualitativa de tesis doctoral) trae JSON de redes semánticas y quiere la lámina lista y **editable** (formas y texto nativos, nunca imágenes). Responde siempre en español.

## Formato de entrada

```json
{ "red_semantica": "C2 - Emergencia Dialógica",
  "nodos": [ {"id":"C2","label":"C2 · …","tipo":"categoria","nivel":"categoria_principal"},
             {"id":"2A","label":"2A · …","tipo":"categoria","nivel":"subcategoria"},
             {"id":"cita_01","label":"«…»","tipo":"cita_in_vivo | cita","nivel":"propiedad"} ],
  "relaciones": [ {"origen":"2A","destino":"C2","tipo":"es parte de"},
                  {"origen":"2B","destino":"2A","tipo":"es causa de | contradice"},
                  {"origen":"cita_01","destino":"2A","tipo":"es una propiedad de"} ] }
```

Dos modos, que el script detecta solo:
- **Subred**: una `categoria_principal` + subcategorías + citas.
- **Meta-red**: varias `categoria_principal` (cadena "es causa de" y un nodo al que todas "están asociadas con").

Los textos con "..." (p. ej. "Modelo comunicacional pr...") vienen cortados del origen: **déjalos tal cual**, no completes palabras.

## Si en vez de JSON llega una imagen (jpg/png/captura) de una red o diagrama

Primero hay que construir el JSON y luego seguir el flujo normal. Claude lee la imagen con `Read` (ve imágenes directamente).

1. **Transcribir los textos tal cual** aparecen (con tildes, «comillas» y los "..." de textos cortados). No corregir ni completar palabras.
2. **Clasificar cada nodo** por su aspecto y posición: el nodo central/más grande o de más arriba = `categoria_principal` (`tipo: categoria`); los que cuelgan de él = `subcategoria` (`tipo: categoria`); los de las hojas = `propiedad` (`tipo: cita_in_vivo` si llevan «comillas» o aspecto de cita textual, `cita` si son paráfrasis o frases cortas). Si hay varias categorías principales conectadas entre sí, es una meta-red.
3. **Ids**: `C1`..`C6` para principales, `1A`, `1B`... para subcategorías (número de la categoría + letra, tomados del rótulo si lo traen), `cita_01`... para citas.
4. **Relaciones**: cada subcategoría → principal = `es parte de`; cada cita → su subcategoría = `es una propiedad de`; entre subcategorías o categorías, lee la etiqueta de la flecha: `es causa de`, `contradice`, `está asociado con`. **Dirección**: `origen` es donde nace la flecha (la causa). Si la flecha no tiene etiqueta o el trazo es ambiguo, no inventes: deja la mejor lectura y dilo.
5. **Confirmar antes de generar**: muestra a Pedro una tabla breve (nodos por nivel y relaciones entre subcategorías) y marca lo dudoso (texto ilegible, flecha ambigua, nodo que no sabes si es cita o subcategoría). Pregunta solo por lo realmente dudoso; si todo es claro, sigue.
6. Guarda el JSON junto a la imagen (`red_<nombre>.json`, mismo formato de arriba) y continúa con el flujo.

Un diagrama que no sea una red semántica (organigrama, flujo de procesos) no encaja: dilo y ofrece otra herramienta.

## Si la red ya está como IMAGEN dentro de una presentación existente

Pasa en láminas de defensa hechas antes (por ejemplo, la tesis 4:3). Objetivo: reemplazar la foto por
formas nativas sin tocar el resto de la lámina, y poder animarla por partes.

1. Extrae la imagen (o léela del render) y transcribe el JSON como arriba. Si ya existe en `assets/ejemplos/`,
   cotéjalo con la lámina: si la lámina muestra el rótulo completo y el JSON lo trae cortado, manda la lámina.
2. Genera en **modo zona**, con el lienzo de la presentación y el hueco libre bajo el título:
   `node json_a_pptx.js red.json red.pptx opciones.json` con
   `{"lienzo":[10,7.5],"zona":[0.25,1.55,9.5,5.55],"sinTitulo":true,"fondoBlanco":true}`.
   Cada forma sale con nombre ("Red · sub 1A", "Red · cita 1A 2", "Red · relacion 1A-1B"…).
3. Trasplanta: `python scripts/trasplantar_red.py deck.pptx salida.pptx 14=red_C1.pptx 15=red_C2.pptx …`
   (número = posición de la lámina). Quita la imagen grande, conserva título, pie y fondo, y borra los medios
   que quedan sin uso.
4. Valida y revisa en PowerPoint. Para animar por partes, usa la skill presentacion-animada; el guion se arma
   con los nombres de forma (ejemplo: `presentacion-animada/ejemplo/tesis/gen_plan_redes.py`).

## Flujo

1. **PowerPoint** (una corrida por JSON):
   ```bash
   cd <carpeta del skill>/scripts
   node json_a_pptx.js "<ruta>/red_X.json" "<salida>/red_X.pptx"
   ```
   `pptxgenjs` ya está instalado en `scripts/node_modules`; si falta, `npm install pptxgenjs` ahí mismo.
2. **Validar**: `python <skill pptx>/scripts/office/validate.py archivo.pptx` y revisar el texto con `markitdown`.
3. **Revisión visual obligatoria en el PowerPoint real de Pedro** (no hay LibreOffice; el `soffice.py` del skill pptx falla en Windows). Abre con `Start-Process archivo.pptx`, trae la ventana con `open_application PowerPoint`, espera ~8 s a que cargue, captura y mira: títulos que se desborden, etiquetas cortadas, solapamientos. Cierra con clic en la lámina + `ctrl+w` **antes de regenerar** (un archivo abierto da EBUSY). No toques otras ventanas de Pedro que aparezcan.
4. **Entrega**: copia a `Descargas` (o donde indique) y envía con `SendUserFile`.
5. **Lucid** (solo si lo pide): `node json_a_lucid.js entrada.json spec.json`, lee `lucid://skills/diagram-specification` con `get_mcp_resource` (la herramienta lo exige), pasa el contenido de `spec.json` a `lucid_create_diagram_from_specification` con `product="lucidchart"` y `use_assisted_layout=true`, y exporta un PNG (`lucid_export_document_as_PNG`) para comprobar. Entrega los enlaces `edit_url`.

## Lógica de diseño (ya resuelta en los scripts; entenderla ayuda a ajustar)

- **Orden de columnas**: orden topológico de las relaciones entre subcategorías, de modo que la causa quede a la izquierda y la flecha "es causa de" apunte a la derecha. Por eso a veces sale 2C·2B·2A (si 2C→2B→2A) y otras 1A·1B·1C. No asumas orden alfabético.
- **Colores**: marino `1E2761` (categoría principal), azul hielo `B9CFF2` (subcategoría), rosa `F7E0E3` + cursiva (cita textual `cita_in_vivo`), gris `ECECEC` (`cita` parafraseada), carmesí `990011` para "contradice", dorado `C9A227` para el nodo de convergencia de la meta-red.
- La leyenda solo muestra los tipos que realmente aparecen (sin "contradice" si no hay).

## Trampas conocidas (por qué el código es como es)

Ver `references/trampas.md`. Resumen: etiquetas entre cajas necesitan hueco ≥0,5" (PPT) / ≥170 px (Lucid); en la meta-red no se rotulan las flechas; los títulos largos usan `shrinkText`; `soffice` no existe en este equipo.

## Si el JSON no encaja

Si trae más de 3 subcategorías, otro tipo de relación o niveles extra, el script no falla pero revisa el resultado visualmente; ajusta `json_a_pptx.js` (anchos de columna `colW/gap`) y **agrega la lección a `references/trampas.md`**. Ejemplos de entrada en `assets/ejemplos/`.

## Origen de los JSON

No está documentado cómo Pedro los genera (probablemente exportados/armados desde ATLAS.ti o con Claude). Si lo cuenta, anótalo aquí.

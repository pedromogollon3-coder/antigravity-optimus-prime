# Bloques del guacho — referencia del JSON

Contenido:
1. Estructura general y `meta`
2. Rejilla y anchos
3. Catálogo de bloques (17 tipos)
4. Qué bloque usar según el dato
5. Íconos disponibles
6. Formatos numéricos

---

## 1. Estructura general

```json
{
  "meta": { ... },
  "paginas": [ { "bloques": [ ... ] }, { "titulo": "Detalle y preguntas", "bloques": [ ... ] } ]
}
```

`meta` (todo opcional salvo `titulo`):

| Campo | Ejemplo | Nota |
|---|---|---|
| `institucion` | "Ministerio del Poder Popular para …" | va en versalitas arriba del título |
| `dependencia` | "Despacho del Ministro" | |
| `titulo` | "Plan de Abastecimiento · Región Capital" | ≤ 60 caracteres, es lo primero que se lee |
| `subtitulo` | "Reunión de seguimiento con alcaldías" | el propósito de la reunión |
| `fecha`, `hora`, `lugar` | "18/11/2026" | de la reunión, no del informe |
| `participantes` | ["Ministro", "Gobernación de Miranda"] | cargos o instituciones |
| `clasificacion` | "USO INTERNO" / "CONFIDENCIAL" | etiqueta oscura arriba a la derecha |
| `fuente` | "Informe de gestión III trim. 2026 (46 págs.)" | va al pie |
| `corte` | "Datos al 30/09/2026" | va al pie; obligatorio si hay cifras |
| `elaborado_por` | "Oficina de Seguimiento" | va al pie |
| `tema` | "azul" · "pizarra" · "vino" · "verde" | paleta; "pizarra" = Pizarra y salvia |
| `orientacion` | "vertical" (defecto) · "horizontal" | hoja carta |
| `logo` | "logo.png" | ruta relativa al JSON; opcional |

Cada página puede tener `titulo` (se muestra en el encabezado reducido de las páginas 2+).

## 2. Rejilla

La hoja es una rejilla de **12 columnas**. Cada bloque lleva `"ancho"` (1–12, defecto 12).
Los bloques se acomodan en filas de izquierda a derecha; procure que cada fila sume 12
(12 · 6+6 · 7+5 · 8+4 · 4+4+4) para que no queden huecos. Bloques de una misma fila
se estiran a la altura del más alto: empareje contenidos de peso parecido.

El script escala todo (72 %–125 %) para llenar la hoja. No hace falta calcular alturas.

Campos comunes a todos los bloques: `tipo`, `ancho`, `titulo`, `icono` (al lado del título),
`ref` (referencia en el informe, va a la trazabilidad), `sin_marco` (true = sin panel gris).

## 3. Catálogo

### `mensaje` — la idea central (BLUF)
Franja oscura de ancho completo. Uno por guacho, arriba.
```json
{"tipo":"mensaje","texto":"El plan va al **78 %**; Los Teques sigue en **rojo**.","etiqueta":"Mensaje central","ref":"p. 4"}
```
`**negritas**` salen en ámbar. ≤ 200 caracteres.

### `kpis` — tarjetas de cifras clave
```json
{"tipo":"kpis","titulo":"Cifras clave","columnas":4,"items":[
  {"valor":"412 mil","etiqueta":"familias incorporadas","icono":"personas",
   "variacion":"+18 % vs. 2025","tendencia":"sube","sentido":"bueno","estado":"verde",
   "nota":"meta anual: 530 mil","ref":"p. 6"}]}
```
- `valor` es texto ya formateado y corto (≤ 10 caracteres): "412 mil", "Bs. 1,9 mil M", "92 %".
- `tendencia`: sube | baja | igual → flecha ▲▼■. `sentido`: "malo" si subir es negativo
  (morosidad, homicidios, deuda), así la flecha sale roja.
- `estado` (verde | amarillo | rojo) colorea el borde superior y el ícono.
- 4 tarjetas por fila en ancho 12; 2 en ancho 6.

### `cifra_grande` — un solo número protagonista
```json
{"tipo":"cifra_grande","ancho":4,"valor":"1,2 M","etiqueta":"vacunas aplicadas","contexto":"récord histórico","icono":"salud","ref":"p. 3"}
```

### `barras` — comparar categorías o ranking
```json
{"tipo":"barras","ancho":7,"titulo":"Familias por estado (miles)","orientacion":"horizontal",
 "formato":"entero","destacar":"Miranda","meta":150,"meta_etiqueta":"Meta",
 "datos":[{"etiqueta":"Distrito Capital","valor":168,"ref":"p. 7"}]}
```
- `orientacion`: "horizontal" (defecto; etiquetas largas, rankings) o "vertical" (columnas; periodos, ≤ 8).
- Comparación meta vs. ejecutado (barras agrupadas):
  `"series":["Programado","Ejecutado"]` y en cada dato `"valores":[120, 95]`.
- `destacar`: etiqueta que sale en color de acento (la que el ministro debe mirar).
- `unidad`: texto pequeño bajo el gráfico ("millones de Bs."); `prefijo`: "Bs. ".
- Ordene de mayor a menor salvo que el orden sea temporal. ≤ 10 categorías.

### `dona` — composición de un todo (partes que suman 100 %)
```json
{"tipo":"dona","ancho":6,"titulo":"Inversión por componente","formato":"compacto_corto","prefijo":"Bs. ",
 "centro":{"valor":"1,9 mil M","etiqueta":"Bs. ejecutados"},
 "datos":[{"etiqueta":"Tuberías","valor":820000000,"ref":"p. 32"}]}
```
Valores en bruto; el script calcula los %. 2–6 partes.

### `avance` — barras de progreso logrado/meta
```json
{"tipo":"avance","ancho":6,"titulo":"Metas físicas","umbrales":[90,60],"items":[
  {"etiqueta":"Viviendas entregadas","logrado":8200,"meta":10000,"unidad":"viv.","icono":"vivienda","ref":"p. 9"},
  {"etiqueta":"Escuelas rehabilitadas","porcentaje":45,"ref":"p. 11"}]}
```
Color automático: ≥ 90 % verde, ≥ 60 % amarillo, menos rojo (cambie con `umbrales` o fije `estado`).

### `medidor` — velocímetro de % (1 a 3 por bloque)
```json
{"tipo":"medidor","ancho":5,"titulo":"Cumplimiento","items":[{"valor":78,"etiqueta":"Meta física","nota":"de 530 mil","ref":"p. 4"}]}
```

### `tendencia` — evolución en el tiempo
```json
{"tipo":"tendencia","ancho":6,"titulo":"Caudal (L/s)","formato":"entero","etiquetas":["Ene","Feb","Mar"],
 "series":[{"nombre":"Caudal","valores":[3220,3250,3310],"ref":"p. 9"}]}
```
Hasta 3 series (leyenda automática). Con 1 serie y ≤ 8 puntos se rotulan todos los valores.

### `antes_despues` — contraste entre dos momentos
```json
{"tipo":"antes_despues","titulo":"Resultados","etiquetas":["2025","2026"],"items":[
  {"etiqueta":"Horas de servicio diarias","antes":8,"despues":20,"unidad":"h","icono":"agua","ref":"p. 5"},
  {"etiqueta":"Reclamos","antes":1240,"despues":610,"sentido":"malo","ref":"p. 22"}]}
```
Calcula la variación % y la colorea (verde si mejora).

### `semaforo` — estado de proyectos u obras
```json
{"tipo":"semaforo","ancho":7,"titulo":"Obras prioritarias","items":[
  {"nombre":"Acueducto Tuy IV","estado":"verde","avance":92,"nota":"Entrega en diciembre","ref":"p. 15"}]}
```
`avance` opcional (pinta mini barra). Arriba sale el conteo «2 en orden · 1 crítico». ≤ 8 filas.

### `hitos` — línea de tiempo
```json
{"tipo":"hitos","titulo":"Cronograma","items":[
  {"fecha":"Mar 2026","texto":"Licitación","estado":"hecho"},
  {"fecha":"Nov 2026","texto":"Prueba de bombeo","estado":"en_curso"},
  {"fecha":"Feb 2027","texto":"Inauguración","estado":"pendiente"}]}
```
Horizontal si `ancho` ≥ 8 y ≤ 7 hitos; si no, vertical.

### `proceso` — flujo de pasos con flechas
```json
{"tipo":"proceso","titulo":"Cómo funciona el programa","pasos":[
  {"titulo":"Censo comunal","texto":"Consejos comunales registran familias","icono":"personas"},
  {"titulo":"Validación","icono":"check"}]}
```
3–6 pasos; textos de ≤ 8 palabras.

### `alertas` — nudos críticos
```json
{"tipo":"alertas","ancho":5,"items":[
  {"texto":"Los Teques recibe agua 2 días por semana.","nivel":"alto","accion":"Pedir fecha del repuesto","ref":"p. 17"}]}
```
`nivel`: alto | medio | bajo. Título por defecto «Nudos críticos». ≤ 4.

### `puntos` — mensajes para la intervención / líneas discursivas
```json
{"tipo":"puntos","titulo":"Mensajes para la intervención","estilo":"numerado","items":["Reconocer a **Miranda**…"]}
```
`estilo`: numerado | vinetas. Frases que el ministro pueda decir tal cual, ≤ 20 palabras.

### `preguntas` — preguntas probables con respuesta corta
```json
{"tipo":"preguntas","items":[{"p":"¿Cuándo se normaliza Los Teques?","r":"Al instalar el motor 2 (p. 17)."}]}
```
≤ 4 preguntas; respuestas de 1–2 líneas con dato del informe.

### `tabla` — último recurso
```json
{"tipo":"tabla","columnas":["Estado","Meta","Logro"],"filas":[["Miranda",150,142]],"total":["Total",530,412],"formato":"entero"}
```
Solo si los datos no admiten gráfico. ≤ 8 filas.

### `texto` — párrafo breve
Para contexto que no cabe en otro bloque. ≤ 60 palabras. Úselo poco: un guacho no es prosa.

## 4. Qué bloque usar

| El informe dice… | Bloque |
|---|---|
| Una cifra que resume todo | `mensaje` + `cifra_grande` o `kpis` |
| 3–6 cifras de impacto | `kpis` |
| Cifras por estado, municipio, ente, partida | `barras` horizontal (ranking) |
| Programado vs. ejecutado por rubro | `barras` con `series` |
| Distribución de un presupuesto o población | `dona` |
| % de cumplimiento de metas | `medidor` (1–3 metas) o `avance` (4–8) |
| Serie mensual o anual | `tendencia` (≥ 5 puntos) o `barras` vertical (≤ 4) |
| Situación antes y después de la gestión | `antes_despues` |
| Cartera de obras o proyectos con estatus | `semaforo` |
| Fechas clave, cronograma | `hitos` |
| Procedimiento, cadena de valor, ruta | `proceso` |
| Problemas, riesgos, pendientes | `alertas` |
| Lo que el ministro debe decir | `puntos` |
| Lo que le pueden preguntar | `preguntas` |

## 5. Íconos

personas · gente_mano · dinero · edificio · obra · agua · vivienda · salud · educacion ·
energia · petroleo · alimento · agro · transporte · vialidad · industria · tecnologia ·
comunicacion · seguridad · ambiente · alerta · check · calendario · reloj · grafico ·
documento · ubicacion · meta

Un nombre que no esté en la lista se ignora sin error.

## 6. Formatos numéricos (`formato`)

| formato | 1234567.8 se ve como |
|---|---|
| `auto` (defecto) | 1,2 millones (≥ 1 M), entero si es entero, si no 1 decimal |
| `entero` | 1.234.568 |
| `decimal` / `moneda` | 1.234.567,80 |
| `porcentaje` | el valor ya es %: 78 → «78 %» |
| `compacto` | 1,2 millones · 350 mil · 1,9 mil millones |
| `compacto_corto` | 1,2 M · 350 mil · 1,9 mil M (para gráficos) |

`decimales` fija los decimales; `prefijo` ("Bs. ", "US$ ") y `unidad` se añaden.

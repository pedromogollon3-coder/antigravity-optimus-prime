# Formatos de los archivos de trabajo

Los tres scripts leen archivos JSON en UTF-8. Este documento describe cada uno.

## articulos.json (lo produce `extraer_articulos.py`)

```json
{
  "fuente": "Ordenanza ... .docx",
  "preambulo": "texto anterior al art. 1 (exposición de motivos, encabezados)",
  "articulos": [
    {"num": 1, "titulo": "TÍTULO I – Disposiciones fundamentales", "texto": "Esta Ordenanza ...",
     "resaltado": false, "cambios": false, "similitud_vigente": null}
  ],
  "diagnostico": {"faltantes": [], "duplicados": [], "resaltados": [131], "con_cambios": []}
}
```

Puedes corregir a mano el JSON si la extracción se equivocó (artículos pegados, títulos mal
asignados). Los scripts posteriores solo leen `num`, `titulo`, `texto` y `resaltado`.

## analisis.json (lo escribes tú)

Diccionario cuya clave es el número de artículo (como texto):

```json
{
  "138": {
    "cal": "C",
    "norma": "COT (G.O. Ext. 6.507, 29/01/2020) art. 3; LOCAPTEM; Ley de Transporte Terrestre",
    "obs": "Qué está mal y por qué.",
    "prop": "Redacción sugerida o acción concreta."
  }
}
```

`cal` ∈ {A, O, R, C, N}. Los artículos con entradas idénticas se agrupan en una sola fila del
informe.

## marco.json (lista de leyes del caso)

Lista de objetos. `scripts/marco_base.json` trae la lista verificada; cópiala y ajústala al caso.

```json
[
  {"materia": "Urbanismo", "instrumento": "Ley Orgánica de Ordenación Urbanística (LOOU)",
   "gaceta": "33.868, 16/12/1987", "fuente": "AN", "observacion": "Ley central de contraste."}
]
```

`fuente` ∈ {`AN`, `G.O.`, `Conocida`, `Verificar`}. Usa el valor real: `actualizar_marco.py`
solo deja que un dato `AN`/`G.O.` reemplace a uno menos verificado.

## sustituciones.json (opcional; leyes derogadas encontradas en el caso)

```json
[
  {"cita": "Ley Orgánica de Régimen Municipal (1989)", "situacion": "Derogada por la LOPPM",
   "sustituta": "LOPPM (G.O. Ext. 6.015, 28/12/2010)"}
]
```

## marco_base.json (marco acumulado del skill; lo mantiene actualizar_marco.py)

`{"actualizado": "AAAA-MM-DD", "leyes": [ ...como marco.json, más "verificado": "AAAA-MM" ],
"sustituciones": [ ... ], "historial": [ {"fecha", "ordenanza", "cambios"} ]}`. Los scripts de
generación aceptan este archivo directamente como `--marco` (usan el campo `leyes`).

## informe.json (partes narrativas del informe)

```json
{
  "metadatos": {
    "republica": "REPÚBLICA BOLIVARIANA DE VENEZUELA",
    "estado": "ESTADO BOLIVARIANO DE MIRANDA",
    "organo": "CONCEJO MUNICIPAL DEL MUNICIPIO BOLIVARIANO DE GUAICAIPURO",
    "dependencia": "Comisión Legislativa",
    "titulo_ordenanza": "Proyecto de Reforma de la Ordenanza sobre ...",
    "nombre_corto": "Ordenanza de Arquitectura y Urbanismo",
    "lugar_fecha": "Los Teques, noviembre de 2026",
    "texto_examinado": "Párrafo que describe el texto examinado: archivo, n° de artículos y títulos, coincidencia con la vigente, resaltados.",
    "objeto_extra": "Párrafo opcional con precisiones del alcance."
  },
  "observaciones_generales": [
    {"titulo": "El proyecto se apoya en una ley derogada.", "texto": "Desarrollo..."}
  ],
  "lagunas": [
    {"titulo": "Accesibilidad universal.", "texto": "..."}
  ],
  "conclusiones": [
    "De los {total} artículos, {A} son adecuados ... {C} son contrarios ...",
    "Los artículos contrarios a ley nacional ({lista_C}) no deberían aprobarse en su redacción actual ..."
  ],
  "recomendaciones": ["Primera en prioridad", "Segunda"]
}
```

Marcadores disponibles en `conclusiones` y `recomendaciones`: `{total}`, `{A}`, `{O}`, `{R}`,
`{C}`, `{N}`, `{pA}`, `{pO}`, `{pR}`, `{pC}`, `{pN}` (porcentajes enteros), `{lista_C}`,
`{lista_R}` y `{lista_resaltados}`.

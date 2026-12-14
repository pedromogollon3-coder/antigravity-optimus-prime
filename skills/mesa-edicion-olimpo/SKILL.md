---
name: mesa-edicion-olimpo
description: >-
  Mesa de edición y pulido de español culto de nivel editorial (quinto pilar del Plan Olimpo).
  Aplica un protocolo de 4 filtros en doble pasada (radiografía anti-IA vía humanizer, cirugía
  gramatical de español culto, blindaje conceptual/normativo y autocrítica en voz alta) para
  textos académicos/tesis, jurídicos/legislativos, técnicos/presupuestarios y literarios/ensayísticos.
  Activar cuando el usuario pida pulir, corregir estilo, humanizar, elevar el nivel de redacción
  o aplicar la mesa de edición a cualquier texto o entregable final del Plan Olimpo.
---

# Mesa de Edición Olimpo — Español Culto de Nivel Editorial

## 1. Principio rector
**Separar siempre la generación del texto de su edición final.** Un editor disciplinado en segunda pasada supera sistemáticamente a cualquier redactor en primera pasada. Nunca se altera el pensamiento, las cifras ni las citas verificadas del autor: se eliminan los vicios mecánicos de IA, se depura la gramática española y se afina el ritmo de la prosa.

## 2. Protocolo obligatorio de 4 filtros (en orden estricto)

### Filtro 1 — Radiografía de patrones mecánicos de IA (apoyado en `humanizer`)
Antes de reescribir, leer `humanizer/SKILL.md` (si está disponible) y marcar en el texto completo:
- **Contrastes artificiales repetidos (*«no X, sino Y»*, *«no solo X, sino ante todo Y»*, *«no son X: son Y»*):** eliminar los que solo añaden énfasis retórico; conservar únicamente contrastes que corrijan una postura real del lector o aporten dos informaciones distintas, sin repetir el molde en párrafos consecutivos.
- **Aperturas escenificadas y preguntas retóricas con respuesta inmediata** (*«¿Puede afirmarse…? El autor advertiría que no:»*).
- **Cierres lapidarios o moralizantes** al final de párrafos o secciones.
- **Tríadas forzadas, abuso de guiones largos (`—`), etiquetas en negrita decorativas** y palabras infladas de relleno (*crucial, fundamental, robusto, integral, cristalizó, cabe destacar, sin precedentes*).

### Filtro 2 — Cirugía gramatical y léxica del español culto
Revisar línea por línea:
- **Régimen preposicional exacto:** p. ej. *«posee o **del que** carece»* (no *«que poseen o carecen»*), *«consiste **en**»*, *«acorde **con**»*, *«con base **en**»*.
- **Concordancia y coherencia de tiempos verbales:** evitar saltos injustificados entre pretérito y presente (*exigió… habitaron*, no *exigió… habitan*) y condicionales innecesarios frente a hechos o textos ya publicados (*advirtió*, no *advertiría*).
- **Pleonasmo y repetición léxica:** eliminar redundancias (*tránsito recorrido*, *subir arriba*) y ecos de la misma raíz verbal en párrafos contiguos (*atravesaron / atraviesan / atravesados*).
- **Economía verbal:** preferir verbos precisos y activos frente a rodeos pasivos (*«disponerse a escuchar la voz de»* → *«escuchar a»*; *«se vio interpelado por»* → *«enfrentó»*).

### Filtro 3 — Blindaje de contenido (intocables)
Antes de editar, listar mentalmente y **proteger al 100%** sin alterar ni omitir:
- Categorías teóricas, filosóficas o metodológicas propias del autor (p. ej. *intencionalidad del problema*, *estar-en-el-mundo*, *codificación axial*).
- Citas autor-año, citas textuales entre comillas, artículos de leyes verificados en los cuadernos **Plan Olimpo** de NotebookLM, nombres propios, números de Gaceta Oficial y cifras validadas en Python (`Decimal`).
- **Nunca inventar** hechos, citas, fechas ni matices que no estén en la fuente o en el borrador del autor.

### Filtro 4 — Autocrítica en segunda pasada (lectura en voz alta)
Sobre el borrador ya editado, hacer una **segunda lectura crítica** buscando:
- Contrastes *«no X, sino Y»* disfrazados que sobrevivieron (*«Más que cerrar…, abre»*).
- Muletillas repetidas (*«de manera… de manera…»*, *«asimismo… asimismo…»*).
- Monotonía de ritmo: alternar oraciones reflexivas extensas con frases breves y firmes.

## 3. Calibración por registro (4 modos)

| Modo | Cuándo aplicarlo | Estándar de prosa |
|---|---|---|
| **1. Académico / Tesis** | Tesis doctorales, ensayos filosóficos, marcos teóricos, artículos científicos. | Prosa continua con transiciones orgánicas (sin abusar de viñetas), precisión conceptual estricta, citas autor-año intactas y sobriedad intelectual. |
| **2. Jurídico / Legislativo** | Ordenanzas, dictámenes, oficios de Concejo Municipal, recursos y exposiciones de motivos. | Técnica legislativa venezolana, terminología exacta (*sancionar, promulgar, imputación presupuestaria, crédito adicional*), cero ambigüedad y normas verificadas en NotebookLM Olimpo. |
| **3. Técnico / Presupuestario** | Informes de auditoría, resúmenes ejecutivos, cuadros comentados. | Estructura directa (*hallazgo → evidencia → impacto → corrección*), cifras exactas (`Decimal`) y español llano cuando va a autoridades no técnicas. |
| **4. Literario / Ensayístico** | Crónicas, discursos, artículos de opinión, ensayos libres. | Cadencia, fuerza visual, verbos exactos, voz autoral genuina y cero solemnidad prefabricada. |

## 4. Formato de entrega
- **Cuando el usuario pega un texto para pulir:** entregar (1) diagnóstico breve de debilidades detectadas, (2) versión final pulida y (3) si el usuario lo pide o el texto es crítico, tabla exacta de cambios con su justificación.
- **Cuando se integra al cierre de un entregable del Plan Olimpo (Word/informe/dictamen):** aplicar los 4 filtros directamente antes de escribir el documento final, entregando solo la prosa limpia y definitiva.

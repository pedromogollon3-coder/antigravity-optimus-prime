# Estructura del instructivo

Esqueleto probado. Numere las secciones (1., 1.1) porque el índice y las referencias cruzadas ("ver sección 9") dependen de ello. Adapte: elimine lo que no aplique, divida las hojas complejas en subsecciones. Extensión orientativa: 12–35 páginas según la complejidad; cada hoja con entradas merece al menos una página.

## Índice
1. Portada
2. Contenido (índice automático)
3. Qué es la herramienta y qué calcula / qué no
4. Antes de empezar
5. Estructura y reglas de uso
6. Flujo recomendado
7. Una sección por hoja o pantalla (en el orden en que el usuario las usa)
8. Ejemplo resuelto completo
9. Escenarios frecuentes
10. Resumen de criterios / base normativa o técnica (si aplica)
11. Solución de problemas
12. Buenas prácticas, mantenimiento y lista de verificación

---

## 1. Portada
- Banda de color con título ("Instructivo de uso"), nombre de la herramienta y versión/base normativa.
- Un párrafo que diga **para qué sirve el documento** ("Guía completa paso a paso para…").
- Tabla de 2 filas: el archivo de la herramienta (hojas, nº de fórmulas, compatibilidad) y este documento (qué explica).
- Caja ATENCIÓN con el descargo pertinente (aproximaciones, datos de ejemplo ilustrativos, no sustituye asesoría profesional) cuando la herramienta produzca resultados con consecuencias (dinero, derechos, salud, cumplimiento).

## 2. Contenido
Índice automático (`doc.indice()`), en página propia.

## 3. Qué es esta herramienta y qué calcula
- Párrafo de presentación: qué convierte en qué ("convierte los datos X en el cálculo de Y").
- **3.1 Qué calcula**: tabla Módulo | Qué obtiene | Base (legal o técnica).
- **3.2 Qué NO calcula**: viñetas honestas con lo que queda fuera y cómo suplirlo. Esto evita usos indebidos y genera confianza.
- Caja IMPORTANTE con el concepto que más confunde (p. ej. "la herramienta calcula a una fecha de corte").

## 4. Antes de empezar
- **Requisitos**: programa y versión, si necesita macros o no, configuración regional (fechas, coma decimal), copia por caso.
- **Información que debe reunir**: tabla Dato | Dónde se consigue | Dónde se carga (hoja y celda). Es una de las tablas más útiles: convierte el uso en una lista de compras.
- **Conceptos clave**: glosario Término | Significado *dentro de la herramienta* (no definiciones de diccionario).

## 5. Estructura y reglas de uso
- **Mapa de hojas/pantallas**: tabla Hoja | Función | Qué debe hacer usted (llenar / verificar / solo consultar).
- **Código de colores** (`doc.leyenda_colores`): reproduzca los colores reales de la herramienta.
- **Reglas de oro**: 4–7 pasos numerados con lo que, si se ignora, rompe la herramienta (no sobrescribir fórmulas, usar listas desplegables, orden cronológico, no insertar filas, revisar alertas, guardar copia).

## 6. Flujo recomendado
Tabla Paso | Hoja | Acción | Tiempo aproximado. Cierre con una caja CONSEJO sobre cómo ahorrar trabajo (p. ej. plantilla maestra).

## 7. Una sección por hoja o pantalla
Para cada hoja, en este orden:
1. **Qué es** (1–2 frases) y si hay que llenar algo o solo consultar.
2. **Captura** con pie de figura descriptivo ("Hoja X con el ejemplo cargado: …").
3. **Tabla de entradas**: Celda | Campo | Qué ingresar | Observaciones (celdas exactas del inventario).
4. **Cómo se calcula** lo que muestra: tabla Línea/Columna | Fórmula en palabras | Ejemplo con cifras, o bloque `code()` con la fórmula.
5. **Casos frecuentes de carga** (viñetas "Si…, haga…").
6. Cajas: ATENCIÓN para el error típico, CONSEJO para el atajo, BASE LEGAL/REFERENCIA para la norma o criterio técnico que respalda el cálculo.

Para hojas de solo consulta con muchas columnas (calendarios, tablas largas), explique el cuadro de totales y luego cada columna: Col. | Nombre | Cómo se calcula.

## 8. Ejemplo resuelto completo
- **Datos de entrada** (tabla).
- Un bloque `code()` por resultado intermedio mostrando la cuenta con cifras reales: `Salario diario = 6.200 / 30 = 206,67`.
- **Totales** en tabla final, con el resultado en negrita.
- Caja ATENCIÓN si alguna cifra del ejemplo no es definitiva (datos pendientes de cargar, supuestos).

## 9. Escenarios frecuentes
Tabla Situación | Qué hacer en la herramienta | Resultado esperado, con 8–15 casos reales del dominio (los que el usuario realmente enfrentará: casos límite, variantes de entrada, correcciones).

## 10. Resumen de criterios aplicados (si hay base normativa o técnica)
Tabla Artículo/Norma | Contenido | Cómo se aplica en la herramienta. Permite a un revisor experto auditar la herramienta en una página.

## 11. Solución de problemas
Tabla Síntoma | Causa probable | Solución. Incluya: todo da cero, errores `#¡REF!`/`#NOMBRE?`, resultados que no cambian (cálculo manual), fechas como números, alertas de la propia herramienta, discrepancias con cálculos de terceros.

## 12. Buenas prácticas, mantenimiento y lista de verificación
- Viñetas: plantilla maestra, actualización de parámetros, nombres de archivo, soportes, privacidad.
- **Lista de verificación** (`doc.checklist`) de 8–12 casillas para revisar antes de entregar o usar un resultado.

---

## Variante para artefactos / apps HTML
Sustituya la sección 7 por **una sección por pantalla o flujo**: captura, tabla Control | Para qué sirve | Qué ingresar/hacer | Qué pasa después, y los estados (vacío, error, éxito). Agregue una sección **"Dónde se guardan sus datos"** (en este navegador, compartidos con otros usuarios, o no se guardan) y otra de **atajos y accesibilidad** si existen. Ver `artefactos.md`.

## Variante cronológica (por defecto para aplicaciones y flujos de trabajo)
Cuando la herramienta acompaña un proceso de trabajo (de unos documentos de entrada a un resultado), ordene el cuerpo como **la ruta del usuario**, no como el menú del programa. Esqueleto usado en el instructivo de Expedientes (25 págs.):
1. **Antes de empezar**: qué hace (diagrama `Flujo` o uno a medida, "cómo funciona por dentro"), la ruta en N paradas (diagrama `Ruta`), qué hay en la carpeta (`MapaCarpeta`), requisitos.
2. **Un capítulo por parada**, titulado "Paso N — <lo que hace el usuario, en primera persona>" ("Paso 1 — Tengo las cotizaciones", "Paso 2 — Abro el formulario"...). El primero explica qué reunir y de dónde sale cada dato (`DocumentoAFormulario`) y, si hay caminos alternativos, el diagrama `Decision`. El de llenar datos abre con `Pasos` y tiene una subsección por pantalla o sección. El de validar usa `Semaforo`. El último muestra el resultado real y qué revisar antes de usarlo.
3. **Caso práctico completo** que recorre todas las paradas con datos ficticios, cuentas paso a paso y tabla "Documento | Resultado esperado".
4. **Consulta**: escenarios especiales, accesos alternativos (menús de consola, lanzadores antiguos), configuración (`Union` si combina fuentes), mensajes del sistema, solución de problemas y lista de verificación.

## Variante breve (guía rápida)
Si el usuario pide algo corto ("una guía de una página", "instrucciones rápidas"): portada mínima, mapa de hojas, tabla de entradas, flujo en pasos, 3–5 problemas frecuentes. Mantenga capturas y celdas exactas.

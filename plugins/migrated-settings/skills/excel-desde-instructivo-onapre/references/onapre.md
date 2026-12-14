# Conocimiento del dominio ONAPRE (y lo que el PDF no trae)

## Estructura de códigos
- **Partidas de egreso**: `4.PP.GG.EE.SS` (partida, genérica, específica, sub-específica). Ej.: 4.01.01.01.00 sueldos básicos del personal fijo a tiempo completo. Partidas: 4.01 personal, 4.02 materiales, 4.03 servicios no personales (4.03.18 IVA), 4.04 activos reales, 4.05 activos financieros, 4.06 defensa, 4.07 transferencias (4.07.01 corrientes, 4.07.03 de capital), 4.08 otros gastos, 4.09 asignaciones no distribuidas, 4.10 deuda, 4.11 disminución de pasivos, 4.12 disminución de patrimonio, 4.98 rectificaciones.
- **Ramos de ingreso**: `3.RR.GG.EE.SS`. Los PDF de los instructivos **no traen la lista**; está completa en `assets/clasificador_2025.json` (Clasificador ONAPRE 2025). Ramos municipales verificados: inmuebles urbanos 3.01.02.05.00, patente de industria y comercio 3.01.02.07.00, patente de vehículo 3.01.02.08.00, propaganda comercial 3.01.02.09.00, espectáculos públicos 3.01.02.10.00, apuestas lícitas 3.01.02.11.00, deudas morosas 3.01.02.12.00; tasas: permisos municipales 3.01.03.48.00, certificaciones y solvencias 3.01.03.49.00, aseo domiciliario 3.01.03.54.00, cementerio 3.01.03.57.00, deudas morosas por tasas 3.01.03.59.00, otros 3.01.03.99.00; multas y recargos 3.01.11.08.00; situado municipal 3.05.03.01.02, situado estadal a municipal 3.05.03.02.00; FCI municipal 3.05.08.02.00; LAEE municipal 3.05.06.03.00; disminución de bancos 3.11.01.02.00 (con hijas .01 públicos, .02 privados, .03 exterior). Entes: venta de servicios 3.01.09.02.00 (tiene hija .01 lotería; use 3.01.09.99.00 para otros bienes y servicios), intereses por depósitos 3.01.10.04.00 (hijas .01 a la vista, .02 plazo fijo), disminución de cuentas por cobrar a corto plazo 3.11.02.00.00 (use .99.00 otras).
- **Clasificador económico** (cuenta ahorro-inversión, forma 2127 o 0420): 9 segmentos `1.1.1.2.1.2.05.03.0`. El PDF sí trae las líneas. 1.1 ingresos (1.1.1 corrientes ordinarios, 1.1.2 corrientes extraordinarios, 1.1.3 capital), 1.2 fuentes financieras, 2.1.1 gastos corrientes, 2.1.2 gastos de capital, 2.2 aplicaciones financieras.
- **Categorías programáticas**: sector (2 dígitos), programa 01-49, sub-programa, proyecto 01-49 (desde 50, acciones del mismo nivel), actividad desde 51, obra 01-49 dentro del proyecto.
- **Sectores** (municipales; el PDF no los lista): 01 Dirección Superior del Estado, 02 Seguridad y Defensa, 03 Agrícola, 04 Energía, Minas y Petróleo, 05 Industria y Comercio, 06 Turismo y Recreación, 07 Transporte y Comunicaciones, 08 Educación, 09 Cultura y Comunicación Social, 10 Ciencia y Tecnología, 11 Vivienda, Desarrollo Urbano y Servicios Conexos, 12 Salud, 13 Desarrollo Social y Participación, 14 Seguridad Social, 15 Gastos no Clasificados Sectorialmente. Déjalos editables.

## Fuentes de financiamiento (municipios)
Ingresos propios | Situado municipal | Situado estadal a municipal | Fondo de Compensación Interterritorial (FCI) | Otras fuentes. Formas 2104, 2105 y 2115. La 2102 debe mostrar el FCI.

## Conversión partida → clasificador económico (tabla OFICIAL)
- Fuente: **Clasificador Económico de los Egresos, ONAPRE edición 2026** (PDF de 34 páginas). Ya extraído en `assets/clasif_economico_2026.json` (573 cuentas, 777 asignaciones). Si el usuario trae otra edición: `scripts/extraer_clasificador_economico.py`.
- `scripts/conversion_oficial.py` arma la hoja CONVERSION: `tabla_conversion(códigos_del_formulario)` → filas (prefijo, cuenta normal, cuenta si es gasto de capital, denominación, nota); `escribir_hoja(...)` la escribe; `formula_cuenta(...)` es la fórmula de DISTRIBUCION. Úsalo, no escribas la tabla a mano.
- Reglas que aplica (leídas del PDF):
  - Descarta la sección 2.1.1.0.2 (gastos de operación, **sólo entes con fines empresariales**).
  - Descarta las partidas que el PDF lista después de un "**Excepto:**" (p. ej. bajo 4.03 servicios no personales aparecen 4.03.03, 4.03.14 y 4.03.18 como excepciones, no como asignaciones).
  - Una misma partida puede tener una cuenta corriente y otra de capital: 4.01, 4.02, 4.03 van a **Producción propia** (2.1.2.0.1.1.07.xx) cuando el gasto es de capital; 4.03.18 (IVA) a 2.1.2.0.1.1.08 (contratación con terceros); 4.05 va a aplicaciones financieras (2.2.1) o a inversión financiera (2.1.2.0.3); situados, LAEE y FCI (4.07.05-4.07.11) se reparten corriente/capital. La columna C de CONVERSION guarda la cuenta de capital y DISTRIBUCION la usa según un indicador: Instructivo 21 = columna ¿INVERSIÓN? (proyectos, 4.04, 4.05.01, 4.07.03; el usuario la fuerza con S/N); Instructivo 4 = filas tipo P (proyecto).
  - Reparto por porcentaje (4.09 asignaciones no distribuidas, 4.06 defensa, 4.07.05-4.07.11): el libro no reparte; usa la cuenta de mayor porcentaje y lo dice en la nota.
  - Si el clasificador es más detallado que el formulario, la cuenta se sube a la línea de detalle de la forma. Si la forma no tiene la cuenta (2127 de municipios: no trae servicio de la deuda 2.2.3, ni 2.2.1.0.1-.5, ni varias transferencias a entes con fines empresariales), queda el código oficial en rojo y la verificación "código económico no es línea de detalle" lo señala si se usa.
  - Partidas oficiales sin conversión en la edición 2026: 4.10.02.04.02.
- Diferencias con lo que yo había supuesto antes (para no repetirlas): 4.01.05 (bono vacacional y aguinaldos) va a **sueldos** (.01) y 4.01.03 (primas) a **beneficios y complementos** (.03); 4.01.09 → .03; 4.04.02.01 (construcciones del dominio privado) → 2.1.2.0.1.1.04 y 4.04.02.02 (dominio público) → .05; 4.11.11 → 2.2.2.0.3.8; 4.07.01.03.99 → 2.1.1.0.5.2.01.14 (la 2127 no la trae); 4.98 → 2.1.1.9.9 (la 2127 la llama 2.1.1.0.9.9).

## Reglas legales y del instructivo que se vuelven verificaciones
- Inversión ≥ 50 % de los ingresos previstos (art. 231 LOPPM; Providencia ONAPRE Nº 100). Cuentan como inversión: 4.04; los créditos de proyectos (incluido su IVA); 4.05.01 y 4.07.03 cuando financian inversión de entes descentralizados. No cuentan las obras sobre bienes de otros niveles de gobierno.
- Recursos humanos, año presupuestado (Inst. 21, 2107):
  - **Fijo a tiempo completo**: sueldos = 4.01.01.01, .10, .35 y .36; compensaciones = 4.01.02.01, .03, .06 y .07; primas = 4.01.03.
  - **Fijo a tiempo parcial**: 4.01.01.02 y .11; compensaciones 4.01.02.02 y .04.
  - **Contratado**: 4.01.01.12 y .18 (sin vacantes, compensaciones ni dietas).
  - **Dietas**: 4.01.01.29 y .37 (concejales y juntas parroquiales).
- Jubilados y pensionados (2108):
  - **Jubilaciones**: 4.07.01.01.02 y 4.07.01.06.01/.02; incidencias: 4.07.01.01.13 a .16 y 4.07.01.06.xx.
  - **Pensiones**: 4.07.01.01.01 y 4.07.01.05.01/.02; incidencias: 4.07.01.01.09 a .12 y 4.07.01.05.xx.
- Metas (2112): el costo financiero de las metas de un programa debe sumar el gasto del programa.
- Ingresos = gastos en total y por fuente de financiamiento.

## Instructivos conocidos
- **Nº 21, Formulación del Presupuesto de los Municipios** (ONAPRE; ediciones 2026 y 2027, septiembre): formas 2100 a 2127. El usuario no usa 2113, 2114, 2116, 2117, 2118, 2122, 2123 ni 2125. Ejemplo completo en `assets/ejemplo_instructivo21/`.
- **Nº 4, Formulación del Presupuesto de los Entes Descentralizados sin fines empresariales** (ONAPRE, 2027; 172 págs.): formularios 0401 a 0430. Los formularios 0423 a 0430 son sólo para entes financieros (omitidos). Ejemplo completo en `assets/ejemplo_instructivo4/`.
  - **Fuentes**: ingresos propios | de la República: proyectos por endeudamiento / otras | de los entes descentralizados | del Distrito Capital / Territorio Insular Francisco de Miranda | otras | fuentes financieras. Los incrementos de depreciación y amortización van en ingresos propios.
  - **Estructuras**: proyectos (código Sipes, plazo, meta con género, responsable, objetivo histórico) y acciones centralizadas 01 trabajadores, 02 gestión administrativa, 03 previsión y protección social, 07 refugios y emergencias, y otras aprobadas por la Onapre.
  - **0403** (año real, último estimado y presupuestado; sin vacantes en el año real ni para contratados; contratados sin compensaciones):
    - alto nivel = 4.01.01.36 + 4.01.02.07;
    - empleados (directivo a bombero) = 4.01.01.01 + 4.01.02.01;
    - obreros = 4.01.01.10 + 4.01.02.03;
    - tiempo parcial = 4.01.01.02 / 4.01.02.02 y obreros 4.01.01.11 / 4.01.02.04;
    - contratados = 4.01.01.18.01, y obreros contratados 4.01.01.12.
  - **0404**: jubilados de altos funcionarios = 4.07.01.06.01 (+ .06, .11, .16, .98); de alto nivel = 4.07.01.06.02 (+ .07, .12, .17, .99); el resto = 4.07.01.01.02 (+ .13 a .16). Pensionados: lo mismo con 4.07.01.05 y 4.07.01.01.01 (+ .09 a .12).
  - **0411, 0412 y 0413**: el PDF trae la lista completa de sub-específicos 3.05.01.03/04, 3.05.02.03/04, 4.05.01.02, 4.07.01.03/04, 4.07.03.03/04 y 4.07.01.01.70 a .99.
  - **0420**: los descuentos sobre ventas (2.1.1.0.1.7) aparecen dentro de los ingresos corrientes: restan de los ingresos y no cuentan como gasto.
  - **Supuesto que queda por revisar**: la asociación de las cuentas contables 5.x y 6.x del 0416 con ramos y partidas (columnas "origen", editables). Los ramos ya están verificados contra el clasificador.
- **"Instructivo Nro 4" de la Gobernación de Miranda**: **ejecución trimestral** de entes (formas 0401 comentario, 0403 RRHH, 0405 inversión, 0406 resultados, 0407 caja, 0408 balance, 0411 relación de gastos). No es el mismo documento que el Nº 4 de la ONAPRE.

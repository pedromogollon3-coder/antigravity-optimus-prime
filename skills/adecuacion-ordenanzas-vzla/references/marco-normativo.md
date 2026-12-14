# Marco normativo nacional de referencia

Este es el marco legal acumulado del skill: las leyes nacionales usadas en análisis anteriores,
con su Gaceta y su estado de verificación, más las leyes derogadas que las ordenanzas siguen
citando. **Crece con cada análisis** (paso 8 del SKILL.md).

La fuente única es `scripts/marco_base.json`. Las tablas de este archivo las genera
`scripts/actualizar_marco.py`: no las edites a mano, porque se sobrescriben. Para corregir un
dato, edita el JSON y ejecuta `python scripts/actualizar_marco.py --regenerar`.

Columna **Fuente**:
- **AN**: verificada en el portal de leyes de la Asamblea Nacional ("Vigencia Total" a la fecha de "Verificado").
- **G.O.**: verificada con la Gaceta Oficial (PDF).
- **Conocida**: dato conocido, sin verificar en fuente primaria.
- **Verificar**: hay que confirmar número o fecha antes de citarla formalmente.

Una ley verificada hace más de un año (columna "Verificado") debe reverificarse antes de usarse:
pudo haberse reformado.

Última actualización: 2026-12-01.

## Tabla de sustituciones (leyes que las ordenanzas siguen citando)

<!-- INICIO TABLA SUSTITUCIONES (generada por actualizar_marco.py) -->
| La ordenanza cita… | Situación | Debe citar… |
|---|---|---|
| Ley Orgánica para la Planificación y Gestión de la Ordenación del Territorio (LOPGOT, G.O. 38.279, 23/09/2005) | Derogada por la Ley Orgánica Derogatoria (G.O. 38.633, 28/02/2007). Nunca llegó a regir: su vacatio se pospuso varias veces. | LOOU (1987) y LOOT (1983), ambas vigentes |
| Ley de Tránsito Terrestre | Sustituida | Ley de Transporte Terrestre (G.O. 38.985, 01/08/2008) |
| Ley Forestal de Suelos y Aguas (1966) | Sustituida (el portal AN la marca "Vigencia Parcial", lo que parece desactualizado) | Ley de Bosques (G.O. 40.222, 06/08/2013) |
| Ley/Decreto de Simplificación de Trámites Administrativos (G.O. 5.393 Ext., 1999) | Sustituida | Decreto-Ley N° 1.423 (G.O. 40.549, 26/11/2014) |
| Ley del Plan de la Patria 2013-2019 | Vencida | "El Plan de Desarrollo Económico y Social de la Nación vigente" (verificar denominación) |
| Unidad Tributaria (UT) para tributos o multas municipales | COT 2020 y LOCAPTEM | Tipo de cambio oficial de la moneda de mayor valor publicado por el BCV |
| "Ministerio del Poder Popular para el Ambiente" | Denominación cambiada | "El ministerio con competencia en materia ambiental" |
| "Dirección General Sectorial de Tránsito Terrestre" | Órgano inexistente | INTT / "la autoridad nacional de transporte terrestre" |
| "Colegio de Ingenieros y Arquitectos de Venezuela" | Nombre incorrecto | Colegio de Ingenieros de Venezuela (CIV) |
| Ley de Tránsito y Transporte Terrestre (citada en el art. 80) | Sustituida | Ley de Transporte Terrestre (G.O. 38.985, 01/08/2008) |
| Ley Orgánica de Planificación Urbanística (citada en el art. 16) | Denominación inexistente en el ordenamiento venezolano | Ley Orgánica de Ordenación Urbanística (LOOU, G.O. 33.868, 16/12/1987) |
| Patente de Industria y Comercio (cuadro art. 18) | Denominación tributaria preconstitucional superada por CRBV (art. 179.2), LOPPM y LOCAPTEM | Impuesto sobre Actividades Económicas de Industria, Comercio, Servicios o de Índole Similar |
| Patente de Vehículos (cuadro art. 18) | Denominación tributaria preconstitucional superada por CRBV (art. 179.2), LOPPM y LOCAPTEM | Impuesto sobre Vehículos |
| Ley Orgánica de la Procuraduría General de la República y su Reglamento (art. 41 Parágrafo Único) | Denominación desactualizada tras la reforma por Decreto-Ley de 2015/2016 | Decreto con Rango, Valor y Fuerza de Ley Orgánica de la Procuraduría General de la República (G.O. Ext. 6.220, 15/03/2016) |
| Ministerio del Poder Popular para Relaciones Interiores, Justicia y Paz (art. 42, evaluación presupuestaria) | Órgano sin competencia en evaluación presupuestaria municipal (resabio obsoleto) | Oficina Nacional de Presupuesto (ONAPRE), Consejo Federal de Gobierno y ministerio con competencia en materia de planificación |
| Cámara Municipal (cuadro art. 20) | Denominación preconstitucional sustituida por la CRBV (art. 175) y la LOPPM | Concejo Municipal |
<!-- FIN TABLA SUSTITUCIONES -->

## Leyes por materia

<!-- INICIO TABLA LEYES (generada por actualizar_marco.py) -->
| Materia | Instrumento | Gaceta Oficial | Fuente | Verificado |
|---|---|---|---|---|
| Accesibilidad | Ley Orgánica para la Inclusión, Igualdad y Desarrollo Integral de las Personas con Discapacidad | Ext. 6.817, 27/06/2024 | Conocida |  |
| Accesibilidad | Ley para las Personas con Discapacidad | 38.598, 05/01/2007 | AN | 2026-11 |
| Administración pública | Ley Orgánica de la Administración Pública (LOAP) | Ext. 6.147, 17/11/2014 | Conocida |  |
| Ambiente | Decreto N° 638 – Normas sobre calidad del aire y control de la contaminación atmosférica | Ext. 4.899, 19/05/1995 | Verificar |  |
| Ambiente | Decreto N° 883 – Normas para la clasificación y el control de la calidad de los cuerpos de agua y vertidos | Ext. 5.021, 18/12/1995 | Verificar |  |
| Ambiente | Ley Orgánica del Ambiente | Ext. 5.833, 22/12/2006 | AN | 2026-11 |
| Ambiente | Ley Penal del Ambiente | 39.913, 02/05/2012 | AN | 2026-11 |
| Ambiente | Ley de Aguas | 38.595, 02/01/2007 | AN | 2026-11 |
| Ambiente | Ley de Bosques | 40.222, 06/08/2013 | G.O. | 2026-11 |
| Ambiente | Ley de Calidad de las Aguas y del Aire | Ext. 6.207, 28/12/2015 | AN | 2026-11 |
| Base constitucional | Constitución de la República Bolivariana de Venezuela | 36.860, 30/12/1999; reimp. Ext. 5.453, 24/03/2000; Enmienda N° 1 Ext. 5.908, 19/02/2009 | G.O. | 2026-12 |
| Basura | Ley de Gestión Integral de la Basura | Ext. 6.017, 30/12/2010 | AN | 2026-11 |
| Catastro | Ley de Geografía, Cartografía y Catastro Nacional | 37.002, 28/07/2000 | AN | 2026-11 |
| Competencia municipal | Ley de Reforma Parcial de la Ley Orgánica del Poder Público Municipal (LOPPM) | Ext. 6.015, 28/12/2010 | AN | 2026-12 |
| Cultura | Decreto-Ley Orgánica de Cultura (N° 1.391) | Ext. 6.154, 19/11/2014 | Conocida |  |
| Economía y emprendimiento | Ley Orgánica de las Zonas Económicas Especiales | Ext. 6.710, 20/07/2022 | Conocida |  |
| Economía y emprendimiento | Ley para el Fomento y Desarrollo de Nuevos Emprendimientos | Ext. 6.842, 16/09/2024 | Conocida |  |
| Expropiación | Decreto-Ley N° 9.050 sobre justiprecio en expropiaciones de emergencia | 39.945, 15/06/2012 | AN | 2026-11 |
| Expropiación | Ley de Expropiación por Causa de Utilidad Pública o Social | 37.475, 01/07/2002 | AN | 2026-11 |
| Fauna doméstica | Ley para la Protección de la Fauna Doméstica Libre y en Cautiverio | 39.338, 04/01/2010 | G.O. | 2026-11 |
| Gestión pública | Decreto con Rango, Valor y Fuerza de Ley Orgánica de la Procuraduría General de la República (Decreto N° 2.173) | Ext. 6.220, 15/03/2016 (reimp. de Ext. 6.210, 30/12/2015) | Conocida |  |
| Gestión pública | Decreto-Ley Orgánica de Bienes Públicos | Ext. 6.155, 19/11/2014 | Conocida |  |
| Gestión pública | Decreto-Ley de Contrataciones Públicas | Ext. 6.154, 19/11/2014 | Conocida |  |
| Gestión pública | Ley Orgánica de la Administración Financiera del Sector Público (LOAFSP) | Ext. 6.210, 30/12/2015 (reforma parcial) | Conocida |  |
| Gestión pública | Ley Orgánica de la Contraloría General de la República y del Sistema Nacional de Control Fiscal | Ext. 6.013, 23/12/2010 | Conocida |  |
| Gestión pública | Ley contra la Corrupción (reforma 2022) | Ext. 6.699, 02/05/2022 | Conocida |  |
| Gestión pública | Ley de Archivos Nacionales | Ext. 6.714, 26/07/2022 | Conocida |  |
| Gestión pública | Ley de Transparencia y Acceso a la Información de Interés Público | Ext. 6.649, 20/09/2021 | Conocida |  |
| Gestión pública | Ley del Estatuto de la Función Pública (LEFP) | 37.522, 06/09/2002 | Conocida |  |
| Gestión pública | Providencia Administrativa N° 100 de la Oficina Nacional de Presupuesto (ONAPRE) | 38.484, 21/07/2006 | Conocida |  |
| Gestión pública | Reglamento N° 1 de la Ley Orgánica de la Administración Financiera del Sector Público sobre el Sistema Presupuestario (Decreto N° 3.776) | Ext. 5.781, 12/08/2005 | Conocida |  |
| Gestión pública | Reglamento de la Ley de Contrataciones Públicas | 39.181, 19/05/2009 | Conocida |  |
| Jurisdicción | Ley Orgánica de la Jurisdicción Contencioso Administrativa (LOJCA) | 39.451, 22/06/2010 | Conocida |  |
| Jurisdicción | Ley Orgánica del Tribunal Supremo de Justicia (reforma 2026) | Ext. 7.025, 22/05/2026 | Conocida |  |
| Normas técnicas | Normas COVENIN (1756 sismorresistente, 2733 accesibilidad, incendios) | FONDONORMA / SENCAMER | Verificar |  |
| Normas técnicas | Normas Sanitarias para Desarrollos Urbanísticos | Ext. 4.103 | Verificar |  |
| Normas técnicas | Normas Sanitarias para Proyecto, Construcción, Reparación y Reforma de Edificaciones | Ext. 4.044, 08/09/1988 | Verificar |  |
| Ordenación territorial | Ley Orgánica Derogatoria de la LOPGOT | 38.633, 28/02/2007 | AN | 2026-11 |
| Ordenación territorial | Ley Orgánica para la Ordenación del Territorio (LOOT) | Ext. 3.238, 11/08/1983 | AN | 2026-11 |
| Participación | Ley Orgánica de Contraloría Social | Ext. 6.748, 09/06/2023 | Conocida |  |
| Participación | Ley Orgánica de Justicia de Paz Comunal | Ext. 6.854, 14/11/2024 | Conocida |  |
| Participación | Ley Orgánica de las Comunas | Ext. 6.011, 21/12/2010 | AN | 2026-11 |
| Participación | Ley Orgánica de los Consejos Comunales | 39.335, 28/12/2009 | AN | 2026-11 |
| Participación | Ley Orgánica del Consejo Federal de Gobierno (LOCFG) | Ext. 5.963, 22/02/2010 | Conocida |  |
| Participación | Ley Orgánica del Poder Popular | Ext. 6.011, 21/12/2010 | AN | 2026-11 |
| Participación | Reforma de la Ley Orgánica de Planificación Pública y Popular | Ext. 6.148, 18/11/2014 | AN | 2026-11 |
| Participación | Reforma de la Ley de los Consejos Locales de Planificación Pública | Ext. 6.184, 03/06/2015 | AN | 2026-12 |
| Patrimonio | Ley de Protección y Defensa del Patrimonio Cultural | Ext. 4.623, 03/09/1993 | AN | 2026-11 |
| Patrimonio | Ley para la Salvaguardia del Patrimonio Cultural Inmaterial | Ext. 6.652, 22/09/2021 | Conocida |  |
| Penal / Drogas | Ley Orgánica de Drogas | 39.510, 15/09/2010 (reimp. 39.546, 05/11/2010) | G.O. | 2026-11 |
| Personal | Ley Especial para las Trabajadoras y Trabajadores con Discapacidad | Ext. 6.735, 27/01/2023 | Conocida |  |
| Personal | Ley Orgánica de Emolumentos, Pensiones y Jubilaciones de los Altos Funcionarios y Altas Funcionarias del Poder Público | 39.592, 12/01/2011 | Conocida |  |
| Personal | Ley Orgánica de Prevención, Condiciones y Medio Ambiente de Trabajo (LOPCYMAT) | 38.236, 26/07/2005 | Conocida |  |
| Personal | Ley Orgánica del Trabajo, los Trabajadores y las Trabajadoras (LOTTT) | Ext. 6.076, 07/05/2012 | Conocida |  |
| Personal | Ley para el Respeto de los Derechos Humanos en el Ejercicio de la Función Pública | Ext. 6.658, 28/10/2021 | Conocida |  |
| Procedimiento | Ley Orgánica de Procedimientos Administrativos (LOPA) | Ext. 2.818, 01/07/1981 | AN | 2026-12 |
| Procedimiento | Ley de Publicaciones Oficiales | Ext. 6.688, 25/02/2022 | Conocida |  |
| Profesionales | Ley de Ejercicio de la Ingeniería, la Arquitectura y Profesiones Afines | 25.822, 26/11/1958 | AN | 2026-11 |
| Registro | Ley de Registros y del Notariado (reforma) | Ext. 6.668, 16/12/2021 | AN | 2026-11 |
| Riesgos | Ley Orgánica del Servicio de Bomberos y Administración de Emergencias de Carácter Civil | Ext. 6.207, 28/12/2015 | AN | 2026-11 |
| Riesgos | Ley de Gestión Integral de Riesgos Socionaturales y Tecnológicos | 39.095, 09/01/2009 | AN | 2026-11 |
| Servicios | Ley Orgánica del Sistema y Servicio Eléctrico | 39.573, 14/12/2010 | Conocida |  |
| Servicios funerarios | Ley para la Regulación y Control de la Prestación del Servicio Funerario y Cementerios | 40.358, 18/02/2014 | Conocida |  |
| Tributos | Código Orgánico Tributario (Decreto Constituyente) | Ext. 6.507, 29/01/2020 | AN | 2026-12 |
| Tributos | Ley Orgánica de Coordinación y Armonización de las Potestades Tributarias de los Estados y Municipios (LOCAPTEM) | Ext. 6.755, 10/08/2023 | G.O. | 2026-12 |
| Trámites | Decreto-Ley N° 1.423 de Simplificación de Trámites Administrativos | 40.549, 26/11/2014 | AN | 2026-11 |
| Trámites | Ley Orgánica para la Celeridad y Optimización de Trámites Administrativos | Ext. 7.018, 08/04/2026 | Conocida |  |
| Trámites | Ley de Infogobierno | 40.274, 17/10/2013 | Conocida |  |
| Urbanismo y edificación | Ley Orgánica de Ordenación Urbanística (LOOU) | 33.868, 16/12/1987 | AN | 2026-11 |
| Vialidad | Ley de Transporte Terrestre | 38.985, 01/08/2008 | AN | 2026-11 |
| Vivienda | Decreto-Ley Orgánica de Emergencia para Terrenos y Vivienda | 39.626, 01/03/2011 | AN | 2026-11 |
| Vivienda | Decreto-Ley contra el Desalojo y la Desocupación Arbitraria de Viviendas (N° 8.190) | 39.668, 06/05/2011 | Conocida |  |
| Vivienda | Ley de Propiedad Horizontal (reforma) | Ext. 3.241, 18/08/1983 | AN | 2026-11 |
| Vivienda | Ley de Tierras Urbanas | Ext. 5.933, 21/10/2009 | AN | 2026-11 |
| Vivienda | Ley de Venta de Parcelas (reforma) | Ext. 3.242, 18/08/1983 | AN | 2026-11 |
| Vivienda | Ley del Régimen Especial de Arrendamiento de Inmuebles Destinados a Vivienda | Ext. 7.065, 07/08/2026 | Conocida |  |
| Vivienda | Ley para la Regularización y Control de los Arrendamientos de Vivienda | Ext. 6.053, 12/11/2011 | Conocida |  |
| Vivienda | Reforma de la Ley del Régimen Prestacional de Vivienda y Hábitat (Decreto N° 9.048) | 39.945, 15/06/2012 | AN | 2026-11 |
<!-- FIN TABLA LEYES -->

## Proyectos de ley a vigilar

- Ley Orgánica de las Ciudades Comunales: en el portal AN figuraba como proyecto (nov. 2026). Si
  se sanciona, puede afectar la participación ciudadana en las ordenanzas. Menciónala solo si el
  usuario lo pide o si ya consta su sanción.

## Historial de actualizaciones

<!-- INICIO HISTORIAL (generado por actualizar_marco.py) -->
| Fecha | Ordenanza analizada | Cambios |
|---|---|---|
| 2026-11-17 | Ordenanza sobre Arquitectura, Urbanismo y Construcciones en General (Guaicaipuro) | Carga inicial: 50 leyes, 9 sustituciones. |
| 2026-11-25 | Ordenanza sobre Plazas, Plazoletas y Plazuelas (Guaicaipuro) | 2 leyes nuevas, 1 mejoradas, 2 sustituciones nuevas |
| 2026-11-26 | Actualización general desde Registro de Leyes y Reglamentos de Venezuela (agosto–noviembre 2026) | 21 normas nuevas incorporadas, 11 citas actualizadas desde compilación secundaria (+ catálogo completo de 574 leyes y 30 reglamentos en references/registro-leyes-reglamentos-vzla.md). |
| 2026-12-01 | Ordenanza de Presupuesto Anual de Ingresos y Gastos 2027 (Guaicaipuro) | 5 leyes nuevas, 0 mejoradas, 5 sustituciones nuevas |
<!-- FIN HISTORIAL -->

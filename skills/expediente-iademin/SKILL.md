---
name: expediente-iademin
description: >
  Extrae datos de documentos físicos de un expediente de contratación IADEMIN (Consulta de Precios,
  Decreto 1.399/2014) y genera el archivo JSON listo para que el script generar.bat produzca los
  12 documentos del expediente Word. Activar siempre que el usuario suba PDFs de un expediente
  IADEMIN (Orden de Compra, Orden de Pago, SEP, Factura, Movimiento de Banco, Comprobante BDV,
  Comprobante de Retención IVA, Comprobante de Retención Timbre, Cotizaciones) y pida generar el
  expediente, actualizar el JSON, o elaborar un nuevo expediente. También activar con frases como
  "nuevo expediente", "tengo los documentos del expediente", "llena el JSON con estos PDFs",
  "extrae los datos de estos documentos".
---

# Skill: Extractor de Expediente IADEMIN → JSON

## Propósito

Leer los documentos físicos/digitales de un expediente de Consulta de Precios IADEMIN y producir
el `JSON` completo que el script `generar.bat` necesita para generar los 12 documentos Word del
expediente formal. El objetivo es **cero tokens desperdiciados** y **cero campos inventados**.

---

## Principios de oro

1. **Nunca inventar datos**. Si un campo no aparece en ningún documento, dejarlo como `""` o `0`.
2. **Declarar incertidumbre**: si un dato es ambiguo, marcarlo con `// VERIFICAR` en un comentario
   al entregar el JSON.
3. **La aritmética manda**: validar siempre que `subtotal + iva = total` y
   `total - total_retencion = neto_pagado` antes de entregar el JSON.
4. **Fechas en DD/MM/AAAA** siempre, sin excepción.
5. Los campos del bloque `ente` y `firmantes` son **estables** (IADEMIN no cambia); solo actualizar
   si el usuario indica explícitamente que hubo cambio de personal o sede.

---

## Mapa documento → campo JSON

### Orden de Compra (ODC)
| Dato en el documento | Campo JSON |
|---|---|
| `No. ODC-XXXXXXXXXXX` | `expediente.docs_reales.orden_compra` |
| `Fecha` del encabezado | `expediente.fechas.orden_compra` |
| `Concepto` / `IADEMIN-CP-XXXX-AAAA` | `expediente.numero` + `expediente.objeto` |
| `Proveedor` nombre | `proveedores[adj].nombre` |
| `Rif` proveedor | `proveedores[adj].rif` |
| `Direccion` proveedor | `proveedores[adj].direccion` |
| `Fuente Financiamiento` | `expediente.fuente` |
| `Detalle de Bienes` → ítems | `items[]` — ver estructura obligatoria en sección **Estructura exacta del JSON** |
| `Sub Total Bs.` | `financiero.subtotal` |
| `Cargos Bs.` (IVA) | `financiero.iva` |
| `Total Bs.` | `financiero.total` |
| `Cuenta` + `Denominacion` (Detalle Presupuesto) | `expediente.cuentas[]` |

### Solicitud de Ejecución Presupuestaria (SEP)
| Dato | Campo JSON |
|---|---|
| `No. SEP-XXXXXXXXXX` | `expediente.docs_reales.sep` |
| `Fecha` | usada para inferir `fechas.punto_cuenta` si no hay otro documento |
| `Fuente Financiamiento` | `expediente.fuente` (confirma ODC) |

### Orden de Pago (CXP)
| Dato | Campo JSON |
|---|---|
| `No. CXP-XXXXXXXXXXX` | `expediente.docs_reales.orden_pago` |
| `Fecha` del encabezado | `expediente.fechas.pago` |
| `Factura` número + fecha | `expediente.docs_reales.factura_num` + `expediente.fechas.factura` |
| `Monto Bs.` (subtotal) | confirma `financiero.subtotal` |
| `Cargos Bs.` (IVA) | confirma `financiero.iva` |
| `Deducciones Bs.` (retenciones) | confirma `financiero.total_retencion` |
| `Total Bs.` (neto pagado) | `financiero.neto_pagado` |

### Movimiento de Banco
| Dato | Campo JSON |
|---|---|
| `Número del Documento: COxxxxxxxxxx` | `expediente.docs_reales.mov_banco` |
| `Banco` | `expediente.docs_reales.banco` + `proveedores[adj].banco` |
| `Cuenta Nº` | `expediente.docs_reales.cuenta_banco` |
| `Fecha` | confirma `expediente.fechas.pago` |

### Comprobante BDV (BDVenlínea)
| Dato | Campo JSON |
|---|---|
| `El número de referencia es: XXXXXXXX` | `expediente.docs_reales.comprobante_bdv` |
| `Nº Lote` | `expediente.docs_reales.lote_bdv` |
| `Fecha creación` | confirma `expediente.fechas.pago` |

### Comprobante de Retención IVA (SENIAT portal Miranda)
| Dato | Campo JSON |
|---|---|
| `No. Comprobante` (C-XXXXXXXXXX) | `expediente.docs_reales.ret_iva` |
| `IVA Retenido` | `financiero.ret_iva` |
| `% Alícuota` | confirma `iva_pct` |
| `Fecha` | confirma fechas de pago |

### Comprobante de Retención Timbre Fiscal
| Dato | Campo JSON |
|---|---|
| `COMPROBANTE No.` (2025XXXXXXXXX) | `expediente.docs_reales.ret_timbre` |
| `Total Impuesto` | `financiero.ret_1x1000` |
| `Fecha` | confirma fechas |
| `Número de la Factura` | confirma `docs_reales.factura_num` |

### Cálculo de Retenciones
| Dato | Campo JSON |
|---|---|
| `Número de Factura` | `expediente.docs_reales.factura_num` |
| `Número de Control` | `expediente.docs_reales.factura_control` |
| `Fecha de Factura` | `expediente.fechas.factura` |
| `I.V.A. 75%` monto | `financiero.ret_iva` |
| `1x1000` monto | `financiero.ret_1x1000` |
| `TOTAL RETENCIONES` | `financiero.total_retencion` |
| `TOTAL A PAGAR` | `financiero.neto_pagado` |

### Factura del proveedor
| Dato | Campo JSON |
|---|---|
| `FACTURA Nº` | `expediente.docs_reales.factura_num` |
| `Nº DE CONTROL` | `expediente.docs_reales.factura_control` |
| `Fecha` | `expediente.fechas.factura` |
| `RIF` proveedor | confirma `proveedores[adj].rif` |
| Ítems (cant, descripción, precio unitario) | confirma `items[]` y `proveedores[adj].pu[]` |
| `SUB-TOTAL` | confirma `financiero.subtotal` |
| `IVA %` | confirma `iva_pct` |
| `TOTAL A PAGAR` | confirma `financiero.total` |

### Cotizaciones (adjudicada + no adjudicadas)
| Dato | Campo JSON |
|---|---|
| Nombre empresa | `proveedores[i].nombre` |
| RIF | `proveedores[i].rif` |
| Dirección | `proveedores[i].direccion` |
| Teléfono | `proveedores[i].telf` |
| Email | `proveedores[i].email` |
| `Nº Control` / `Presupuesto #` | `proveedores[i].cot_num` |
| Fecha del documento | `proveedores[i].cot_fecha` |
| Precio unitario por ítem (en el mismo orden que `items[]`) | `proveedores[i].pu[]` |
| Adjudicada (menor precio) → `adjudicado: true, real: true` | |
| No adjudicada real → `adjudicado: false, real: true` | |
| Inferida → `adjudicado: false, real: false` | |

---

## Campos estables IADEMIN (no preguntar, usar siempre estos valores)

```json
"ente": {
  "nombre": "INSTITUTO AUTÓNOMO PARA EL DESARROLLO MINERO DEL ESTADO BOLIVARIANO DE MIRANDA",
  "nombre_corto": "IADEMIN",
  "rif": "G-20013010-5",
  "direccion": "C.C.C.T., Torre A, Piso 7, Oficina 702, Municipio Chacao, Estado Bolivariano de Miranda",
  "ciudad": "Caracas",
  "estado": "Miranda",
  "unidad_ejecutora": "Dirección de Administración y Servicios",
  "director": "",
  "unidad_contratante": "Coordinación de Compras"
},
"firmantes": {
  "presidente":    { "cargo": "Presidente del IADEMIN",              "nombre": "JOSE ANTONIO AVILAN M.",  "ci": "V-10.002.936" },
  "ordena_inicio": { "cargo": "Presidente del IADEMIN",              "nombre": "JOSE ANTONIO AVILAN M.",  "ci": "V-10.002.936" },
  "elaborado":     { "cargo": "Analista de Compras",                 "nombre": "",                        "ci": "" },
  "revisado":      { "cargo": "Coordinador (E) de Compras",          "nombre": "WILMER S. RAMOS C.",      "ci": "V-12.877.284" },
  "aprobado":      { "cargo": "Director de Administración y Servicios", "nombre": "NINRROD R. BERGOLLA S.", "ci": "V-11.043.045" },
  "solicitante":   { "cargo": "Representante de la Unidad Solicitante", "nombre": "",                    "ci": "" },
  "jefe_inmediato":{ "cargo": "Jefe/a Inmediato",                    "nombre": "",                        "ci": "" },
  "presupuesto":   { "cargo": "Coordinador de Presupuesto",          "nombre": "GREGORIO A. BRICEÑO C.", "ci": "V-11.204.050" },
  "administracion":{ "cargo": "Director de Administración y Servicios", "nombre": "NINRROD R. BERGOLLA S.", "ci": "V-11.043.045" },
  "compras":       { "cargo": "Coordinador (E) de Compras",          "nombre": "WILMER S. RAMOS C.",      "ci": "V-12.877.284" }
}
```

Campos fijos del expediente:
```json
"modalidad": "Consulta de Precios",
"art_legal": "61",
"decreto": "N° 1.399",
"gaceta": "G.O.E. N° 6.154 del 19/11/2014",
"administrador_contrato": {
  "nombre": "WILMER S. RAMOS C.",
  "cargo": "Coordinador (E) de Compras",
  "ci": "V-12.877.284"
},
"iva_pct": 16
```

---

## Fechas a inferir cuando no hay documento explícito

Si el usuario no sube todos los documentos, inferir el cronograma mínimo creíble:

| Campo | Inferencia |
|---|---|
| `punto_cuenta` | fecha de la SEP o 3 días hábiles antes de `acto_inicio` |
| `acto_inicio` | fecha de la ODC o 1 semana antes de `cartas_invitacion` |
| `cartas_invitacion` | 1-2 días hábiles después de `acto_inicio` |
| `cierre_cotizaciones` | 5 días hábiles después de `cartas_invitacion` |
| `cuadro_comparativo` | 1-3 días hábiles después de `cierre_cotizaciones` |
| `notificacion_adj` | 1-3 días hábiles después de `cuadro_comparativo` |
| `orden_compra` | fecha de la ODC (documento) |
| `factura` | fecha de la Factura (documento) |
| `pago` | fecha de la Orden de Pago / Movimiento de Banco (documento) |
| `recepcion_bienes` | igual que `pago` si no hay acta separada |
| `finiquito` | último día hábil del mes del pago |

Marcar toda fecha inferida con `// INFERIDA — verificar` en comentario.

---

## Horas por defecto

```json
"horas": {
  "acto_inicio":          "10:00",
  "cierre_cotizaciones":  "10:00",
  "cierre_acto_apertura": "11:00",
  "recepcion_bienes":     "10:00",
  "finiquito":            "10:00"
}
```

Usar estos valores por defecto. El usuario los ajustará si es necesario.

---

## Proceso paso a paso

### Paso 1 — Inventario de documentos recibidos

Listar qué documentos reconoce en los archivos subidos:
- ODC (Orden de Compra)
- SEP (Solicitud de Ejecución Presupuestaria)
- Orden de Pago (CXP)
- Movimiento de Banco
- Comprobante BDV
- Comprobante de Retención IVA
- Comprobante de Retención Timbre Fiscal
- Cálculo de Retenciones
- Factura del proveedor
- Cotizaciones (cuántas y de quiénes)

Indicar cuáles faltan y qué campos quedarán vacíos o inferidos como consecuencia.

### Paso 2 — Extracción y mapeo

Extraer datos documento por documento siguiendo el mapa de la sección anterior.
Prioridad cuando hay conflicto: **Cálculo de Retenciones > Orden de Pago > ODC > Factura**.

### Paso 3 — Validación aritmética

Verificar antes de entregar:
```
subtotal + iva == total                     (tolerancia: ±1,00 Bs.)
ret_iva + ret_1x1000 + ret_islr + ret_resp_social == total_retencion
total - total_retencion == neto_pagado       (tolerancia: ±1,00 Bs.)
```

Si hay desvío mayor a 1,00 Bs., reportarlo explícitamente y usar los valores del
**Cálculo de Retenciones** como fuente de verdad.

### Paso 4 — Entrega

Entregar:
1. **Resumen de extracción**: qué se obtuvo de qué documento, qué se infirió, qué falta.
2. **JSON completo** listo para guardar como `datos/IADEMIN-CP-XXXX-AAAA.json`.
3. **Validación aritmética**: confirmación o alerta de desvíos.
4. Instrucción final: *"Guarda este JSON en la carpeta `datos\` y ejecuta `generar.bat`."*

---

## Detección del tipo de contratación: `bien` vs `servicio`

Este campo (`expediente.tipo`) controla documentos y textos que cambian según la naturaleza del objeto contratado. **Determinarlo es el primer paso antes de extraer cualquier otro dato.**

### Señales en los documentos

| Documento | Indica BIEN | Indica SERVICIO |
|---|---|---|
| **Objeto del expediente** | "Adquisición de…", "Compra de…", "Suministro de…" | "Contratación de…", "Prestación de…", "Servicio de…" |
| **ODC / SEP** | Código de bien (ej. `VIVERES VARIOS`, `PRENDAS DE VESTIR`) | Descripción de actividad (ej. `SERVICIO DE MANTENIMIENTO`, `SERVICIO DE LIMPIEZA`) |
| **Factura** | Ítems físicos con cant./unidad (und, kg, m, pieza) | Ítems de actividad (horas, eventos, sesiones, mes, global) |
| **Acta de Recepción** (si existe) | Dice "entrega-recepción de bienes", columna "CANT. RECIBIDA" | Dice "recepción conforme de servicios", columna "CANT. EJECUTADA" |
| **Unidad de medida** | `und`, `kg`, `lt`, `m`, `caja`, `par` | `hora`, `mes`, `evento`, `global`, `visita`, `servicio` |

### Regla de decisión

```
¿El objeto contratado puede contarse como unidades físicas que se entregan?
  SÍ → tipo: "bien"
  NO → tipo: "servicio"
```

Casos ambiguos comunes:
- **Alimentos/refrigerios**: `"bien"` (se entregan físicamente como unidades contadas)
- **Mantenimiento**: `"servicio"` aunque implique repuestos
- **Impresión/papelería**: `"bien"` (producto físico entregable)
- **Consultoría/asesoría**: `"servicio"` siempre
- **Uniformes/dotación**: `"bien"` siempre

### Diferencias en el expediente generado

| Elemento | `tipo: "bien"` | `tipo: "servicio"` |
|---|---|---|
| **Acta de Recepción (4.9)** | "ACTA DE RECEPCIÓN DE BIENES" · N° ARB-… | "ACTA DE RECEPCIÓN DE SERVICIOS" · N° ARS-… |
| **Tabla del acta** | Columna: "CANT. RECIBIDA" | Columna: "CANT. EJECUTADA" |
| **Declaración de conformidad** | "…bienes descritos fueron recibidos…" | "…servicios descritos fueron prestados…" |
| **Finiquito: declaratoria** | "…habiendo entregado N unidades…" | "…habiendo prestado los servicios de…" |
| **Pliego: cláusula 6** | "Entrega: plazo en días hábiles…" | "Lugar de prestación: sede del ente…" |
| **Quién entrega en firma** | "QUIEN ENTREGA (PROVEEDOR)" | "QUIEN PRESTA EL SERVICIO (PROVEEDOR)" |

### En el JSON

```json
"expediente": {
  "tipo": "bien",      ← para adquisición de bienes físicos
  // o
  "tipo": "servicio",  ← para contratación de servicios
}
```

Si no hay documento suficiente para determinarlo con certeza, **preguntar al usuario** antes de poblar el JSON. No asumir.



Extraído de los PDFs reales adjuntos en la sesión de creación del skill:

```
ODC:        ODC-00000000031  /  09/12/2025   Proveedor: CORPORACION PLANETA 8, C.A.  RIF: J-50303674-5
SEP:        SEP-00000000084  /  09/12/2025
CXP:        CXP-00000000217  /  12/12/2025
Mov. Banco: CO0000000000236  /  23/12/2025   Banco de Venezuela  Cta: 0102076220000053549
BDV ref:    53273729         Lote: 38965724
Ret. IVA:   C-200130105
Ret. Timbre: 2025120000001
Factura:    N° 000001  Control: 00-000001  Fecha: 12/12/2025
Subtotal:   126.466,55 Bs.
IVA 16%:     20.234,65 Bs.
Total:      146.701,20 Bs.
Ret. IVA:    15.175,99 Bs.   (75% del IVA)
Ret. 1x1000:    126,47 Bs.   (0,1% del subtotal)
Total ret:   15.302,46 Bs.
Neto pagado:131.398,75 Bs.
```

Ítems (de la Factura / ODC):
```
1. Batidos         20 und  @ 798,98   = 15.979,60
2. Almuerzos       20 und  @ 3.769,91 = 75.398,20  [cotización adjudicada: 3.769,91]
3. Desayunos       15 und  @ 1.739,29 = 26.089,35
4. Jugos Naturales 15 und  @   599,96 =  8.999,40
                                  Subtotal: 126.466,55
```

Cotizaciones identificadas:
- **Corporación Planeta 8, C.A.** → adjudicada (menor precio), real: true
- **El Dato, Lunchería KMJC, C.A.** RIF: 316588335 → no adjudicada, real: true
- **Alimentos Aroly C.A.** J-29906170-0 → no adjudicada, real: true

---

## Estructura exacta del JSON — campos requeridos por `generar_maestro.js`

> ⚠️ **CRÍTICO**: estos nombres de campo son literales. El motor falla silenciosamente si se usan
> nombres distintos (e.g. `num` en lugar de `n`, `cantidad` en lugar de `cant`). Copiar exactamente.

### Array `items[]` — campos obligatorios

```json
"items": [
  {
    "n":          1,               // ← número de ítem (entero). NO usar "num" ni "numero"
    "desc":       "DESAYUNOS",     // ← descripción corta. NO usar "descripcion"
    "cant":       15,              // ← cantidad. NO usar "cantidad"
    "um":         "UND",           // ← unidad de medida. NO usar "unidad"
    "costo":      1739.29,         // ← precio unitario del adjudicado
    "desc_larga": "Desayuno completo (15 unidades)"  // ← spec técnica. OBLIGATORIO aunque sea breve
  }
]
```

### Campos de nivel raíz — fuera de cualquier bloque

```json
{
  "iva_pct": 16,          // ← SIEMPRE en la raíz. NO dentro de "expediente". El motor lo lee como d.iva_pct
  "expediente": { ... },
  "ente": { ... },
  "financiero": { ... },
  "items": [ ... ],
  "proveedores": [ ... ],
  "firmantes": { ... }
}
```

### Bloque `financiero` — campos obligatorios incluyendo moneda

```json
"financiero": {
  "subtotal":          0.00,
  "iva":               0.00,
  "total":             0.00,
  "ret_iva":           0.00,
  "ret_1x1000":        0.00,
  "ret_islr":          0.00,
  "ret_resp_social":   0.00,
  "total_retencion":   0.00,
  "neto_pagado":       0.00,
  "moneda_cotizacion": "Bs.",   // ← OBLIGATORIO. El motor lo muestra en portada y pliego
  "moneda_pago":       "Bs."    // ← OBLIGATORIO
}
```

### Errores comunes que producen `undefined` en el expediente Word

| Error | Síntoma | Corrección |
|---|---|---|
| `num` en lugar de `n` | Columna ÍTEM muestra `undefined` | Usar `n` |
| `descripcion` en lugar de `desc` | Columna DESCRIPCIÓN muestra `undefined` | Usar `desc` |
| `cantidad` en lugar de `cant` | Columna CANT. muestra `undefined` | Usar `cant` |
| `unidad` en lugar de `um` | Columna U/M muestra `undefined` | Usar `um` |
| `desc_larga` ausente | Columna ESPECIFICACIONES muestra `undefined` | Agregar `desc_larga` |
| `iva_pct` dentro de `expediente` | Cálculo de totales en cuadro comparativo es 0 | Mover a raíz |
| `moneda_cotizacion` ausente en `financiero` | Portada y pliego muestran `undefined` | Agregar a `financiero` |

---

## Notas de campo

- El campo `designacion_admin` en `fechas` puede quedar vacío si el documento fue eliminado del expediente.
- `ret_resp_social` e `ret_islr` suelen ser `0` en IADEMIN; confirmar en el Cálculo de Retenciones.
- La `moneda_cotizacion` puede ser `"Bs."` o `"USD"` según la cotización; verificar en la ODC.
- Si la ODC dice `"Fuente Financiamiento: -- -"` (en blanco), preguntar al usuario o dejar vacío.
- El campo `cuentas[]` se toma del **Detalle de Presupuesto** de la ODC o la SEP.

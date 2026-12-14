# -*- coding: utf-8 -*-
"""
Plantilla de instructivo. Copie este archivo a su carpeta de trabajo, ajuste RUTAS y
reemplace los textos marcados con «...». Escriba con tildes (archivo UTF-8).
Ejecute:  python plantilla_instructivo.py
"""
import os, sys

# ---------------------------------------------------------------- RUTAS
SKILL_SCRIPTS = r"«ruta a la skill»/scripts"          # carpeta scripts/ de la skill instructivo-herramientas
CAPTURAS = r"«carpeta de capturas»"                    # salida de export_capturas.py
SALIDA = r"«carpeta de la herramienta»/Instructivo - «Nombre».pdf"
sys.path.insert(0, SKILL_SCRIPTS)
from instructivo_lib import Instructivo
from reportlab.platypus import CondPageBreak
from diagramas_lib import *          # Ruta, Flujo, Decision, MapaCarpeta, Matriz, Semaforo, Pasos, Union, DocumentoAFormulario...

def cap(nombre):  # ruta a una captura
    return os.path.join(CAPTURAS, nombre)

doc = Instructivo(
    SALIDA,
    titulo="Instructivo de uso",
    subtitulo="«Nombre de la herramienta»",
    linea3="«Versión X.Y  -  base normativa o descripción corta»",
    encabezado="Instructivo - «Nombre de la herramienta»",
    pie="«Descargo breve, p. ej.: Los cálculos son aproximaciones de apoyo, no vinculantes.»",
    color="#1F3864",
)

# Diagramas: dg(Ruta([...])) inserta el diagrama con un espacio debajo.
# salto_si(12) antes de un título cuyo diagrama mide ~12 cm evita que el título quede suelto al pie.
# Catálogo de diagramas: ejecute assets/ejemplo_diagramas.py.
dg = lambda f: (doc.story.append(f), doc.espacio(10))
salto_si = lambda alto_cm: doc.story.append(CondPageBreak(alto_cm * cm))

# ================================================================ PORTADA
doc.portada(
    "<b>Guía completa paso a paso</b> para «qué permite hacer la herramienta y para quién».",
    tabla=(["Archivo de la herramienta", "Contenido de este instructivo"],
           [["«archivo.xlsx»", "«nº hojas, nº fórmulas, compatibilidad, macros sí/no»"],
            ["Este documento", "Explica cada hoja, qué llenar en cada celda, cómo se calcula cada resultado, un ejemplo resuelto, escenarios frecuentes y solución de problemas."]],
           [6.2, 10.8]),
    aviso="«Descargo: resultados de apoyo; datos de ejemplo ilustrativos; no sustituye asesoría profesional.»",
)
doc.indice()

# ================================================================ 1. QUÉ ES
doc.h1("1. Qué es esta herramienta y qué calcula")
doc.p("«Párrafo: convierte X en Y. Origen y versión.»")
doc.h2("1.0 La ruta de trabajo")
doc.p("«El instructivo sigue este recorrido; cada parada es un capítulo.»")
dg(Ruta([("«Punto de partida»", "«detalle»", "naranja"), ("«Paso 2»", "«detalle»", "azul"),
         ("«Paso 3»", "«detalle»", "verde"), ("«Resultado final»", "«detalle»", "rojo")]))
doc.h2("1.1 Qué calcula")
doc.tabla(["Módulo", "Qué obtiene", "Base"],
          [["«Módulo»", "«Resultado que produce»", "«Norma o criterio»"]],
          [4.0, 9.5, 3.5], primera_negrita=True)
doc.h2("1.2 Qué NO calcula")
doc.bullets(["«Límite 1 y cómo suplirlo»", "«Límite 2»"])
doc.caja("importante", "«Concepto que más confunde al usuario.»")

# ================================================================ 2. ANTES DE EMPEZAR
doc.h1("2. Antes de empezar")
doc.h2("2.1 Requisitos")
doc.bullets(["«Programa y versión»", "«Macros sí/no»", "«Configuración regional: fechas dd/mm/aaaa, coma decimal»", "«Haga una copia por caso»"])
doc.h2("2.2 Información que debe reunir")
doc.tabla(["Dato", "Dónde se consigue", "Dónde se carga"],
          [["«Dato»", "«Documento de origen»", "«Hoja, celda»"]],
          [6.0, 6.5, 4.5])
doc.h2("2.3 Conceptos clave")
doc.tabla(["Término", "Significado dentro de la herramienta"],
          [["«Término»", "«Definición operativa»"]],
          [4.6, 12.4], primera_negrita=True)

# ================================================================ 3. ESTRUCTURA
doc.h1("3. Estructura del libro y reglas de uso")
doc.h2("3.1 Mapa de hojas")
doc.tabla(["Hoja", "Función", "Qué debe hacer usted"],
          [["«Hoja»", "«Para qué sirve»", "«Llenar / Verificar / Solo consultar»"]],
          [3.3, 8.7, 5.0], primera_negrita=True)
doc.h2("3.2 Código de colores")
doc.leyenda_colores([
    ("Azul sobre amarillo", "#FFF2CC", "#0000FF", "Dato que usted carga o confirma."),
    ("Negro sin relleno", None, None, "Fórmula. No modificar."),
    ("<b>Negro sobre verde</b>", "#E2EFDA", None, "Resultado clave."),
])
doc.h2("3.3 Reglas de oro")
doc.pasos(["<b>«Regla»</b> «y su porqué».", "<b>«Regla»</b> «y su porqué»."])

# ================================================================ 4. FLUJO
doc.h1("4. Flujo recomendado")
doc.tabla(["Paso", "Hoja", "Acción", "Tiempo aprox."],
          [["1", "«Hoja»", "«Acción»", "«5 min»"]],
          [1.4, 3.0, 10.0, 2.6])
doc.caja("consejo", "«Atajo que ahorra trabajo, p. ej. plantilla maestra.»")

# ================================================================ 5+. UNA SECCIÓN POR HOJA
doc.h1("5. Hoja «Nombre»")
doc.p("«Qué es y si hay que llenar algo.»")
doc.imagen(cap("img_«Hoja»_0.png"), "«Hoja X con el ejemplo cargado: qué se ve.»", maxw=14.5, maxh=16)
doc.h2("5.1 Datos que debe ingresar")
doc.tabla(["Celda", "Campo", "Qué ingresar", "Observaciones"],
          [["«C9»", "«Campo»", "«Qué escribir»", "«Para qué se usa / validación»"]],
          [1.3, 3.8, 6.4, 5.5], primera_negrita=True)
doc.h2("5.2 Cómo se calcula")
doc.tabla(["Línea", "Fórmula", "Ejemplo"],
          [["«Resultado»", "«Fórmula en palabras»", "«Cuenta con cifras reales»"]],
          [5.4, 6.4, 5.2])
doc.caja("atencion", "«Error típico y cómo evitarlo.»")
doc.caja("referencia", "«Norma o criterio técnico que respalda el cálculo.»")

# ================================================================ EJEMPLO RESUELTO
doc.h1("«N». Ejemplo resuelto completo")
doc.h2("«N».1 Datos de entrada")
doc.tabla(["Dato", "Valor"], [["«Dato»", "«Valor»"]], [4.0, 13.0], primera_negrita=True)
doc.h2("«N».2 «Resultado intermedio»")
doc.code("«Concepto»       = «A» / «B»        = «cifra»\n«Concepto 2»     = «C» x «D» / 360  = «cifra»")
doc.h2("«N».3 Totales")
doc.tabla(["Concepto", "Monto"], [["«Concepto»", "«cifra»"], ["<b>TOTAL</b>", "<b>«cifra»</b>"]], [12.0, 5.0])

# ================================================================ ESCENARIOS, PROBLEMAS, CIERRE
doc.h1("«N». Escenarios frecuentes")
doc.tabla(["Situación", "Qué hacer en la herramienta", "Resultado esperado"],
          [["«Situación»", "«Acción»", "«Resultado»"]],
          [4.6, 6.6, 5.8], primera_negrita=True)
doc.h1("«N». Solución de problemas")
doc.tabla(["Síntoma", "Causa probable", "Solución"],
          [["Todo da cero", "«Causa»", "«Solución»"]],
          [4.2, 6.2, 6.6], primera_negrita=True)
doc.h1("«N». Buenas prácticas y mantenimiento")
doc.bullets(["<b>Plantilla maestra:</b> «...»", "<b>Actualice</b> «parámetros que cambian»."])
doc.h2("«N».1 Lista de verificación")
doc.checklist(["«Verificación 1»", "«Verificación 2»"])

print("PDF generado:", doc.construir())

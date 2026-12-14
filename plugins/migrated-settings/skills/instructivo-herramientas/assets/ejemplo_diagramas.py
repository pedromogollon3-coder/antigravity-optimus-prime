# -*- coding: utf-8 -*-
"""
Muestrario de diagramas_lib: un ejemplo de cada diagrama listo + uno a medida.
Ejecútelo para ver el catálogo:  python ejemplo_diagramas.py  -> ejemplo_diagramas.pdf
Los textos vienen del instructivo de Expedientes de Contratación (noviembre 2026), que es el
modelo de referencia de esta skill: copie el que necesite y cambie los textos.
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "scripts"))
from reportlab.platypus import SimpleDocTemplate, Spacer, Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from diagramas_lib import *

# 1. Ruta: el recorrido que ordena todo el instructivo (un capítulo por parada)
ruta = Ruta([("Tengo las cotizaciones", "PDF o papel de cada proveedor", "naranja"),
             ("Abro el formulario", "doble clic en formulario.bat", "azul"),
             ("Creo el expediente", "botón + Nuevo", "turquesa"),
             ("Lleno las secciones", "de arriba hacia abajo", "morado"),
             ("Guardo y valido", "botones Guardar y Validar", "amarillo"),
             ("Genero", "botón Generar expediente", "verde"),
             ("Reviso e imprimo", "el Word con todos los documentos", "rojo")])

# 2. Flujo: proceso corto en fila
flujo = Flujo([("1. Usted", "Doble clic en formulario.bat", "naranja"),
               ("2. Ventana negra", "Se abre el motor. NO la cierre mientras trabaja.", "gris"),
               ("3. Navegador", "Se abre solo el formulario listo para usar.", "azul")],
              aviso="Para terminar: cierre el navegador y luego la ventana negra.", color_aviso="gris")

# 3. Decisión con dos caminos que se reúnen
decision = Decision("Tengo las cotizaciones en la mano", "¿Son muchos ítems o muchos PDF?",
                    no=("Camino A: sin skill", "Usted teclea los datos en el formulario.", "verde"),
                    si=("Camino B: con skill", "El skill extrae los datos de los PDF.", "morado"),
                    final="Abrir en el FORMULARIO, revisar, validar y generar",
                    nota_centro="Los dos caminos terminan en el mismo lugar")

# 4. Mapa de carpeta con etiquetas de uso
mapa = MapaCarpeta("EXPEDIENTES\\", [
    ("formulario.bat", "Abre el formulario en el navegador", "USO DIARIO", "verde"),
    ("datos\\", "Sus expedientes guardados", "SE LLENA SOLO", "amarillo"),
    ("organizaciones\\", "Perfil del ente", "CONFIGURAR UNA VEZ", "azul"),
    ("motor\\", "El programa por dentro", "NO TOCAR", "rojo")])

# 5. Matriz de estados
matriz = Matriz([("Presentó oferta", "verde"), ("Invitado, no presentó oferta", "gris"), ("Oferta descalificada", "rojo")],
                [("Lleva precios", [1, 0, 1]), ("Recibe carta de invitación", [1, 1, 1]),
                 ("Compite en el cuadro comparativo", [1, 0, 0]), ("Exige escribir un motivo", [0, 0, 1])],
                nota="Ejemplo: en qué documentos aparece cada tipo de proveedor.")

# 6. Semáforo de validación
semaforo = Semaforo("Pulsa VALIDAR", [
    ("VERDE", "«Validación superada»", "Todo cuadra. Puede generar.", "verde"),
    ("AMARILLO", "Líneas con •  (avisos)", "Léalos: NO impiden generar.", "amarillo"),
    ("ROJO", "Líneas con X  (errores)", "Corrija el dato y valide otra vez.", "rojo")], bucle="corregir y volver a validar")

# 7. Pasos verticales con quién lo hace
pasos = Pasos([("Datos del expediente", "objeto, fuente, tipo", "Usted", "azul"),
               ("Bloque financiero", "IVA, retenciones, neto", "Automático", "verde"),
               ("Firmantes", "ya vienen del perfil", "Ya viene lleno", "morado")])

# 8. Unión de dos fuentes
union = Union(("Perfil: UNA vez", "Ente, RIF, firmantes, membrete", "morado"),
              ("Expediente: uno por compra", "Ítems, proveedores, fechas", "amarillo"),
              ("Motor", "Une los dos", "azul"), ("Word", "Todos los documentos", "verde"),
              nota="Si el expediente trae un dato que también está en el perfil, manda el expediente.")

# 9. Documento de origen -> campos de destino
doc_form = DocumentoAFormulario(
    [("PAPELERÍA EL LÁPIZ, C.A.", 11, True), ("RIF: J-40123456-7", 8, False), ("COTIZACIÓN N° COT-0458", 10, True),
     ("Fecha: 06/03/2026", 8, False), ("Resma papel bond   20 x 650,00", 8, False), ("TOTAL   42.920,00", 8.5, True),
     ("Banco de Venezuela 0102-...", 8, False)],
    [(0, "Razón social y RIF", "azul"), (2, "N° y fecha de cotización", "turquesa"), (4, "Precio unitario de cada ítem", "verde"),
     (5, "No se copia: se calcula solo", "amarillo"), (6, "Banco y cuenta", "morado")],
    titulo_destino="Dónde va en el formulario", pie="(cotización ficticia)")


# 10. Diagrama A MEDIDA: herede de Diagrama y dibuje con las primitivas
class TresCajas(Diagrama):
    alto = 3.2 * cm

    def dibujar(self, c):
        self.caja(0, 0.4 * cm, 4.5 * cm, 2.2 * cm, "Texto que se parte solo en varias líneas", titulo="Caja con título",
                  fondo=CELESTE, borde=AZUL2)
        self.circulo(7.2 * cm, 1.5 * cm, 0.6 * cm, "1")
        self.rombo(9.5 * cm, 0.3 * cm, 3.6 * cm, 2.4 * cm, "¿Decisión?")
        self.flecha([(4.5 * cm, 1.5 * cm), (6.5 * cm, 1.5 * cm)], texto="rótulo")
        self.flecha([(7.8 * cm, 1.5 * cm), (9.5 * cm, 1.5 * cm)], color=VERDE)
        self.check(14.5 * cm, 1.5 * cm); self.equis(15.8 * cm, 1.5 * cm)
        self.etiqueta(ANCHO, 2.6 * cm, "ETIQUETA", ROJO)


if __name__ == "__main__":
    st = getSampleStyleSheet()["Heading3"]
    fl = []
    for nombre, d in [("Ruta", ruta), ("Flujo", flujo), ("Decision", decision), ("MapaCarpeta", mapa), ("Matriz", matriz),
                      ("Semaforo", semaforo), ("Pasos", pasos), ("Union", union), ("DocumentoAFormulario", doc_form),
                      ("Diagrama a medida (primitivas)", TresCajas())]:
        fl += [Paragraph(nombre, st), d, Spacer(1, 0.8 * cm)]
    salida = os.path.join(os.getcwd(), "ejemplo_diagramas.pdf")
    SimpleDocTemplate(salida, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm).build(fl)
    print("Muestrario:", salida)

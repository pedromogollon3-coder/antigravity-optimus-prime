# -*- coding: utf-8 -*-
"""
diagramas_lib.py — Diagramas vectoriales a color para los instructivos (cajas, flechas, rombos,
círculos numerados, marcas ✓/✗). Cada diagrama es un Flowable de reportlab: se inserta con

    from diagramas_lib import *
    doc.story.append(Ruta([...])); doc.espacio(10)

Son vectoriales (nítidos a cualquier zoom), usan las mismas fuentes que instructivo_lib y miden
17 cm de ancho (A4 con márgenes de 2 cm).

DIAGRAMAS LISTOS (parametrizables):
  Ruta(pasos)                 Recorrido numerado en zigzag (el "mapa" del instructivo).
  Flujo(cajas, aviso=None)    Cajas en fila unidas por flechas (proceso corto de 2-5 pasos).
  Decision(...)               Pregunta en rombo con dos caminos SÍ/NO que se reúnen al final.
  MapaCarpeta(raiz, items)    Árbol de una carpeta con descripción y etiqueta de color por elemento.
  Matriz(columnas, filas)     Tabla de ✓/✗ con cabeceras de color (estados vs. dónde aparecen).
  Semaforo(accion, luces)     Resultado de una validación en verde/amarillo/rojo con bucle de corrección.
  Pasos(secciones)            Lista vertical numerada con etiqueta de quién lo hace (Usted/Automático).
  Union(a, b, centro, final)  Dos fuentes que se combinan en un proceso y producen un resultado.
  DocumentoAFormulario(...)   Un documento de origen con flechas hacia los campos donde va cada dato.

PARA UN DIAGRAMA A MEDIDA: herede de Diagrama, fije `alto` y escriba dibujar(c) con las
primitivas caja(), flecha(), rombo(), circulo(), texto(), check(), equis(). Coordenadas en puntos,
origen abajo a la izquierda; use `cm` para medir. Ejemplos completos en assets/ejemplo_diagramas.py.

Colores: pares (fuerte, claro) — AZUL, VERDE, NARANJA, ROJO, AMARILLO, MORADO, GRIS, TURQ.
Convención sugerida: verde = uso diario / correcto; amarillo = se llena solo / aviso; azul =
configurar; rojo = no tocar / error; morado = viene del perfil o de otra fuente; gris = opcional.
"""
import math
from reportlab.platypus import Flowable
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase.pdfmetrics import stringWidth
from instructivo_lib import F_N, F_B

H = colors.HexColor
AZUL, AZUL2, CELESTE = H("#1F3864"), H("#2E5FA3"), H("#D6E4F7")
VERDE, VERDEC = H("#2B8A3E"), H("#D3F9D8")
NARANJA, NARANJAC = H("#E8590C"), H("#FFE8CC")
ROJO, ROJOC = H("#C92A2A"), H("#FFE3E3")
AMARILLO, AMARILLOC = H("#E67700"), H("#FFF3BF")
MORADO, MORADOC = H("#6741D9"), H("#E5DBFF")
GRIS, GRISC = H("#495057"), H("#F1F3F5")
TURQ, TURQC = H("#0C8599"), H("#C5F6FA")
OSCURO, LINEA = H("#212529"), H("#ADB5BD")
ANCHO = 17 * cm

# Paleta por nombre, para pasar colores como texto: ("verde", ...) -> (fuerte, claro)
PALETA = {"azul": (AZUL2, CELESTE), "verde": (VERDE, VERDEC), "naranja": (NARANJA, NARANJAC), "rojo": (ROJO, ROJOC),
          "amarillo": (AMARILLO, AMARILLOC), "morado": (MORADO, MORADOC), "gris": (GRIS, GRISC), "turquesa": (TURQ, TURQC)}
CICLO = ["naranja", "azul", "turquesa", "morado", "amarillo", "verde", "rojo", "gris"]


def color(nombre):
    """'verde' -> (fuerte, claro). Acepta también una tupla de colores ya hecha."""
    return nombre if isinstance(nombre, tuple) else PALETA[nombre]


def partir(texto, fuente, tam, ancho):
    """Parte un texto en líneas que caben en `ancho` puntos. Respeta los '\\n'."""
    lineas = []
    for parrafo in str(texto).split("\n"):
        actual = ""
        for pal in parrafo.split(" "):
            prueba = (actual + " " + pal).strip()
            if stringWidth(prueba, fuente, tam) <= ancho or not actual:
                actual = prueba
            else:
                lineas.append(actual); actual = pal
        lineas.append(actual)
    return lineas


class Diagrama(Flowable):
    """Base. Herede, fije `alto` (en puntos, p. ej. 8 * cm) y defina dibujar(c)."""
    alto = 8 * cm

    def wrap(self, aw, ah):
        return ANCHO, self.alto

    def draw(self):
        c = self.canv
        c.saveState(); self.c = c; self.dibujar(c); c.restoreState()

    def dibujar(self, c):
        raise NotImplementedError

    # ---------------------------------------------------------------- primitivas
    def caja(self, x, y, w, h, texto, fondo=CELESTE, borde=AZUL, tam=9, color=None, negrita=False, radio=7,
             titulo=None, tam_titulo=None, grosor=1.4, alinear="centro", sombra=True, discontinua=False, color_titulo=None):
        """Caja redondeada con título opcional (en el color del borde) y texto que se parte solo."""
        c = self.c
        if sombra:
            c.setFillColor(H("#00000018")); c.roundRect(x + 2.2, y - 2.2, w, h, radio, stroke=0, fill=1)
        c.setFillColor(fondo); c.setStrokeColor(borde); c.setLineWidth(grosor)
        if discontinua: c.setDash(4, 3)
        c.roundRect(x, y, w, h, radio, stroke=1, fill=1); c.setDash()
        lineas = []
        if titulo:
            tt = tam_titulo or tam + 1.5
            lineas += [(l, F_B, tt, color_titulo or borde) for l in partir(titulo, F_B, tt, w - 12)]
        if texto:
            fu = F_B if negrita else F_N
            lineas += [(l, fu, tam, color or OSCURO) for l in partir(texto, fu, tam, w - 12)]
        alto_txt = sum(t * 1.22 for _, _, t, _ in lineas)
        yy = y + h / 2 + alto_txt / 2
        for l, fu, t, col in lineas:
            yy -= t * 1.22
            c.setFont(fu, t); c.setFillColor(col)
            if alinear == "centro": c.drawCentredString(x + w / 2, yy + t * 0.25, l)
            else: c.drawString(x + 7, yy + t * 0.25, l)

    def circulo(self, x, y, r, texto, fondo=NARANJA, color=colors.white, tam=13):
        """Círculo con sombra y número o símbolo al centro (x, y = centro)."""
        c = self.c
        c.setFillColor(H("#00000020")); c.circle(x + 1.6, y - 1.6, r, stroke=0, fill=1)
        c.setFillColor(fondo); c.setStrokeColor(colors.white); c.setLineWidth(2); c.circle(x, y, r, stroke=1, fill=1)
        c.setFillColor(color); c.setFont(F_B, tam); c.drawCentredString(x, y - tam * 0.35, str(texto))

    def flecha(self, puntos, color=AZUL2, grosor=2.2, punta=8, discontinua=False, texto=None, tam=8,
               color_texto=None, pos_texto=0.5, dx=0, dy=4):
        """Flecha por una lista de puntos [(x,y), ...] (en codo si hay más de dos). La punta va en el último.
        `texto` pone un rótulo con fondo blanco sobre el tramo indicado por pos_texto (0 = primer tramo)."""
        c = self.c
        c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(grosor)
        if discontinua: c.setDash(5, 3)
        p = c.beginPath(); p.moveTo(*puntos[0])
        for q in puntos[1:-1]: p.lineTo(*q)
        (x1, y1), (x2, y2) = puntos[-2], puntos[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        p.lineTo(x2 - punta * 0.8 * math.cos(ang), y2 - punta * 0.8 * math.sin(ang))
        c.drawPath(p, stroke=1, fill=0); c.setDash()
        a1, a2 = ang + math.radians(152), ang - math.radians(152)
        t = c.beginPath(); t.moveTo(x2, y2)
        t.lineTo(x2 + punta * math.cos(a1), y2 + punta * math.sin(a1))
        t.lineTo(x2 + punta * math.cos(a2), y2 + punta * math.sin(a2)); t.close()
        c.drawPath(t, stroke=0, fill=1)
        if texto:
            k = max(0, min(len(puntos) - 2, int(pos_texto * (len(puntos) - 1))))
            (ax, ay), (bx, by) = puntos[k], puntos[k + 1]
            mx, my = (ax + bx) / 2 + dx, (ay + by) / 2 + dy
            w = stringWidth(texto, F_B, tam) + 8
            c.setFillColor(colors.white); c.setStrokeColor(color); c.setLineWidth(0.8)
            c.roundRect(mx - w / 2, my - 3, w, tam + 5, 3, stroke=1, fill=1)
            c.setFillColor(color_texto or color); c.setFont(F_B, tam); c.drawCentredString(mx, my, texto)

    def rombo(self, x, y, w, h, texto, fondo=AMARILLOC, borde=AMARILLO, tam=9):
        """Rombo de decisión (x, y = esquina inferior izquierda del rectángulo que lo contiene)."""
        c = self.c
        p = c.beginPath(); p.moveTo(x, y + h / 2); p.lineTo(x + w / 2, y + h); p.lineTo(x + w, y + h / 2); p.lineTo(x + w / 2, y); p.close()
        c.setFillColor(fondo); c.setStrokeColor(borde); c.setLineWidth(1.6); c.drawPath(p, stroke=1, fill=1)
        lineas = partir(texto, F_B, tam, w * 0.62)
        yy = y + h / 2 + len(lineas) * tam * 1.2 / 2
        for l in lineas:
            yy -= tam * 1.2; c.setFont(F_B, tam); c.setFillColor(OSCURO); c.drawCentredString(x + w / 2, yy + tam * 0.3, l)

    def texto(self, x, y, t, tam=9, color=GRIS, negrita=False, centro=False, ancho=None):
        """Texto suelto; con `ancho` se parte en varias líneas hacia abajo."""
        c = self.c; fu = F_B if negrita else F_N
        for i, l in enumerate(partir(t, fu, tam, ancho) if ancho else [t]):
            c.setFont(fu, tam); c.setFillColor(color)
            (c.drawCentredString if centro else c.drawString)(x, y - i * tam * 1.25, l)

    def etiqueta(self, x_der, y, texto, col, tam=7.2, alto=None):
        """Píldora de color con texto blanco, alineada a la derecha en x_der (y = centro vertical)."""
        c = self.c; alto = alto or tam * 2; w = stringWidth(texto, F_B, tam) + 12
        c.setFillColor(col); c.roundRect(x_der - w, y - alto / 2, w, alto, alto / 2, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont(F_B, tam); c.drawCentredString(x_der - w / 2, y - tam * 0.35, texto)
        return w

    def check(self, x, y, s=7, color=VERDE):
        c = self.c; c.setStrokeColor(color); c.setLineWidth(2.4); c.setLineCap(1)
        p = c.beginPath(); p.moveTo(x - s, y); p.lineTo(x - s * 0.3, y - s * 0.75); p.lineTo(x + s, y + s * 0.8)
        c.drawPath(p, stroke=1, fill=0)

    def equis(self, x, y, s=5, color=LINEA):
        c = self.c; c.setStrokeColor(color); c.setLineWidth(2); c.setLineCap(1)
        c.line(x - s, y - s, x + s, y + s); c.line(x - s, y + s, x + s, y - s)


# ===================================================================== DIAGRAMAS LISTOS
class Ruta(Diagrama):
    """Recorrido numerado en zigzag. pasos: [(titulo, subtitulo, 'color'|None), ...] (3 a 8 pasos).
    Ideal al inicio del instructivo: 'el manual sigue este orden'."""

    def __init__(self, pasos, por_fila=None):
        super().__init__()
        self.pasos = [(t, s, color(col or CICLO[i % len(CICLO)])[0]) for i, (t, s, col) in enumerate(pasos)]
        n = len(self.pasos)
        self.por_fila = por_fila or (n if n <= 4 else math.ceil(n / 2))
        self.filas = math.ceil(n / self.por_fila)
        self.alto = (2.2 + 3.6 * self.filas) * cm

    def dibujar(self, c):
        k = self.por_fila; paso_x = (ANCHO - 2.8 * cm) / max(1, k - 1)
        pos = []
        for i in range(len(self.pasos)):
            fila, col = divmod(i, k)
            if fila % 2 == 1: col = k - 1 - col           # zigzag
            pos.append((1.4 * cm + col * paso_x, self.alto - 1.4 * cm - fila * 3.6 * cm))
        for (x1, y1), (x2, y2) in zip(pos, pos[1:]):
            if y1 == y2:
                d = 1 if x2 > x1 else -1
                self.flecha([(x1 + d * 22, y1), (x2 - d * 24, y2)], color=LINEA, grosor=3)
            else:
                lado = 1 if x1 > ANCHO / 2 else -1
                xb = x1 + lado * 1.3 * cm
                self.flecha([(x1 + lado * 22, y1), (xb, y1), (xb, y2), (x2 + lado * 24, y2)], color=LINEA, grosor=3)
        for i, ((x, y), (t, s, col)) in enumerate(zip(pos, self.pasos)):
            self.circulo(x, y, 20, i + 1, fondo=col, tam=16)
            self.texto(x, y - 34, t, tam=9.5, color=col, negrita=True, centro=True)
            if s: self.texto(x, y - 46, s, tam=8, color=GRIS, centro=True, ancho=min(3.6 * cm, paso_x - 6))


class Flujo(Diagrama):
    """Cajas en fila con flechas. cajas: [(titulo, texto, 'color'), ...] (2 a 5).
    aviso: texto opcional en una caja roja debajo (p. ej. qué hacer si falla)."""

    def __init__(self, cajas, aviso=None, alto_caja=2.6, color_aviso="rojo"):
        super().__init__()
        self.cajas, self.aviso, self.hc, self.col_aviso = cajas, aviso, alto_caja * cm, color_aviso
        self.alto = self.hc + (2.6 if aviso else 1.0) * cm

    def dibujar(self, c):
        n = len(self.cajas); gap = 0.75 * cm; w = (ANCHO - gap * (n - 1)) / n
        y = self.alto - self.hc - 0.3 * cm
        xs = [i * (w + gap) for i in range(n)]
        for x, (t, s, col) in zip(xs, self.cajas):
            f, cl = color(col); self.caja(x, y, w, self.hc, s, titulo=t, fondo=cl, borde=f, tam=8.4)
        for i in range(n - 1):
            self.flecha([(xs[i] + w, y + self.hc / 2), (xs[i + 1], y + self.hc / 2)], color=color(self.cajas[i + 1][2])[0])
        if self.aviso:
            f, cl = color(self.col_aviso)
            self.caja(ANCHO * 0.2, 0.1 * cm, ANCHO * 0.6, 1.2 * cm, self.aviso, fondo=cl, borde=f, tam=8, sombra=False)


class Decision(Diagrama):
    """Inicio -> rombo -> dos caminos -> final común.
    no=(titulo, texto, 'color'), si=(titulo, texto, 'color'); etiquetas de las ramas configurables."""

    def __init__(self, inicio, pregunta, no, si, final, etiqueta_no="NO", etiqueta_si="SÍ", nota_centro=None):
        super().__init__()
        self.inicio, self.pregunta, self.no, self.si, self.final = inicio, pregunta, no, si, final
        self.e_no, self.e_si, self.nota = etiqueta_no, etiqueta_si, nota_centro
        self.alto = 10.2 * cm

    def dibujar(self, c):
        W = ANCHO
        self.caja(W / 2 - 3 * cm, self.alto - 1.5 * cm, 6 * cm, 1.2 * cm, self.inicio, fondo=NARANJAC, borde=NARANJA, negrita=True, tam=9.5)
        ry = self.alto - 4.5 * cm
        self.rombo(W / 2 - 3.2 * cm, ry, 6.4 * cm, 2.4 * cm, self.pregunta)
        self.flecha([(W / 2, self.alto - 1.5 * cm), (W / 2, ry + 2.4 * cm)])
        by = ry - 2.6 * cm; bx = 0.2 * cm; sx = W - 5.6 * cm
        for (x, (t, s, col), lado, et) in [(bx, self.no, -1, self.e_no), (sx, self.si, 1, self.e_si)]:
            f, cl = color(col)
            self.caja(x, by, 5.4 * cm, 1.9 * cm, s, titulo=t, fondo=cl, borde=f, tam=8.3)
            self.flecha([(W / 2 + lado * 3.2 * cm, ry + 1.2 * cm), (x + 2.7 * cm, ry + 1.2 * cm), (x + 2.7 * cm, by + 1.9 * cm)],
                        color=f, texto=et, pos_texto=0.2)
        fy = 0.35 * cm
        self.caja(W / 2 - 3.4 * cm, fy, 6.8 * cm, 1.6 * cm, self.final, fondo=CELESTE, borde=AZUL, negrita=True, tam=9)
        self.flecha([(bx + 2.7 * cm, by), (bx + 2.7 * cm, fy + 0.8 * cm), (W / 2 - 3.4 * cm, fy + 0.8 * cm)], color=color(self.no[2])[0])
        self.flecha([(sx + 2.7 * cm, by), (sx + 2.7 * cm, fy + 0.8 * cm), (W / 2 + 3.4 * cm, fy + 0.8 * cm)], color=color(self.si[2])[0])
        if self.nota:
            self.texto(W / 2, by + 0.8 * cm, self.nota, tam=8.5, color=GRIS, negrita=True, centro=True, ancho=4.8 * cm)


class MapaCarpeta(Diagrama):
    """Árbol de una carpeta. items: [(nombre, descripcion, ETIQUETA, 'color'), ...]."""

    def __init__(self, raiz, items):
        super().__init__()
        self.raiz, self.items = raiz, items
        self.alto = (1.6 + 1.12 * len(items)) * cm

    def dibujar(self, c):
        W = ANCHO; top = self.alto - 0.3 * cm; paso = 1.12 * cm; xl = 0.9 * cm
        self.caja(0, top - 1.0 * cm, 5.2 * cm, 1.0 * cm, self.raiz, fondo=AZUL, borde=AZUL, color=colors.white, negrita=True, tam=11)
        ultimo = top - 1.0 * cm - paso * len(self.items) + 0.45 * cm
        c.setStrokeColor(LINEA); c.setLineWidth(1.6); c.line(xl, top - 1.0 * cm, xl, ultimo)
        for i, (nom, que, et, col) in enumerate(self.items):
            f, cl = color(col)
            yy = top - 1.0 * cm - paso * (i + 1) + 0.45 * cm
            c.setStrokeColor(LINEA); c.line(xl, yy, xl + 0.6 * cm, yy)
            self.caja(xl + 0.6 * cm, yy - 0.4 * cm, 7.4 * cm, 0.8 * cm, nom, fondo=cl, borde=f, negrita=True, tam=8.6,
                      alinear="izq", sombra=False, grosor=1)
            self.texto(xl + 8.3 * cm, yy - 0.08 * cm, que, tam=8.4, color=H("#343A40"), ancho=4.1 * cm)
            self.etiqueta(W, yy, et, f)


class Matriz(Diagrama):
    """Matriz de ✓/✗. columnas: [(titulo, 'color'), ...]; filas: [(texto, [1,0,1]), ...]; nota opcional al pie."""

    def __init__(self, columnas, filas, nota=None, ancho_etiquetas=5.6):
        super().__init__()
        self.cols, self.filas, self.nota, self.ae = columnas, filas, nota, ancho_etiquetas * cm
        self.alto = (1.9 + 0.92 * len(filas) + (0.6 if nota else 0)) * cm

    def dibujar(self, c):
        x0 = self.ae; cw = (ANCHO - x0) / len(self.cols); top = self.alto - 0.2 * cm; rh = 0.92 * cm
        for i, (t, col) in enumerate(self.cols):
            f, _ = color(col)
            self.caja(x0 + i * cw + 3, top - 1.5 * cm, cw - 6, 1.5 * cm, t, fondo=f, borde=f, color=colors.white, negrita=True, tam=9)
        for k, (t, marcas) in enumerate(self.filas):
            yy = top - 1.5 * cm - (k + 1) * rh
            if k % 2 == 0: c.setFillColor(H("#F8F9FA")); c.rect(0, yy, ANCHO, rh, stroke=0, fill=1)
            self.texto(6, yy + rh / 2 - 3, t, tam=8.8, color=OSCURO, negrita=True)
            for i, m in enumerate(marcas):
                (self.check if m else self.equis)(x0 + i * cw + cw / 2, yy + rh / 2)
        if self.nota: self.texto(6, 0.15 * cm, self.nota, tam=7.6, color=GRIS)


class Semaforo(Diagrama):
    """Resultado de una acción en luces. luces: [(LUZ, titulo, explicacion, 'color'), ...];
    bucle: texto de la flecha discontinua que vuelve al inicio (None = sin bucle)."""

    def __init__(self, accion, luces, bucle="corregir y volver a intentar"):
        super().__init__()
        self.accion, self.luces, self.bucle = accion, luces, bucle
        self.alto = (2.4 + 2.0 * len(luces) + (1.2 if bucle else 0)) * cm

    def dibujar(self, c):
        top = self.alto
        self.caja(0, top - 1.6 * cm, 4.2 * cm, 1.3 * cm, self.accion, fondo=AMARILLOC, borde=AMARILLO, negrita=True, tam=10)
        ult = None
        for i, (luz, tit, que, col) in enumerate(self.luces):
            f, cl = color(col); yy = top - 3.6 * cm - i * 2.0 * cm; ult = yy
            c.setFillColor(f); c.circle(6.0 * cm, yy + 0.7 * cm, 0.62 * cm, stroke=0, fill=1)
            tam = 5.9 if len(luz) > 5 else 7
            c.setFillColor(colors.white); c.setFont(F_B, tam); c.drawCentredString(6.0 * cm, yy + 0.7 * cm - tam * 0.35, luz)
            self.caja(7.0 * cm, yy, 10 * cm, 1.4 * cm, que, titulo=tit, fondo=cl, borde=f, tam=8.6, alinear="izq")
            self.flecha([(2.1 * cm, top - 1.6 * cm), (2.1 * cm, yy + 0.7 * cm), (5.38 * cm, yy + 0.7 * cm)], color=f, grosor=1.8)
        if self.bucle:
            f = color(self.luces[-1][3])[0]; yr = ult
            self.flecha([(ANCHO - 0.3 * cm, yr), (ANCHO - 0.3 * cm, yr - 0.9 * cm), (2.6 * cm, yr - 0.9 * cm), (2.6 * cm, top - 1.6 * cm)],
                        color=f, discontinua=True, grosor=1.6, texto=self.bucle, pos_texto=0.5)


class Pasos(Diagrama):
    """Lista vertical numerada. secciones: [(titulo, detalle, ETIQUETA, 'color'), ...].
    Útil para 'llene las secciones en este orden' indicando quién hace cada una."""

    def __init__(self, secciones):
        super().__init__()
        self.sec = secciones; self.alto = (0.4 + 1.25 * len(secciones)) * cm

    def dibujar(self, c):
        top = self.alto - 0.2 * cm; h = 1.0 * cm; paso = 1.25 * cm
        for i, (t, s, quien, col) in enumerate(self.sec):
            f, cl = color(col); yy = top - (i + 1) * paso
            self.circulo(0.55 * cm, yy + h / 2, 0.42 * cm, i + 1, fondo=f, tam=11)
            self.caja(1.3 * cm, yy, 6.6 * cm, h, t, fondo=cl, borde=f, negrita=True, tam=9.5, alinear="izq", sombra=False)
            self.texto(8.2 * cm, yy + h / 2 - 3, s, tam=8.8, color=H("#343A40"))
            if quien: self.etiqueta(ANCHO, yy + h / 2, quien, f, tam=8, alto=h - 0.36 * cm)
            if i < len(self.sec) - 1:
                self.flecha([(0.55 * cm, yy + h / 2 - 0.42 * cm), (0.55 * cm, yy - paso + h / 2 + 0.44 * cm)], color=LINEA, grosor=1.5, punta=6)


class Union(Diagrama):
    """Dos fuentes (arriba y abajo) que se combinan (+) en un proceso y producen un resultado.
    Cada una: (titulo, texto, 'color'). nota: texto bajo el proceso."""

    def __init__(self, fuente_a, fuente_b, proceso, resultado, nota=None):
        super().__init__()
        self.a, self.b, self.p, self.r, self.nota = fuente_a, fuente_b, proceso, resultado, nota
        self.alto = 6.6 * cm

    def dibujar(self, c):
        (ta, xa, ca), (tb, xb, cb) = self.a, self.b
        fa, la = color(ca); fb, lb = color(cb)
        self.caja(0, 3.5 * cm, 6.0 * cm, 2.8 * cm, xa, titulo=ta, fondo=la, borde=fa, tam=8.4)
        self.caja(0, 0.2 * cm, 6.0 * cm, 2.8 * cm, xb, titulo=tb, fondo=lb, borde=fb, tam=8.4)
        self.circulo(7.6 * cm, 3.25 * cm, 0.55 * cm, "+", fondo=AZUL2, tam=20)
        self.flecha([(6.0 * cm, 4.9 * cm), (7.1 * cm, 3.6 * cm)], color=fa)
        self.flecha([(6.0 * cm, 1.6 * cm), (7.1 * cm, 2.9 * cm)], color=fb)
        (tp, xp, cp), (tr, xr, cr) = self.p, self.r
        fp, lp = color(cp); fr, lr = color(cr)
        self.caja(9.0 * cm, 1.9 * cm, 3.2 * cm, 2.7 * cm, xp, titulo=tp, fondo=lp, borde=fp, tam=8.4)
        self.flecha([(8.15 * cm, 3.25 * cm), (9.0 * cm, 3.25 * cm)])
        self.caja(13.3 * cm, 1.9 * cm, 3.7 * cm, 2.7 * cm, xr, titulo=tr, fondo=lr, borde=fr, tam=8.4)
        self.flecha([(12.2 * cm, 3.25 * cm), (13.3 * cm, 3.25 * cm)], color=fr)
        if self.nota: self.texto(9.0 * cm, 1.3 * cm, self.nota, tam=8.2, color=GRIS, ancho=8 * cm)


class DocumentoAFormulario(Diagrama):
    """Un documento de origen (hoja simulada) con flechas hacia los campos de destino.
    lineas: [(texto, tam, negrita), ...] que se escriben en la hoja de arriba abajo.
    destinos: [(indice_de_linea_origen, texto_destino, 'color'), ...]. titulo_destino: rótulo sobre los destinos."""

    def __init__(self, lineas, destinos, titulo_destino="Dónde va", pie=None):
        super().__init__()
        self.lineas, self.destinos, self.titulo, self.pie = lineas, destinos, titulo_destino, pie
        self.alto = max(6.0, 1.2 + 0.52 * len(lineas), 1.6 + 1.45 * len(destinos)) * cm

    def dibujar(self, c):
        x0, y0, w = 0, 0.3 * cm, 7.2 * cm; h = self.alto - 0.6 * cm; top = y0 + h
        c.setFillColor(H("#00000014")); c.rect(x0 + 3, y0 - 3, w, h, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setStrokeColor(H("#868E96")); c.setLineWidth(1); c.rect(x0, y0, w, h, stroke=1, fill=1)
        ys = []; yy = top - 0.5 * cm
        for t, tam, neg in self.lineas:
            yy -= tam * 1.45
            c.setFont(F_B if neg else F_N, tam); c.setFillColor(H("#343A40")); c.drawString(x0 + 10, yy, t); ys.append(yy + tam * 0.3)
        if self.pie:
            c.setFont(F_N, 7); c.setFillColor(H("#868E96")); c.drawString(x0 + 10, y0 + 8, self.pie)
        fx, fw = 10.6 * cm, 6.4 * cm
        n = len(self.destinos); esp = (h - 1.0 * cm) / max(1, n)
        self.texto(fx + fw / 2, top + 4, self.titulo, tam=9.5, color=AZUL, negrita=True, centro=True)
        for k, (idx, t, col) in enumerate(self.destinos):
            f, cl = color(col); cy = top - 0.6 * cm - esp * (k + 0.5)
            self.caja(fx, cy - 0.55 * cm, fw, 1.1 * cm, t, fondo=cl, borde=f, tam=8.3, negrita=True)
            self.flecha([(x0 + w - 4, ys[idx]), (fx - 4, cy)], color=f, grosor=2)


__all__ = ["Diagrama", "Ruta", "Flujo", "Decision", "MapaCarpeta", "Matriz", "Semaforo", "Pasos", "Union",
           "DocumentoAFormulario", "color", "partir", "PALETA", "ANCHO", "cm", "H",
           "AZUL", "AZUL2", "CELESTE", "VERDE", "VERDEC", "NARANJA", "NARANJAC", "ROJO", "ROJOC",
           "AMARILLO", "AMARILLOC", "MORADO", "MORADOC", "GRIS", "GRISC", "TURQ", "TURQC", "OSCURO", "LINEA"]

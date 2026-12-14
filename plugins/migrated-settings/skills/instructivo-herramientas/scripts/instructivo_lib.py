# -*- coding: utf-8 -*-
"""
instructivo_lib.py — Biblioteca para construir instructivos de uso en PDF (reportlab).

Uso mínimo:
    import sys; sys.path.insert(0, r"<ruta>/scripts")
    from instructivo_lib import Instructivo
    doc = Instructivo("salida.pdf", titulo="Instructivo de uso",
                      subtitulo="Nombre de la herramienta", linea3="Versión 1.0",
                      encabezado="Instructivo - Nombre de la herramienta")
    doc.portada("<b>Guía completa paso a paso</b> para ...")
    doc.indice()
    doc.h1("1. Qué es esta herramienta"); doc.p("Texto ...")
    doc.construir()

Escriba el texto en español CON tildes desde el principio (archivo .py en UTF-8).
Se registra Arial/DejaVu si existe, de modo que tildes, ñ, ¿ ¡ ° ≥ → funcionan. Si no
hay fuente TrueType disponible, se usa Helvetica y los símbolos fuera de WinAnsi se
reemplazan automáticamente (≥ → >=, → → ->, ✓ → OK).
"""
import os, re
from xml.sax.saxutils import escape as _esc
from PIL import Image as _PIL
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Image as RLImage, KeepTogether, NextPageTemplate, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents

# ------------------------------------------------------------------ fuentes
def _registrar_fuentes():
    """Intenta registrar una familia TrueType con Unicode completo. Devuelve (normal, negrita, cursiva, mono, unicode_ok)."""
    candidatos = [
        ("Arial", [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\ariali.ttf", r"C:\Windows\Fonts\arialbi.ttf"]),
        ("DejaVuSans", ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"]),
        ("Arial", ["/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf", "/Library/Fonts/Arial Italic.ttf", "/Library/Fonts/Arial Bold Italic.ttf"]),
    ]
    monos = [r"C:\Windows\Fonts\consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/Library/Fonts/Courier New.ttf"]
    for fam, rutas in candidatos:
        if all(os.path.exists(r) for r in rutas):
            try:
                n, b, i, bi = (fam + s for s in ("", "-Bold", "-Italic", "-BoldItalic"))
                for nombre, ruta in zip((n, b, i, bi), rutas):
                    pdfmetrics.registerFont(TTFont(nombre, ruta))
                from reportlab.lib.fonts import addMapping
                addMapping(n, 0, 0, n); addMapping(n, 1, 0, b); addMapping(n, 0, 1, i); addMapping(n, 1, 1, bi)
                mono = "Courier"
                for m in monos:
                    if os.path.exists(m):
                        pdfmetrics.registerFont(TTFont("Mono", m)); mono = "Mono"; break
                return n, b, i, mono, True
            except Exception:
                pass
    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Courier", False

F_N, F_B, F_I, F_MONO, UNICODE_OK = _registrar_fuentes()

# ---- cobertura de glifos y fuente de símbolos de respaldo
# Los iconos de botones de las apps (➖ ➕ ⟲ ✔ ⚠ ⬅ ➡ 📂 …) no existen en Arial: sin respaldo se
# imprimen como cuadros vacíos. Se usa una fuente de símbolos para esos caracteres y, si
# ninguna fuente los tiene, se reemplazan por texto y se avisa al construir.
def _cobertura(nombre):
    try:
        return set(pdfmetrics.getFont(nombre).face.charToGlyph.keys())
    except Exception:
        return None

GLIFOS = {f: _cobertura(f) for f in {F_N, F_B, F_I, F_MONO}}
F_SIM, GLIFOS_SIM = None, set()
for _ruta in [r"C:\Windows\Fonts\seguisym.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/System/Library/Fonts/Apple Symbols.ttf", "/Library/Fonts/Arial Unicode.ttf"]:
    if os.path.exists(_ruta):
        try:
            pdfmetrics.registerFont(TTFont("Simbolos", _ruta)); F_SIM = "Simbolos"; GLIFOS_SIM = _cobertura("Simbolos") or set(); break
        except Exception:
            pass

_REEMPLAZOS = {"≥": ">=", "≤": "<=", "→": "->", "←": "<-", "✓": "OK", "✔": "OK", "✗": "X", "✘": "X", "≈": "~", "×": "x",
               "➖": "-", "➕": "+", "⟲": "(restablecer)", "↩": "<-", "⬅": "<-", "➡": "->", "⚠": "(!)",
               "₀": "0", "₁": "1", "₂": "2", "²": "2", "³": "3"}
FALTANTES = set()

def _cubre(fuente, ch):
    g = GLIFOS.get(fuente)
    return g is None or ord(ch) in g

def _safe(t, fuente=None, marcado=True):
    """Garantiza que cada carácter se pueda dibujar: usa la fuente de símbolos para iconos y
    reemplaza (o elimina, avisando) lo que ninguna fuente tiene. marcado=False para texto de canvas."""
    if t is None:
        return t
    fuente = fuente or F_N
    partes = re.split(r"(<[^>]+>|&[a-zA-Z#0-9]+;)", t)
    out = []
    for k, p in enumerate(partes):
        if k % 2 == 1:
            out.append(p); continue
        buf = []
        for ch in p:
            if ord(ch) < 128 or _cubre(fuente, ch):
                buf.append(ch)
            elif ch in ("\ufe0f", "\u200d"):
                continue  # selectores de variante de emoji
            elif marcado and F_SIM and ord(ch) in GLIFOS_SIM:
                buf.append(f'<font name="{F_SIM}">{ch}</font>')
            elif ch in _REEMPLAZOS:
                buf.append(_REEMPLAZOS[ch])
            else:
                FALTANTES.add(ch)
        out.append("".join(buf))
    return "".join(out)

def _raw_o_esc(c):
    """Celdas: si traen marcado (<b>, <i>, <br/>, <font>) se usan tal cual; si no, se escapan (&, <, >)."""
    c = "" if c is None else str(c)
    if re.search(r"<(b|i|u|br|font|super|sub)\b|</(b|i|u|font|super|sub)>", c):
        return _safe(c)
    return _safe(_esc(c))


class _Story(list):
    """Lista de flowables que pega cada título al bloque siguiente (evita títulos huérfanos)."""
    def __init__(self):
        super().__init__(); self._pend = []
    def hold(self, f):
        self._pend.append(f)
    def append(self, f):
        if self._pend and not isinstance(f, (CondPageBreak, Spacer)):
            grupo = self._pend + [f]; self._pend = []
            super().append(KeepTogether(grupo))
        elif self._pend and isinstance(f, Spacer):
            self._pend.append(f)
        else:
            super().append(f)
    def flush(self):
        if self._pend:
            for f in self._pend: super().append(f)
            self._pend = []

# ------------------------------------------------------------------ estilos
def _S(name, **kw):
    base = dict(fontName=F_N, fontSize=9.5, leading=13.2, textColor=colors.black)
    base.update(kw); return ParagraphStyle(name, **base)

CAJAS = {  # tipo: (etiqueta, fondo, color de borde/etiqueta)
    "consejo":    ("CONSEJO",    "#E2EFDA", "#548235"),
    "atencion":   ("ATENCIÓN",   "#FCE4D6", "#C55A11"),
    "importante": ("IMPORTANTE", "#D9E1F2", "#1F3864"),
    "referencia": ("BASE LEGAL", "#FFF2CC", "#BF9000"),
    "ejemplo":    ("EJEMPLO",    "#EDEDED", "#595959"),
}

class Instructivo:
    def __init__(self, salida, titulo="Instructivo de uso", subtitulo="", linea3="", encabezado="",
                 pie="", color="#1F3864", tamano=A4, autor="", asunto=""):
        self.salida = salida; self.titulo = titulo; self.subtitulo = subtitulo; self.linea3 = linea3
        self.encabezado = encabezado or f"{titulo} - {subtitulo}"; self.pie = pie
        self.c = colors.HexColor(color); self.tamano = tamano; self.autor = autor; self.asunto = asunto or subtitulo
        self.story = _Story()
        self.ancho_util = (tamano[0] - 4 * cm) / cm  # en cm
        c = self.c
        self.sBody = _S("body", alignment=TA_JUSTIFY, spaceAfter=5)
        self.sH1 = _S("h1", fontName=F_B, fontSize=17, leading=21, textColor=c, spaceBefore=4, spaceAfter=8)
        self.sH2 = _S("h2", fontName=F_B, fontSize=12.5, leading=16, textColor=c, spaceBefore=10, spaceAfter=5)
        self.sH3 = _S("h3", fontName=F_B, fontSize=10.5, leading=14, textColor=colors.HexColor("#2F5496"), spaceBefore=7, spaceAfter=3)
        self.sBul = _S("bul", leftIndent=14, bulletIndent=3, spaceAfter=2.5, alignment=TA_JUSTIFY)
        self.sCell = _S("cell", fontSize=8.4, leading=10.8)
        self.sCellB = _S("cellb", fontSize=8.4, leading=10.8, fontName=F_B)
        self.sCellH = _S("cellh", fontSize=8.4, leading=10.8, fontName=F_B, textColor=colors.white)
        self.sCap = _S("cap", fontSize=8, leading=10, textColor=colors.HexColor("#595959"), fontName=F_I, alignment=TA_CENTER, spaceAfter=8)
        self.sCode = _S("code", fontName=F_MONO, fontSize=8.2, leading=11.2, leftIndent=8, backColor=colors.HexColor("#F2F2F2"), borderPadding=4, spaceAfter=6)
        self.sToc1 = _S("toc1", fontName=F_B, fontSize=10, leading=14, spaceBefore=3)
        self.sToc2 = _S("toc2", fontSize=9, leading=12, leftIndent=14)

    # -------------------------------------------------------------- bloques de texto
    def p(self, t): self.story.append(Paragraph(_safe(t), self.sBody))
    def h1(self, t):
        self.story.append(CondPageBreak(6 * cm)); par = Paragraph(_safe(t), self.sH1); par._toc = (0, t); self.story.hold(par)
    def h2(self, t):
        self.story.append(CondPageBreak(7 * cm)); par = Paragraph(_safe(t), self.sH2); par._toc = (1, t); self.story.hold(par)
    def h3(self, t):
        self.story.append(CondPageBreak(4 * cm)); self.story.hold(Paragraph(_safe(t), self.sH3))
    def bullets(self, items):
        for i in items: self.story.append(Paragraph(_safe(i), self.sBul, bulletText="•"))
    def pasos(self, items):
        for n, i in enumerate(items, 1): self.story.append(Paragraph(_safe(i), self.sBul, bulletText=f"{n}."))
    def code(self, t):
        """Fórmulas o cálculos paso a paso. Use '\n' para saltos. Líneas de máx. ~85 caracteres (si no, se cortan)."""
        t = _safe(_esc(t).replace("\n", "<br/>").replace(" ", "&nbsp;"), fuente=F_MONO)
        self.story.append(Paragraph(t, self.sCode))
    def espacio(self, h=6): self.story.append(Spacer(1, h))
    def salto(self): self.story.append(PageBreak())

    # -------------------------------------------------------------- componentes didácticos
    def caja(self, tipo, texto, etiqueta=None):
        """tipo: consejo | atencion | importante | referencia | ejemplo. 'etiqueta' cambia el rótulo (p. ej. 'REFERENCIA')."""
        lab, fondo, borde = CAJAS[tipo]
        lab = etiqueta or lab
        w1 = 2.5
        t = Table([[Paragraph(f"<b>{_safe(lab)}</b>", _S("bx", fontSize=8, textColor=colors.HexColor(borde), leading=10)),
                    Paragraph(_safe(texto), _S("bxt", fontSize=9, leading=12.2, alignment=TA_JUSTIFY))]],
                  colWidths=[w1 * cm, (self.ancho_util - w1) * cm])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(fondo)), ("LINEBEFORE", (0, 0), (0, 0), 3, colors.HexColor(borde)),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        self.story.append(t); self.espacio(6)

    def tabla(self, encabezado, filas, anchos_cm, primera_negrita=False, cebra=True):
        """anchos_cm debe sumar el ancho útil (A4 con márgenes de 2 cm = 17 cm).
        Celdas con <b>/<i> se respetan; el resto se escapa. Para fechas o montos deje columna >= 2,2 cm."""
        data = [[Paragraph(_raw_o_esc(h), self.sCellH) for h in encabezado]]
        for fila in filas:
            data.append([Paragraph(_raw_o_esc(cel), self.sCellB if (primera_negrita and k == 0) else self.sCell) for k, cel in enumerate(fila)])
        t = Table(data, colWidths=[w * cm for w in anchos_cm], repeatRows=1)
        st = [("BACKGROUND", (0, 0), (-1, 0), self.c), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFBFBF")),
              ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
        if cebra:
            st += [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F8FC")) for i in range(2, len(data), 2)]
        t.setStyle(TableStyle(st)); self.story.append(t); self.espacio(8)

    def imagen(self, ruta, pie, maxw=None, maxh=21.0):
        """Inserta una captura con marco y pie de figura. maxw/maxh en cm."""
        maxw = maxw or self.ancho_util
        w, h = _PIL.open(ruta).size
        sc = min(maxw * cm / w, maxh * cm / h)
        im = RLImage(ruta, width=w * sc, height=h * sc)
        # Imagen y pie en una sola tabla (bloque indivisible). No usar KeepTogether anidado:
        # reportlab fuerza salto de página aunque el bloque quepa y deja medias páginas en blanco.
        t = Table([[im], [Paragraph(_safe(pie), self.sCap)]], colWidths=[self.ancho_util * cm])
        t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("BOX", (0, 0), (0, 0), 0.4, colors.HexColor("#BFBFBF")),
                               ("TOPPADDING", (0, 1), (0, 1), 3), ("BOTTOMPADDING", (0, 1), (0, 1), 0)]))
        self.story.append(t)

    def leyenda_colores(self, items):
        """items: [(texto_muestra, color_fondo_hex|None, color_texto_hex|None, significado), ...]"""
        filas = []; est = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFBFBF")), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
        for i, (muestra, fondo, txt, sig) in enumerate(items):
            filas.append([Paragraph(_safe(muestra), _S(f"lc{i}", fontSize=8.5, textColor=colors.HexColor(txt) if txt else colors.black)), Paragraph(_safe(sig), self.sCell)])
            if fondo: est.append(("BACKGROUND", (0, i), (0, i), colors.HexColor(fondo)))
        t = Table(filas, colWidths=[5 * cm, (self.ancho_util - 5) * cm]); t.setStyle(TableStyle(est)); self.story.append(t); self.espacio(8)

    def checklist(self, items):
        self.tabla(["", "Verificación"], [["[  ]", i] for i in items], [1.5, self.ancho_util - 1.5], cebra=False)

    # -------------------------------------------------------------- portada e índice
    def portada(self, resumen, tabla=None, aviso=None):
        """resumen: párrafo de presentación. tabla: (encabezado, filas, anchos). aviso: texto para caja 'atencion'."""
        self.story.append(Spacer(1, 10.5 * cm))
        self.story.append(Paragraph(_safe(resumen), _S("cv", fontSize=12, leading=17, alignment=TA_JUSTIFY)))
        self.espacio(14)
        if tabla: self.tabla(*tabla, cebra=False)
        if aviso: self.caja("atencion", aviso)
        self.story.append(NextPageTemplate("cuerpo")); self.story.append(PageBreak())

    def indice(self, titulo="Contenido"):
        self.story.append(Paragraph(_safe(titulo), self.sH1))
        toc = TableOfContents(); toc.levelStyles = [self.sToc1, self.sToc2]; self.story.append(toc)
        self.story.append(PageBreak())

    # -------------------------------------------------------------- construcción
    def construir(self):
        ins = self

        class _Doc(BaseDocTemplate):
            def __init__(s, fn):
                super().__init__(fn, pagesize=ins.tamano, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                                 title=f"{ins.titulo} - {ins.subtitulo}", author=ins.autor, subject=ins.asunto)
                fr = Frame(s.leftMargin, s.bottomMargin, s.width, s.height, id="f")
                s.addPageTemplates([PageTemplate(id="portada", frames=[fr], onPage=s._portada),
                                    PageTemplate(id="cuerpo", frames=[fr], onPage=s._cuerpo)])

            def beforeDocument(s):
                s._nivel = -1

            def _portada(s, c, d):
                W, H = ins.tamano
                c.saveState(); c.setFillColor(ins.c); c.rect(0, H - 9.5 * cm, W, 9.5 * cm, stroke=0, fill=1)
                c.setFillColor(colors.white); c.setFont(F_B, 30); c.drawString(2 * cm, H - 4.2 * cm, _safe(ins.titulo, marcado=False))
                c.setFont(F_N, 16); c.drawString(2 * cm, H - 5.4 * cm, _safe(ins.subtitulo, marcado=False))
                c.setFont(F_N, 12); c.drawString(2 * cm, H - 6.4 * cm, _safe(ins.linea3, marcado=False))
                c.restoreState()

            def _cuerpo(s, c, d):
                W, H = ins.tamano
                c.saveState(); c.setStrokeColor(ins.c); c.setLineWidth(0.8); c.line(2 * cm, H - 1.5 * cm, W - 2 * cm, H - 1.5 * cm)
                c.setFont(F_N, 8); c.setFillColor(colors.HexColor("#595959"))
                c.drawString(2 * cm, H - 1.3 * cm, _safe(ins.encabezado, marcado=False))
                c.drawRightString(W - 2 * cm, 1.2 * cm, f"Página {d.page}")
                if ins.pie: c.drawString(2 * cm, 1.2 * cm, _safe(ins.pie, marcado=False))
                c.restoreState()

            def afterFlowable(s, f):
                t = getattr(f, "_toc", None)
                if t:
                    lvl, text = t; key = "h%d" % abs(hash((text, s.page)))
                    lvl = min(lvl, getattr(s, "_nivel", -1) + 1); s._nivel = lvl  # marcadores sin saltos de nivel
                    s.canv.bookmarkPage(key); s.canv.addOutlineEntry(re.sub("<[^>]+>", "", text), key, lvl, 0)
                    s.notify("TOCEntry", (lvl, _safe(text), s.page, key))

        self.story.flush()
        doc = _Doc(self.salida)
        doc.multiBuild(self.story)
        if FALTANTES:
            print("AVISO: caracteres sin glifo en ninguna fuente (se omitieron):", " ".join(sorted(FALTANTES)),
                  "-> reemplácelos por texto, p. ej. el nombre del botón.")
        return self.salida

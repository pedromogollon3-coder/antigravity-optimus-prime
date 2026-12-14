# -*- coding: utf-8 -*-
"""Inserta en un .pptx existente una diapositiva nueva clonada de otra del mismo deck,
con textos nuevos, notas del orador y numeracion de pagina corrida. Todo queda editable.

Uso:
  python insertar_diapositiva.py deck.pptx --listar          # orden de las diapositivas
  python insertar_diapositiva.py deck.pptx --listar 2        # formas, ids y textos de la diapositiva 2
  python insertar_diapositiva.py deck.pptx --spec spec.json -o salida.pptx

spec.json (los numeros de diapositiva son de ORDEN DE PRESENTACION, empezando en 1):
{
  "modelo": 2,                 # diapositiva que se clona (la de diseno mas parecido)
  "despues_de": 8,             # o "posicion": 9
  "textos": {                  # id de forma -> texto nuevo (los ids salen de --listar N)
    "3": "Titulo nuevo",                         # texto plano: va en la primera corrida
    "21": ["El 8% de ", "Bs 27.221.760.000", " ya protegido…"],   # una cadena por corrida
    "18": {"texto": "DOZAVO PROTEGIDO", "ancho": 2.28, "autoajustar": true}
  },
  "eliminar": [23],            # formas del modelo que sobran (opcional)
  "notas": "Notas del orador", # opcional
  "renumerar": true,           # corre los numeros de pagina del pie (por defecto true)
  "autoajustar": true          # reduce la letra (hasta 75 %) si un texto no cabe (por defecto true)
}
Un "\n" dentro de un texto plano crea parrafos nuevos con el mismo formato.
"""
import argparse, copy, json, math, os, random, re, sys, zipfile
from xml.sax.saxutils import escape
from lxml import etree

sys.stdout.reconfigure(encoding="utf-8")

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
}
RT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CT_SLIDE = "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"
CT_NOTES = "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"
EMU_IN, EMU_PT = 914400, 12700
FORMAS = ("sp", "grpSp", "pic", "graphicFrame", "cxnSp")
q = lambda pref, tag: "{%s}%s" % (NS[pref], tag)


# ---------------------------------------------------------------- paquete
class Paquete:
    def __init__(self, ruta):
        with zipfile.ZipFile(ruta) as z:
            self.nombres = [n for n in z.namelist() if not n.endswith("/")]
            self.datos = {n: z.read(n) for n in self.nombres}

    def xml(self, n):
        return etree.fromstring(self.datos[n])

    def poner(self, n, contenido):
        if not isinstance(contenido, bytes):
            contenido = etree.tostring(contenido, xml_declaration=True, encoding="UTF-8", standalone=True)
        if n not in self.datos:
            self.nombres.append(n)
        self.datos[n] = contenido

    def guardar(self, ruta):
        orden = ["[Content_Types].xml"] + [n for n in self.nombres if n != "[Content_Types].xml"]
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for n in orden:
                z.writestr(n, self.datos[n])


def rels_de(parte):
    d, f = parte.rsplit("/", 1)
    return f"{d}/_rels/{f}.rels"


def resolver(base, destino):
    """Ruta de parte a partir del Target de una relacion de 'base'."""
    if destino.startswith("/"):
        return destino[1:]
    partes = base.rsplit("/", 1)[0].split("/")
    for seg in destino.split("/"):
        if seg == "..":
            partes.pop()
        elif seg and seg != ".":
            partes.append(seg)
    return "/".join(partes)


def orden_diapositivas(pq):
    pres, rels = pq.xml("ppt/presentation.xml"), pq.xml("ppt/_rels/presentation.xml.rels")
    destino = {r.get("Id"): r.get("Target") for r in rels}
    lst = pres.find("p:sldIdLst", NS)
    return [resolver("ppt/presentation.xml", destino[s.get(q("r", "id"))]) for s in (lst if lst is not None else [])]


def siguiente_rid(rels_raiz):
    nums = [int(m.group(1)) for r in rels_raiz if (m := re.fullmatch(r"rId(\d+)", r.get("Id", "")))]
    return "rId%d" % (max(nums, default=0) + 1)


def agregar_rel(rels_raiz, tipo, destino):
    rid = siguiente_rid(rels_raiz)
    etree.SubElement(rels_raiz, q("rel", "Relationship"), Id=rid, Type=RT + tipo, Target=destino)
    return rid


def agregar_override(pq, parte, tipo):
    ct = pq.xml("[Content_Types].xml")
    if not any(o.get("PartName") == "/" + parte for o in ct.findall("ct:Override", NS)):
        etree.SubElement(ct, q("ct", "Override"), PartName="/" + parte, ContentType=tipo)
        pq.poner("[Content_Types].xml", ct)


# ---------------------------------------------------------------- formas y texto
def cnvpr(el):
    for hijo in el:
        if hijo.tag.startswith("{%s}nv" % NS["p"]):
            return hijo.find("p:cNvPr", NS)
    return None


def formas(contenedor, prof=0):
    """Recorre formas (incluye las de los grupos) -> (elemento, profundidad)."""
    for el in contenedor:
        if etree.QName(el).localname in FORMAS and etree.QName(el).namespace == NS["p"]:
            yield el, prof
            if etree.QName(el).localname == "grpSp":
                yield from formas(el, prof + 1)


def arbol(raiz):
    return raiz.find("p:cSld/p:spTree", NS)


def por_id(raiz, sid):
    for el, _ in formas(arbol(raiz)):
        c = cnvpr(el)
        if c is not None and c.get("id") == str(sid):
            return el
    return None


def geometria(el):
    """(x, y, ancho, alto) en EMU, reales en la diapositiva (aplica la escala de los grupos)."""
    xfrm = el.find("p:spPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = el.find("p:grpSpPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = el.find("p:xfrm", NS)
    if xfrm is None or xfrm.find("a:off", NS) is None:
        return None
    off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
    x, y, w, h = int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))
    padre = el.getparent()
    while padre is not None and etree.QName(padre).localname == "grpSp":
        gx = padre.find("p:grpSpPr/a:xfrm", NS)
        if gx is not None and gx.find("a:chExt", NS) is not None:
            go, ge = gx.find("a:off", NS), gx.find("a:ext", NS)
            co, ce = gx.find("a:chOff", NS), gx.find("a:chExt", NS)
            sx = int(ge.get("cx")) / max(int(ce.get("cx")), 1)
            sy = int(ge.get("cy")) / max(int(ce.get("cy")), 1)
            x = int(go.get("x")) + (x - int(co.get("x"))) * sx
            y = int(go.get("y")) + (y - int(co.get("y"))) * sy
            w, h = w * sx, h * sy
        padre = padre.getparent()
    return x, y, w, h


def corridas(sp):
    txb = sp.find("p:txBody", NS)
    if txb is None:
        return []
    return [r for p in txb.findall("a:p", NS) for r in p.findall("a:r", NS)]


def texto_de(el):
    return "".join(t.text or "" for t in el.iter(q("a", "t")))


def tipo_de(el):
    loc = etree.QName(el).localname
    if loc == "grpSp":
        return "grupo"
    if loc == "pic":
        return "imagen"
    if loc == "graphicFrame":
        return "tabla/grafico"
    if loc == "cxnSp":
        return "conector"
    return "texto" if texto_de(el).strip() else "forma"


# ---------------------------------------------------------------- fuentes y medicion
_IDX = None


def indice_fuentes():
    global _IDX
    if _IDX is not None:
        return _IDX
    cache = os.path.join(os.environ.get("TEMP", os.path.expanduser("~")), "insertar_diapositiva_fuentes.json")
    if os.path.exists(cache):
        try:
            _IDX = json.load(open(cache, encoding="utf-8"))
            return _IDX
        except Exception:
            pass
    _IDX = {}
    try:
        from PIL import ImageFont
    except ImportError:
        return _IDX
    dirs = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
            "/usr/share/fonts", "/Library/Fonts", "/System/Library/Fonts", os.path.expanduser("~/Library/Fonts")]
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        for raiz, _, archivos in os.walk(d):
            for f in archivos:
                if f.lower().endswith((".ttf", ".otf", ".ttc")):
                    ruta = os.path.join(raiz, f)
                    try:
                        fam, est = ImageFont.truetype(ruta, 10).getname()
                    except Exception:
                        continue
                    fam, est = fam.lower(), est.lower()
                    _IDX.setdefault(f"{fam}|{est}", ruta)
                    _IDX.setdefault(f"{fam} {est}|regular", ruta)  # "Segoe UI Black" como familia propia
    try:
        json.dump(_IDX, open(cache, "w", encoding="utf-8"))
    except Exception:
        pass
    return _IDX


def ruta_fuente(familia, negrita):
    idx, fam = indice_fuentes(), familia.lower()
    for clave in ([f"{fam}|bold", f"{fam} bold|regular"] if negrita else []) + [f"{fam}|regular", f"{fam}|normal", f"{fam}|book"]:
        if clave in idx:
            return idx[clave]
    return next((v for k, v in idx.items() if k.startswith(fam + "|")), None)


_FUENTES_ABIERTAS = {}


def ancho_pt(texto, familia, negrita, pt, spc):
    """Ancho en puntos. Usa la fuente real instalada; si no la encuentra, estima."""
    ruta = ruta_fuente(familia, negrita) if familia else None
    if ruta:
        from PIL import ImageFont
        f = _FUENTES_ABIERTAS.setdefault(ruta, ImageFont.truetype(ruta, 200))
        base = f.getlength(texto) * pt / 200
    else:
        base = len(texto) * pt * (0.6 if negrita else 0.55)
    return base + spc / 100 * len(texto)


def fuente_tema(pq):
    try:
        t = pq.xml("ppt/theme/theme1.xml")
        return (t.find(".//a:minorFont/a:latin", NS).get("typeface"), t.find(".//a:majorFont/a:latin", NS).get("typeface"))
    except Exception:
        return ("Calibri", "Calibri Light")


def props_corrida(r, tema):
    rpr = r.find("a:rPr", NS)
    sz = int(rpr.get("sz")) if rpr is not None and rpr.get("sz") else 1800
    b = rpr is not None and rpr.get("b") == "1"
    spc = int(rpr.get("spc")) if rpr is not None and rpr.get("spc") else 0
    lat = rpr.find("a:latin", NS) if rpr is not None else None
    fam = lat.get("typeface") if lat is not None else tema[0]
    if fam.startswith("+mn"):
        fam = tema[0]
    elif fam.startswith("+mj"):
        fam = tema[1]
    return fam, b, sz / 100, spc


def medir_forma(sp, tema):
    """-> (lineas, alto_necesario_pt, ancho_linea_max_pt, ancho_disp_pt, alto_disp_pt, ancho_sin_partir_pt)"""
    geo = geometria(sp)
    body = sp.find("p:txBody/a:bodyPr", NS)
    lI = int(body.get("lIns", 91440)) if body is not None else 91440
    rI = int(body.get("rIns", 91440)) if body is not None else 91440
    tI = int(body.get("tIns", 45720)) if body is not None else 45720
    bI = int(body.get("bIns", 45720)) if body is not None else 45720
    sin_ajuste = body is not None and body.get("wrap") == "none"
    disp_w = (geo[2] - lI - rI) / EMU_PT
    disp_h = (geo[3] - tI - bI) / EMU_PT
    total_h, lineas_tot, max_w, sin_partir = 0.0, 0, 0.0, 0.0
    for p in sp.findall("p:txBody/a:p", NS):
        fichas, max_sz = [], 0
        for r in p.findall("a:r", NS):
            fam, b, pt, spc = props_corrida(r, tema)
            max_sz = max(max_sz, pt)
            for tok in re.findall(r"\S+\s*|\s+", r.findtext("a:t", default="", namespaces=NS)):
                fichas.append((ancho_pt(tok, fam, b, pt, spc), ancho_pt(tok.rstrip(), fam, b, pt, spc)))
        if not max_sz:
            epr = p.find("a:endParaRPr", NS)
            max_sz = int(epr.get("sz")) / 100 if epr is not None and epr.get("sz") else 18
        sin_partir = max(sin_partir, sum(w for w, _ in fichas[:-1]) + (fichas[-1][1] if fichas else 0))
        lineas, actual = 1, 0.0
        for w, wt in fichas:
            if actual > 0 and actual + wt > disp_w and not sin_ajuste:
                lineas, actual = lineas + 1, w
            else:
                actual += w
            max_w = max(max_w, actual)
        ls = p.find("a:pPr/a:lnSpc/a:spcPts", NS)
        lp = p.find("a:pPr/a:lnSpc/a:spcPct", NS)
        alto_linea = int(ls.get("val")) / 100 if ls is not None else (int(lp.get("val")) / 100000 * 1.2 * max_sz if lp is not None else 1.2 * max_sz)
        total_h += lineas * alto_linea
        lineas_tot += lineas
    return lineas_tot, total_h, max_w, disp_w, disp_h, sin_partir


def no_cabe(m):
    lineas, alto, ancho, disp_w, disp_h, _ = m
    return ancho > disp_w * 1.01 or alto > max(disp_h * 1.15, disp_h + 2)


def escalar_letra(sp, f, originales):
    for el, sz in originales["sz"]:
        el.set("sz", str(max(100, int(round(sz * f / 50.0)) * 50)))
    for el, v in originales["ln"]:
        el.set("val", str(int(round(v * f))))


def autoajustar(sp, tema, minimo=0.75):
    originales = {"sz": [(e, int(e.get("sz"))) for e in sp.iter(q("a", "rPr"), q("a", "endParaRPr"), q("a", "defRPr")) if e.get("sz")],
                  "ln": [(e, int(e.get("val"))) for e in sp.iter(q("a", "spcPts")) if etree.QName(e.getparent()).localname == "lnSpc"]}
    f = 1.0
    while f - 0.05 >= minimo - 1e-9:
        f = round(f - 0.05, 2)
        escalar_letra(sp, f, originales)
        if not no_cabe(medir_forma(sp, tema)):
            return f
    escalar_letra(sp, 1.0, originales)
    return None


# ---------------------------------------------------------------- edicion
def poner_texto(sp, valor, sid):
    txb = sp.find("p:txBody", NS)
    if txb is None:
        raise SystemExit(f"La forma id={sid} no tiene texto (es una figura o imagen).")
    parrafos = txb.findall("a:p", NS)
    runs = corridas(sp)
    if isinstance(valor, list):
        if len(valor) != len(runs):
            actuales = [r.findtext("a:t", default="", namespaces=NS) for r in runs]
            raise SystemExit(f"id={sid} tiene {len(runs)} corridas {actuales}; el spec trae {len(valor)}.")
        for r, v in zip(runs, valor):
            r.find("a:t", NS).text = v
        return
    lineas = valor.split("\n")
    if not runs:  # parrafo vacio: crea una corrida con el formato de fin de parrafo
        p0 = parrafos[0]
        epr = p0.find("a:endParaRPr", NS)
        r = etree.Element(q("a", "r"))
        rpr = copy.deepcopy(epr) if epr is not None else etree.Element(q("a", "rPr"))
        rpr.tag = q("a", "rPr")
        r.append(rpr)
        etree.SubElement(r, q("a", "t"))
        (p0.insert(list(p0).index(epr), r) if epr is not None else p0.append(r))
        runs = [r]
    primero = runs[0]
    p0 = primero.getparent()
    primero.find("a:t", NS).text = lineas[0]
    for r in runs[1:]:
        r.getparent().remove(r)
    for br in p0.findall("a:br", NS):
        p0.remove(br)
    for p in parrafos:
        if p is not p0:
            txb.remove(p)
    ultimo = p0
    for linea in lineas[1:]:
        nuevo = copy.deepcopy(p0)
        nuevo.find("a:r/a:t", NS).text = linea
        ultimo.addnext(nuevo)
        ultimo = nuevo


def renombrar(sp, valor):
    c = cnvpr(sp)
    nombre = c.get("name", "")
    m = re.match(r"(Texto|Título|Titulo|Text|Title): ", nombre)
    if m:
        plano = valor if isinstance(valor, str) else "".join(valor)
        c.set("name", m.group(0) + " ".join(plano.split())[:40])


def notas_xml(texto):
    parrafos = "".join(f"<a:p><a:r><a:t>{escape(l)}</a:t></a:r></a:p>" for l in texto.split("\n"))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:notes xmlns:a="%s" xmlns:r="%s" xmlns:p="%s"><p:cSld><p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="sldImg" idx="2"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" sz="quarter" idx="3"/></p:nvPr></p:nvSpPr><p:spPr/>'
            '<p:txBody><a:bodyPr/><a:lstStyle/>%s</p:txBody></p:sp>'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'
            % (NS["a"], NS["r"], NS["p"], parrafos)).encode("utf-8")


def numero_pie(raiz, alto_lienzo):
    """Formas del pie cuyo texto es solo un numero (el numero de pagina escrito a mano)."""
    for el, _ in formas(arbol(raiz)):
        if etree.QName(el).localname != "sp" or el.find(".//a:fld", NS) is not None:
            continue
        t = texto_de(el).strip()
        geo = geometria(el)
        if re.fullmatch(r"\d{1,3}", t) and geo and geo[1] > 0.85 * alto_lienzo:
            yield el, t


# ---------------------------------------------------------------- comandos
def listar(pq, n=None):
    orden = orden_diapositivas(pq)
    pres = pq.xml("ppt/presentation.xml")
    sz = pres.find("p:sldSz", NS)
    W, H = int(sz.get("cx")), int(sz.get("cy"))
    if n is None:
        print(f"Lienzo {W / EMU_IN:.2f} x {H / EMU_IN:.2f} in · {len(orden)} diapositivas (orden de presentación)")
        for i, parte in enumerate(orden, 1):
            raiz = pq.xml(parte)
            textos = [texto_de(el).strip() for el, _ in formas(arbol(raiz)) if etree.QName(el).localname == "sp" and texto_de(el).strip()]
            print(f"  {i:>2}  {parte.rsplit('/', 1)[1]:<14} {' · '.join(textos[:2])[:90]}")
        return
    parte = orden[n - 1]
    raiz, tema = pq.xml(parte), fuente_tema(pq)
    print(f"Diapositiva {n} ({parte.rsplit('/', 1)[1]}) · ids para el spec; las formas dentro de un grupo van con sangría")
    for el, prof in formas(arbol(raiz)):
        c, geo = cnvpr(el), geometria(el)
        pos = f"x={geo[0] / EMU_IN:.2f} y={geo[1] / EMU_IN:.2f} ancho={geo[2] / EMU_IN:.2f} alto={geo[3] / EMU_IN:.2f}in" if geo else ""
        print(f"{'   ' * prof}  id={c.get('id'):<4} {tipo_de(el):<8} {pos}")
        if etree.QName(el).localname == "sp":
            for pi, p in enumerate(el.findall("p:txBody/a:p", NS), 1):
                for ri, r in enumerate(p.findall("a:r", NS), 1):
                    fam, b, pt, _ = props_corrida(r, tema)
                    print(f"{'   ' * prof}        [p{pi} c{ri}] {r.findtext('a:t', default='', namespaces=NS)!r} ({pt:g} pt{' negrita' if b else ''}, {fam})")


def aplicar(pq, spec):
    orden = orden_diapositivas(pq)
    total = len(orden)
    modelo_n = int(spec["modelo"])
    if not 1 <= modelo_n <= total:
        raise SystemExit(f"'modelo' debe estar entre 1 y {total}")
    pos = int(spec["posicion"]) if "posicion" in spec else int(spec.get("despues_de", total)) + 1
    if not 1 <= pos <= total + 1:
        raise SystemExit(f"La posición nueva debe estar entre 1 y {total + 1}")
    modelo = orden[modelo_n - 1]
    pres = pq.xml("ppt/presentation.xml")
    H = int(pres.find("p:sldSz", NS).get("cy"))
    tema = fuente_tema(pq)
    pos_antes = {parte: i for i, parte in enumerate(orden, 1)}

    # 1) parte nueva: copia del modelo
    usados = [int(m.group(1)) for n in pq.nombres if (m := re.fullmatch(r"ppt/slides/slide(\d+)\.xml", n))]
    nueva = f"ppt/slides/slide{max(usados) + 1}.xml"
    datos = re.sub(rb'(<p14:creationId val=")\d+', lambda m: m.group(1) + str(random.randint(10**8, 2**31 - 1)).encode(), pq.datos[modelo])
    raiz = etree.fromstring(datos)
    avisos = []

    rels = etree.fromstring(pq.datos[rels_de(modelo)]) if rels_de(modelo) in pq.datos else etree.Element(q("rel", "Relationships"))
    for r in list(rels):
        tipo = r.get("Type", "").rsplit("/", 1)[-1]
        if tipo in ("notesSlide", "comments"):
            rels.remove(r)
        elif tipo == "chart":
            avisos.append("El modelo tiene un gráfico nativo: la diapositiva nueva comparte sus datos con la original. "
                          "Si cambias los datos, cambian en ambas.")

    # 2) textos, eliminaciones y ajuste de letra
    auto_global = spec.get("autoajustar", True)
    informe = []
    for sid, valor in spec.get("textos", {}).items():
        sp = por_id(raiz, sid)
        if sp is None:
            raise SystemExit(f"No hay forma id={sid} en la diapositiva modelo {modelo_n}. Revisa con --listar {modelo_n}.")
        opciones = valor if isinstance(valor, dict) else {"texto": valor}
        contenido = opciones.get("texto", opciones.get("corridas"))
        poner_texto(sp, contenido, sid)
        renombrar(sp, contenido)
        if "ancho" in opciones:  # pulgadas reales; se convierte a la escala del grupo si hace falta
            xfrm = sp.find("p:spPr/a:xfrm", NS)
            geo_antes = geometria(sp)
            ext = xfrm.find("a:ext", NS)
            escala = geo_antes[2] / max(int(ext.get("cx")), 1)
            ext.set("cx", str(int(opciones["ancho"] * EMU_IN / escala)))
        if "sz" in opciones:
            for e in sp.iter(q("a", "rPr"), q("a", "endParaRPr")):
                e.set("sz", str(int(opciones["sz"] * 100)))
        m = medir_forma(sp, tema)
        plano = contenido if isinstance(contenido, str) else "".join(contenido)
        if no_cabe(m):
            if opciones.get("autoajustar", auto_global):
                f = autoajustar(sp, tema)
                if f:
                    informe.append(f"id={sid} {plano[:40]!r}: se partía en {m[0]} líneas ({m[5] / 72:.2f} in de texto "
                                   f"en {m[3] / 72:.2f} in) → letra al {int(round(f * 100))} %")
                    continue
            avisos.append(f"id={sid} {plano[:40]!r} NO CABE: {m[5] / 72:.2f} in de texto en un espacio de "
                          f"{m[3] / 72:.2f} x {m[4] / 72:.2f} in ({m[0]} líneas). Acorta el texto, usa \"ancho\" o abrevia la cifra.")
    for sid in spec.get("eliminar", []):
        el = por_id(raiz, sid)
        if el is None:
            raise SystemExit(f"No hay forma id={sid} para eliminar.")
        el.getparent().remove(el)
    timing = raiz.find("p:timing", NS)
    if timing is not None and (spec.get("eliminar") or spec.get("sin_animaciones")):
        raiz.remove(timing)
        informe.append("Se quitaron las animaciones heredadas del modelo (había formas eliminadas).")

    pq.poner(nueva, raiz)
    pq.poner(rels_de(nueva), rels)
    agregar_override(pq, nueva, CT_SLIDE)

    # 3) registrar en la presentación, en su posición
    prels = pq.xml("ppt/_rels/presentation.xml.rels")
    rid = agregar_rel(prels, "slide", nueva.split("ppt/", 1)[1])
    pq.poner("ppt/_rels/presentation.xml.rels", prels)
    lst = pres.find("p:sldIdLst", NS)
    nuevo_id = max([int(s.get("id")) for s in lst] + [255]) + 1
    sld = etree.Element(q("p", "sldId"), id=str(nuevo_id))
    sld.set(q("r", "id"), rid)
    lst.insert(pos - 1, sld)
    pq.poner("ppt/presentation.xml", pres)
    if "docProps/app.xml" in pq.datos:
        pq.poner("docProps/app.xml", re.sub(rb"<Slides>\d+</Slides>", b"<Slides>%d</Slides>" % (total + 1), pq.datos["docProps/app.xml"]))

    # 4) notas del orador
    if spec.get("notas"):
        maestro = next((r.get("Target") for r in prels if r.get("Type", "").endswith("/notesMaster")), None)
        if maestro is None:
            avisos.append("El deck no tiene patrón de notas: no se agregaron las notas del orador.")
        else:
            usados_n = [int(m.group(1)) for n in pq.nombres if (m := re.fullmatch(r"ppt/notesSlides/notesSlide(\d+)\.xml", n))]
            parte_n = f"ppt/notesSlides/notesSlide{max(usados_n, default=0) + 1}.xml"
            pq.poner(parte_n, notas_xml(spec["notas"]))
            nrels = etree.Element(q("rel", "Relationships"))
            etree.SubElement(nrels, q("rel", "Relationship"), Id="rId1", Type=RT + "notesMaster",
                             Target="../" + resolver("ppt/presentation.xml", maestro).split("ppt/", 1)[1])
            etree.SubElement(nrels, q("rel", "Relationship"), Id="rId2", Type=RT + "slide", Target="../slides/" + nueva.rsplit("/", 1)[1])
            pq.poner(rels_de(parte_n), nrels)
            agregar_override(pq, parte_n, CT_NOTES)
            srels = pq.xml(rels_de(nueva))
            agregar_rel(srels, "notesSlide", "../notesSlides/" + parte_n.rsplit("/", 1)[1])
            pq.poner(rels_de(nueva), srels)

    # 5) numeros de pagina escritos a mano en el pie
    cambios_num = []
    if spec.get("renumerar", True):
        pos_antes[nueva] = modelo_n
        for i, parte in enumerate(orden_diapositivas(pq), 1):
            r = pq.xml(parte)
            tocado = False
            for sp, t in numero_pie(r, H):
                if int(t) == pos_antes[parte] and int(t) != i:
                    ts = list(sp.iter(q("a", "t")))
                    ts[0].text = str(i).zfill(len(t))
                    for extra in ts[1:]:
                        extra.text = ""
                    cambios_num.append(f"{t}→{str(i).zfill(len(t))}")
                    tocado = True
            if tocado:
                pq.poner(parte, r)

    return {"nueva": nueva, "posicion": pos, "modelo": modelo_n, "informe": informe,
            "avisos": avisos, "numeros": cambios_num}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("--listar", nargs="?", const=0, type=int, help="sin número: orden del deck; con número: formas de esa diapositiva")
    ap.add_argument("--spec", help="JSON con la diapositiva nueva")
    ap.add_argument("-o", "--salida", help="archivo de salida (nunca sobrescribe la entrada)")
    a = ap.parse_args()
    pq = Paquete(a.pptx)
    if a.listar is not None:
        listar(pq, a.listar or None)
        return
    if not (a.spec and a.salida):
        ap.error("usa --listar, o --spec y -o")
    if os.path.abspath(a.salida) == os.path.abspath(a.pptx):
        raise SystemExit("La salida no puede ser el archivo original.")
    spec = json.load(open(a.spec, encoding="utf-8"))
    r = aplicar(pq, spec)
    pq.guardar(a.salida)
    print(f"Listo: {a.salida}")
    print(f"  Diapositiva nueva en la posición {r['posicion']} ({r['nueva'].rsplit('/', 1)[1]}), clonada de la {r['modelo']}")
    for l in r["informe"]:
        print("  Ajuste:", l)
    if r["numeros"]:
        print("  Números de página:", ", ".join(r["numeros"]))
    for l in r["avisos"]:
        print("  AVISO:", l)
    # comprobación: el orden y los títulos tal como los verá PowerPoint
    listar(Paquete(a.salida))


if __name__ == "__main__":
    main()

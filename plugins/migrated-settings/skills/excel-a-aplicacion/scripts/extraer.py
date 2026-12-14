"""Lee un libro de Excel y saca su "plano" en JSON: hojas, celdas (valor o
fórmula), estilos, combinaciones, anchos, validaciones, nombres definidos y
los valores que Excel dejó calculados (para comprobar el motor de la app).

Uso:
  python -I extraer.py Libro.xlsx plano.json [--captura FFBDD7EE[,FFFFF2CC]]
  python -I extraer.py Libro.xlsx plano.json --captura desbloqueadas

--captura dice qué celdas escribe el usuario: uno o varios colores de relleno
(ARGB o RGB) o "desbloqueadas" (celdas sin bloquear de una hoja protegida).
El libro debe estar guardado por Excel para que traiga los valores calculados.
"""
import argparse
import colorsys
import datetime as dt
import json
import re

import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.formula import ArrayFormula

ORDEN_TEMA = ["lt1", "dk1", "lt2", "dk2", "accent1", "accent2", "accent3", "accent4",
              "accent5", "accent6", "hlink", "folHlink"]


def colores_tema(wb):
    """Colores del tema del libro, en el orden que usa Excel para theme=0..11."""
    xml = wb.loaded_theme.decode("utf-8", "ignore") if wb.loaded_theme else ""
    esquema = {}
    for nombre in ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4",
                   "accent5", "accent6", "hlink", "folHlink"]:
        m = re.search(rf"<a:{nombre}>(.*?)</a:{nombre}>", xml, re.S)
        if m:
            c = re.search(r'(?:srgbClr val|lastClr)="([0-9A-Fa-f]{6})"', m.group(1))
            if c:
                esquema[nombre] = c.group(1).upper()
    esquema.setdefault("lt1", "FFFFFF")
    esquema.setdefault("dk1", "000000")
    return [esquema.get(n) for n in ORDEN_TEMA]


def aplicar_tinte(rgb, tinte):
    if not tinte:
        return rgb
    r, g, b = (int(rgb[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    l = l * (1 + tinte) if tinte < 0 else l * (1 - tinte) + tinte
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "".join(f"{round(x * 255):02X}" for x in (r, g, b))


def hacer_color(tema):
    def color(c):
        if c is None:
            return None
        if c.type == "rgb" and isinstance(c.rgb, str):
            if c.rgb.startswith("00") and c.rgb[-6:] == "000000":
                return None  # "sin color"
            return c.rgb[-6:].upper()
        if c.type == "theme" and isinstance(c.theme, int) and c.theme < len(tema) and tema[c.theme]:
            return aplicar_tinte(tema[c.theme], c.tint or 0)
        return None
    return color


def formulas_sin_valor(ruta):
    """Celdas con fórmula que no traen <v> en el archivo (el libro no se calculó
    en Excel). openpyxl devuelve None igual para estas y para las que dan ""."""
    import zipfile
    sin = {}
    with zipfile.ZipFile(ruta) as z:
        libro = z.read("xl/workbook.xml").decode("utf-8")
        rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
        destino = {}
        for m in re.finditer(r"<Relationship\b[^>]*>", rels):
            i, t = re.search(r'Id="([^"]+)"', m.group(0)), re.search(r'Target="([^"]+)"', m.group(0))
            if i and t:
                destino[i.group(1)] = re.sub(r"^/?(xl/)?", "xl/", t.group(1))
        for m in re.finditer(r"<sheet\b[^>]*>", libro):
            n, i = re.search(r'name="([^"]+)"', m.group(0)), re.search(r'r:id="([^"]+)"', m.group(0))
            if not (n and i) or destino.get(i.group(1)) not in z.namelist():
                continue
            nombre = (n.group(1).replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
                      .replace("&apos;", "'").replace("&amp;", "&"))
            xml = z.read(destino[i.group(1)]).decode("utf-8")
            sin[nombre] = {c.group(1) for c in re.finditer(r'<c r="([A-Z]+\d+)"[^>]*>((?:(?!</c>).)*)</c>', xml, re.S)
                           if "<f" in c.group(2) and "<v" not in c.group(2)}
    return sin


def valor(v):
    # Las fechas pasan a número de serie de Excel (días desde 30/12/1899)
    if isinstance(v, dt.datetime):
        return (v - dt.datetime(1899, 12, 30)).total_seconds() / 86400
    if isinstance(v, dt.date):
        return (v - dt.date(1899, 12, 30)).days
    if isinstance(v, dt.time):
        return (v.hour * 3600 + v.minute * 60 + v.second) / 86400
    return v


def estilo(c, color):
    s = {}
    if c.font is not None:
        if c.font.b:
            s["b"] = 1
        if c.font.i:
            s["i"] = 1
        fc = color(c.font.color)
        if fc and fc != "000000":
            s["fc"] = fc
        if c.font.sz and float(c.font.sz) not in (10, 11):
            s["sz"] = float(c.font.sz)
    if c.fill is not None and c.fill.fill_type == "solid":
        bg = color(c.fill.fgColor)
        if bg and bg != "FFFFFF":
            s["bg"] = bg
    al = c.alignment
    if al is not None:
        if al.horizontal in ("center", "right", "left", "centerContinuous"):
            s["ha"] = "center" if al.horizontal == "centerContinuous" else al.horizontal
        if al.wrap_text:
            s["wr"] = 1
        if al.indent:
            s["in"] = int(al.indent)
    if c.number_format and c.number_format != "General":
        s["nf"] = c.number_format
    bd = c.border
    if bd is not None and any(getattr(bd, k).style for k in ("left", "right", "top", "bottom")):
        s["bd"] = 1
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("libro")
    ap.add_argument("salida")
    ap.add_argument("--captura", default="BDD7EE")
    a = ap.parse_args()
    wb = openpyxl.load_workbook(a.libro)
    wbv = openpyxl.load_workbook(a.libro, data_only=True)
    color = hacer_color(colores_tema(wb))
    por_desbloqueo = a.captura.lower() == "desbloqueadas"
    colores_captura = set() if por_desbloqueo else {x.strip().upper()[-6:] for x in a.captura.split(",")}

    estilos, idx_estilo = [], {}
    hojas = []
    sin_valor = 0
    sin_v = formulas_sin_valor(a.libro)
    for ws in wb.worksheets:
        wv = wbv[ws.title]
        protegida = bool(ws.protection.sheet)
        celdas = []
        for fila in ws.iter_rows():
            for c in fila:
                v = c.value
                s = estilo(c, color)
                if por_desbloqueo:
                    es_captura = protegida and c.protection is not None and c.protection.locked is False
                else:
                    es_captura = s.get("bg") in colores_captura
                if v is None and not s and not es_captura:
                    continue
                clave = json.dumps(s, sort_keys=True)
                if clave not in idx_estilo:
                    idx_estilo[clave] = len(estilos)
                    estilos.append(s)
                d = {"r": c.row - 1, "c": c.column - 1, "s": idx_estilo[clave]}
                if isinstance(v, ArrayFormula):
                    v = v.text if v.text.startswith("=") else "=" + v.text
                if isinstance(v, str) and v.startswith("="):
                    es_captura = False  # una celda con fórmula se calcula, aunque esté pintada
                    d["f"] = v
                    if c.coordinate in sin_v.get(ws.title, ()):
                        sin_valor += 1  # sin "x": comprobar.js no la compara
                    else:
                        d["x"] = valor(wv.cell(c.row, c.column).value)  # valor que dejó Excel
                elif v is not None:
                    d["v"] = valor(v)
                if es_captura:
                    d["in"] = 1
                celdas.append(d)
        anchos, ocultas = {}, []
        for _letra, dim in ws.column_dimensions.items():
            for n in range(dim.min or 1, (dim.max or dim.min or 1) + 1):
                if n > ws.max_column + 1:
                    break
                if dim.width:
                    anchos[get_column_letter(n)] = round(dim.width, 1)
                if dim.hidden:
                    ocultas.append(n - 1)
        altos = {str(k - 1): d.height for k, d in ws.row_dimensions.items() if d.height}
        filas_ocultas = [k - 1 for k, d in ws.row_dimensions.items() if d.hidden]
        validaciones = []
        for dv in ws.data_validations.dataValidation:
            if dv.type == "list" and dv.formula1:
                validaciones.append({"rangos": str(dv.sqref).split(), "lista": dv.formula1})
        hojas.append({
            "nombre": ws.title,
            "visible": ws.sheet_state == "visible",
            "filas": ws.max_row,
            "columnas": ws.max_column,
            "combinadas": [str(m) for m in ws.merged_cells.ranges],
            "anchos": anchos,
            "ocultas": sorted(set(ocultas)),
            "filasOcultas": sorted(set(filas_ocultas)),
            "altos": altos,
            "horizontal": ws.page_setup.orientation == "landscape",
            "validaciones": validaciones,
            "fijas": ws.freeze_panes,
            "celdas": celdas,
        })
    nombres = {n: d.attr_text for n, d in wb.defined_names.items()
               if d.attr_text and "#REF!" not in d.attr_text and not n.startswith("_xlnm")}
    locales = [f"{ws.title}!{n}" for ws in wb.worksheets for n in getattr(ws, "defined_names", {}) if not n.startswith("Print_")]
    plano = {"libro": a.libro.replace("\\", "/").split("/")[-1], "estilos": estilos,
             "nombres": nombres, "hojas": hojas}
    with open(a.salida, "w", encoding="utf-8") as f:
        json.dump(plano, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(h["celdas"]) for h in hojas)
    nf = sum(1 for h in hojas for c in h["celdas"] if "f" in c)
    ni = sum(1 for h in hojas for c in h["celdas"] if c.get("in"))
    print(f"{len(hojas)} hojas, {n} celdas, {nf} fórmulas, {ni} celdas de captura, {len(estilos)} estilos")
    if ni == 0:
        print("AVISO: no se encontró ninguna celda de captura; revise --captura (use analizar.py)")
    if sin_valor:
        print(f"AVISO: {sin_valor} de {nf} fórmulas sin valor guardado (el libro no se recalculó en Excel); "
              "comprobar.js no podrá compararlas. Para una prueba completa, ábralo y guárdelo en Excel.")
    if locales:
        print("AVISO: hay nombres definidos locales a una hoja, que la app no sustituye:", ", ".join(locales[:10]))


if __name__ == "__main__":
    main()

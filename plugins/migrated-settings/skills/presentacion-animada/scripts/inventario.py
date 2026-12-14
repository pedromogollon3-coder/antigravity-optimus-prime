# -*- coding: utf-8 -*-
"""Inventario de una presentacion .pptx para planificar sus animaciones.

Uso:  python inventario.py entrada.pptx carpeta_salida

Escribe en carpeta_salida:
  inventario.json  -> por diapositiva: formas de primer nivel (id, nombre, tipo, rol sugerido,
                      posicion en pulgadas, texto, color de relleno), notas del orador
  paleta.json      -> colores mas usados y fuentes
  logo.png         -> la imagen mas repetida del deck (normalmente el escudo/logo), si existe
e imprime un resumen legible.

Los ids son los que usa animar_pptx.py en el guion (plan.json). Solo se animan formas de
primer nivel: las que estan dentro de un grupo se mueven con su grupo.
"""
import sys, os, re, json, zipfile, collections
from pptx import Presentation
from pptx.util import Emu
from pptx.enum.shapes import MSO_SHAPE_TYPE

sys.stdout.reconfigure(encoding="utf-8")
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
EMU = 914400

def fill_hex(sh):
    try:
        if sh.fill.type == 1:
            return str(sh.fill.fore_color.rgb)
    except Exception:
        pass
    return None

def texto(sh):
    if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
        return " ".join(sh.text_frame.text.split())
    return ""

def geom(sh):
    try:
        return str(sh.auto_shape_type).split(".")[-1].split(" ")[0]
    except Exception:
        return ""

def rol(sh, hijos_txt=""):
    """Rol sugerido: ayuda a elegir efecto. Es una pista, no una regla."""
    n, g, t = sh.name.lower(), geom(sh).upper(), texto(sh)
    w, h = sh.width or 1, sh.height or 1
    if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return "imagen"
    if "ARROW" in g or "flecha" in n or "arrow" in n or re.search(r"[→←↑↓➜➔⟶]", t):
        return "flecha"
    if sh.shape_type == MSO_SHAPE_TYPE.LINE or "línea" in n or "linea" in n or "line" in n:
        return "linea/eje"
    if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
        return "grupo:" + ("barra" if h > w * 1.3 else "tarjeta")
    if not t and g in ("RECTANGLE", "ROUNDED_RECTANGLE") and h > w * 1.2:
        return "barra"
    if not t and (w > 12 * EMU and h > 7 * EMU):
        return "fondo"
    if "título" in n or "titulo" in n or "title" in n:
        return "titulo"
    if t and (sh.top or 0) > 6.5 * EMU:
        return "pie"
    return "texto" if t else "forma"

prs = Presentation(src)
inv = {"ancho_in": round(prs.slide_width / EMU, 2), "alto_in": round(prs.slide_height / EMU, 2), "diapositivas": []}
for i, s in enumerate(prs.slides, 1):
    formas = []
    for sh in s.shapes:
        d = {"id": sh.shape_id, "nombre": sh.name, "tipo": str(sh.shape_type).split(".")[-1].split(" ")[0],
             "geometria": geom(sh), "rol": rol(sh),
             "x": round((sh.left or 0) / EMU, 2), "y": round((sh.top or 0) / EMU, 2),
             "w": round((sh.width or 0) / EMU, 2), "h": round((sh.height or 0) / EMU, 2),
             "texto": texto(sh)[:120], "relleno": fill_hex(sh)}
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            d["hijos"] = [{"nombre": c.name, "geometria": geom(c), "texto": texto(c)[:60], "relleno": fill_hex(c)} for c in sh.shapes]
            d["texto"] = " | ".join(x["texto"] for x in d["hijos"] if x["texto"])[:160]
        formas.append(d)
    notas = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    inv["diapositivas"].append({"n": i, "formas": formas, "notas": notas})

json.dump(inv, open(os.path.join(out, "inventario.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# paleta, fuentes y logo
colores, fuentes, medios = collections.Counter(), collections.Counter(), collections.Counter()
with zipfile.ZipFile(src) as z:
    for nombre in z.namelist():
        if re.fullmatch(r"ppt/slides/slide\d+\.xml", nombre):
            x = z.read(nombre).decode("utf-8", "ignore")
            colores.update(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', x))
            fuentes.update(re.findall(r'<a:latin typeface="([^"]+)"', x))
        if re.fullmatch(r"ppt/slides/_rels/slide\d+\.xml\.rels", nombre):
            medios.update(re.findall(r'Target="\.\./media/([^"]+)"', z.read(nombre).decode("utf-8", "ignore")))
    logo = None
    if medios:
        import hashlib
        por_hash, nombre_de = collections.Counter(), {}
        for m, c in medios.items():
            h = hashlib.md5(z.read("ppt/media/" + m)).hexdigest()
            por_hash[h] += c
            nombre_de.setdefault(h, m)
        logo = nombre_de[por_hash.most_common(1)[0][0]]
        open(os.path.join(out, "logo" + os.path.splitext(logo)[1]), "wb").write(z.read("ppt/media/" + logo))
    # imagenes que no son el logo (capas de graficos, ilustraciones): se extraen para reutilizarlas en la web
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
    logo_datos = z.read("ppt/media/" + logo) if logo else b""
    for m in medios:
        datos = z.read("ppt/media/" + m)
        if datos != logo_datos and not m.startswith("Slide-background"):
            open(os.path.join(out, "img", m), "wb").write(datos)
json.dump({"colores": colores.most_common(16), "fuentes": fuentes.most_common(6), "logo": logo},
          open(os.path.join(out, "paleta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print(f"Lienzo: {inv['ancho_in']} x {inv['alto_in']} pulgadas · {len(inv['diapositivas'])} diapositivas")
for d in inv["diapositivas"]:
    print(f"\n=== Diapositiva {d['n']}")
    for f in d["formas"]:
        print(f"  id={f['id']:<3} {f['rol']:<15} ({f['x']},{f['y']}) {f['w']}x{f['h']}  {f['texto'][:70]!r}")
print("\nColores:", ", ".join(c for c, _ in colores.most_common(10)))
print("Fuentes:", ", ".join(f for f, _ in fuentes.most_common(4)))
print("Logo:", logo or "(no hay imagenes)")

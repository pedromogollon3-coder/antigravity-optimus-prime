# -*- coding: utf-8 -*-
"""Verifica que el .pptx animado sea editable y tenga animaciones.

Uso:  python verificar_pptx.py animada.pptx [original.pptx]

Por diapositiva cuenta: formas nativas (incluye las de los grupos), imagenes, transicion,
efectos y clics. Falla (codigo 1) si alguna diapositiva:
  - es "una sola imagen" (menos de 3 formas nativas, o una imagen que cubre casi todo el lienzo)
  - no tiene transicion o no tiene ningun efecto
Si se pasa el original, comprueba ademas que los textos no cambiaron.
"""
import re, sys, zipfile
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

sys.stdout.reconfigure(encoding="utf-8")
dst = sys.argv[1]
orig = sys.argv[2] if len(sys.argv) > 2 else None

def contar(shapes):
    nat = pics = 0
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            a, b = contar(sh.shapes)
            nat, pics = nat + a, pics + b
        elif sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            pics += 1
        else:
            nat += 1
    return nat, pics

prs = Presentation(dst)
W, H = prs.slide_width, prs.slide_height
errores = []
print(f"{'Diap':<5}{'Formas':>7}{'Imágenes':>10}  {'Transición':<12}{'Efectos':>8}{'Clics':>6}")
for i, s in enumerate(prs.slides, 1):
    nat, pics = contar(s.shapes)
    grande = any(sh.shape_type == MSO_SHAPE_TYPE.PICTURE and sh.width * sh.height > 0.6 * W * H for sh in s.shapes)
    # s.part.blob (no s.part.partname + re-lectura del zip): en un .pptx con una diapositiva
    # insertada por duplicacion, python-pptx a veces resuelve mal el partname de la parte
    # (bug de cache), aunque s.shapes y s.part.blob sí corresponden a la diapositiva correcta.
    x = s.part.blob.decode("utf-8")
    tr = re.search(r"<p:transition[^>]*>\s*<p:(\w+)", x)
    tr = tr.group(1) if tr else "-"
    efectos = len(re.findall(r'presetClass="(?:entr|emph|path|exit)"', x))
    clics = len(re.findall(r'nodeType="clickEffect"', x))
    print(f"{i:<5}{nat:>7}{pics:>10}  {tr:<12}{efectos:>8}{clics:>6}")
    if grande or (pics and nat < 3):
        errores.append(f"Diapositiva {i}: parece una imagen, no formas editables")
    elif nat < 3:
        errores.append(f"Diapositiva {i}: tiene muy pocas formas nativas ({nat})")
    if tr == "-":
        errores.append(f"Diapositiva {i}: sin transición")
    if efectos == 0:
        errores.append(f"Diapositiva {i}: sin animaciones")

if orig:
    def textos(p):
        return [[" ".join(sh.text_frame.text.split()) for sh in sl.shapes if sh.has_text_frame] for sl in Presentation(p).slides]
    if textos(orig) != textos(dst):
        errores.append("Los textos cambiaron respecto al original")
    else:
        print("Textos idénticos al original: sí")

if errores:
    print("\nPROBLEMAS:\n- " + "\n- ".join(errores))
    sys.exit(1)
print("\nOK: todas las diapositivas tienen varias formas nativas, transición y animaciones.")

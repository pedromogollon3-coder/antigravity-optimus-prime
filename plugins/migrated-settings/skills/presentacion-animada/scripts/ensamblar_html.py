# -*- coding: utf-8 -*-
"""Arma la presentacion reveal.js autonoma (un solo .html que funciona sin internet).

Uso:  python ensamblar_html.py config.json diapositivas.html salida.html

- config.json: titulo, descripcion, locale, fuentes, colores y ruta del logo (ver ejemplo/config.json).
- diapositivas.html: SOLO los <section> de cada diapositiva, con los componentes de
  references/componentes-html.md. Para el logo use <img data-logo alt="...">.
Incrusta reset.css, reveal.css, reveal.js y el plugin de notas (assets/reveal) y el logo en
base64 una sola vez (lo reduce a 380 px si Pillow esta disponible).
"""
import sys, os, json, base64, io, re

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, "..", "assets")
cfg_path, diap_path, out = sys.argv[1:4]
cfg = json.load(open(cfg_path, encoding="utf-8"))
leer = lambda *p: open(os.path.join(ASSETS, *p), encoding="utf-8").read()
js_seguro = lambda t: t.replace("</script", "<" + chr(92) + "/script")

COLORES = {  # valores por defecto (paleta del ejemplo)
    "fondo": "#0E2453", "fondo_2": "#071633", "fondo_3": "#12336B", "texto": "#F4F6FB", "tenue": "#B8C4DC",
    "acento": "#F6C431", "alerta": "#F39A3D", "positivo": "#3CCF8E", "peligro": "#FF5A4C", "info": "#4B8DF8",
    "cierre_1": "#FCD95A", "cierre_2": "#F2B51E", "cierre_texto": "#071633",
}
COLORES.update(cfg.get("colores", {}))

logo = ""
if cfg.get("logo"):
    ruta = cfg["logo"] if os.path.isabs(cfg["logo"]) else os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg["logo"])
    datos, mime = open(ruta, "rb").read(), "image/png"
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(datos))
        im.thumbnail((380, 380))
        b = io.BytesIO()
        im.save(b, "PNG", optimize=True)
        datos = b.getvalue()
    except Exception:
        mime = "image/" + os.path.splitext(ruta)[1].lstrip(".").lower().replace("jpg", "jpeg")
    logo = f"data:{mime};base64," + base64.b64encode(datos).decode()

diap = open(diap_path, encoding="utf-8").read()

# src="incrustar:img/capa.png" -> data URI (ruta relativa a diapositivas.html). Sirve para reutilizar
# imagenes del PPTX (capas de un grafico, ilustraciones) sin depender de archivos sueltos.
def incrustar(m):
    ruta = os.path.join(os.path.dirname(os.path.abspath(diap_path)), m.group(1))
    ext = os.path.splitext(ruta)[1].lstrip(".").lower().replace("jpg", "jpeg").replace("svg", "svg+xml")
    return 'src="data:image/%s;base64,%s"' % (ext, base64.b64encode(open(ruta, "rb").read()).decode())
diap = re.sub(r'src="incrustar:([^"]+)"', incrustar, diap)

# <aside class="notes" data-nota="3"></aside> se llena con las notas del orador de esa diapositiva
# si config.json trae "inventario": "inv/inventario.json" (lo genera inventario.py).
if cfg.get("inventario"):
    import html
    inv_path = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg["inventario"])
    notas = {str(d["n"]): d["notas"] for d in json.load(open(inv_path, encoding="utf-8"))["diapositivas"]}
    diap = re.sub(r'<aside class="notes" data-nota="(\d+)"></aside>',
                  lambda m: '<aside class="notes">%s</aside>' % html.escape(notas.get(m.group(1), "")), diap)
if "{{" in diap:
    print("Aviso: diapositivas.html contiene '{{' sin reemplazar")
s = leer("base.html")
for k, v in COLORES.items():
    s = s.replace("{{" + k + "}}", v)
fuente = cfg.get("fuente", "Segoe UI")
s = (s.replace("{{TITULO}}", cfg.get("titulo", "Presentación"))
      .replace("{{DESCRIPCION}}", cfg.get("descripcion", ""))
      .replace("{{LOCALE}}", cfg.get("locale", "es-VE"))
      .replace("{{ANCHO}}", str(cfg.get("ancho", 1280))).replace("{{ALTO}}", str(cfg.get("alto", 720)))
      .replace("{{fuente}}", f'"{fuente}",Calibri,Arial,sans-serif')
      .replace("{{fuente_titulos}}", f'"{cfg.get("fuente_titulos", fuente)}","{fuente}",Arial,sans-serif')
      .replace("/*CSS_EXTRA*/", cfg.get("css_extra", ""))
      .replace("{{LOGO}}", logo))
s = s.replace("{{DIAPOSITIVAS}}", diap)  # al final: el contenido del usuario no se reinterpreta
s = s.replace("/*RESET*/", leer("reveal", "reset.css")).replace("/*REVEALCSS*/", leer("reveal", "reveal.css"))
s = s.replace("//REVEALJS", js_seguro(leer("reveal", "reveal.js"))).replace("//NOTESJS", js_seguro(leer("reveal", "notes.js")))
pend = sorted(set(re.findall(r"\{\{[a-zA-Z_]+\}\}", s)))
open(out, "w", encoding="utf-8").write(s)
print(f"Listo: {out} ({len(s)//1024} KB) · diapositivas: {diap.count('<section')}" + (f" · SIN REEMPLAZAR: {pend}" if pend else ""))

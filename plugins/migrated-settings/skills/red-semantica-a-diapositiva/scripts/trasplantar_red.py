# -*- coding: utf-8 -*-
"""Reemplaza la IMAGEN de una red semántica en una lámina de un .pptx existente por la red
dibujada con formas nativas (generada con json_a_pptx.js en modo "zona", mismo tamaño de lienzo).

Uso:
  python trasplantar_red.py deck.pptx salida.pptx  N1=red1.pptx  N2=red2.pptx ...
  (N = número de la diapositiva en el orden de la presentación)

En cada lámina N: quita las imágenes que ocupan más del 25 % del lienzo (la red en foto),
conserva todo lo demás (título, pie, número de página) e inserta las formas de la red con ids
nuevos, debajo del título. Las formas conservan sus nombres ("Red · sub 1A", ...) para animarlas.
"""
import re, sys, zipfile
from lxml import etree

sys.stdout.reconfigure(encoding="utf-8")
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def leer(ruta):
    with zipfile.ZipFile(ruta) as z:
        return {n: z.read(n) for n in z.namelist() if not n.endswith("/")}


def orden(datos):
    pres = etree.fromstring(datos["ppt/presentation.xml"])
    rels = etree.fromstring(datos["ppt/_rels/presentation.xml.rels"])
    dest = {r.get("Id"): r.get("Target").lstrip("/").replace("ppt/", "", 1) for r in rels}
    return ["ppt/" + dest[s.get("{%s}id" % NS["r"])] for s in pres.find("p:sldIdLst", NS)]


def main():
    deck, salida, pares = sys.argv[1], sys.argv[2], sys.argv[3:]
    datos = leer(deck)
    pres = etree.fromstring(datos["ppt/presentation.xml"])
    sz = pres.find("p:sldSz", NS)
    area = int(sz.get("cx")) * int(sz.get("cy"))
    partes = orden(datos)
    for par in pares:
        n, red = par.split("=", 1)
        parte = partes[int(n) - 1]
        raiz = etree.fromstring(datos[parte])
        arbol = raiz.find("p:cSld/p:spTree", NS)
        quitadas, rels_quitar = 0, []
        for pic in arbol.findall("p:pic", NS):
            ext = pic.find("p:spPr/a:xfrm/a:ext", NS)
            if ext is not None and int(ext.get("cx")) * int(ext.get("cy")) > 0.25 * area:
                emb = pic.find(".//a:blip", NS)
                if emb is not None:
                    rels_quitar.append(emb.get("{%s}embed" % NS["r"]))
                arbol.remove(pic)
                quitadas += 1
        if not quitadas:
            raise SystemExit(f"La diapositiva {n} no tiene una imagen grande que reemplazar.")
        # timing heredado que apunte a la imagen: se elimina (luego se anima de nuevo)
        t = raiz.find("p:timing", NS)
        if t is not None:
            raiz.remove(t)
        ids = [int(c.get("id")) for c in raiz.iter("{%s}cNvPr" % NS["p"])]
        siguiente = max(ids + [1]) + 1
        rd = leer(red)
        red_arbol = etree.fromstring(rd["ppt/slides/slide1.xml"]).find("p:cSld/p:spTree", NS)
        nuevas = 0
        titulo_idx = 0
        for el in red_arbol:
            loc = etree.QName(el).localname
            if loc in ("nvGrpSpPr", "grpSpPr", "extLst"):
                continue
            for c in el.iter("{%s}cNvPr" % NS["p"]):
                c.set("id", str(siguiente))
                siguiente += 1
            # va justo después de las formas existentes y antes del pie no importa: se agrega al final
            arbol.append(el)
            nuevas += 1
        datos[parte] = etree.tostring(raiz, xml_declaration=True, encoding="UTF-8", standalone=True)
        # quitar la relación de la imagen (la parte de medios queda huérfana pero inofensiva)
        rp = parte.replace("slides/", "slides/_rels/") + ".rels"
        rr = etree.fromstring(datos[rp])
        for r in list(rr):
            if r.get("Id") in rels_quitar:
                rr.remove(r)
        datos[rp] = etree.tostring(rr, xml_declaration=True, encoding="UTF-8", standalone=True)
        print(f"Diapositiva {n}: {quitadas} imagen(es) reemplazada(s) por {nuevas} formas de {red}")
    # borrar las imágenes que ya no usa ninguna relación (PowerPoint las tomaría por corrupción)
    usados = set()
    for k, v in datos.items():
        if k.endswith(".rels"):
            base = k.replace("_rels/", "").rsplit(".rels", 1)[0].rsplit("/", 1)[0]
            for t in re.findall(rb'Target="([^"]+)"', v):
                t = t.decode()
                if t.startswith("/"):
                    usados.add(t[1:])
                else:
                    p = base.split("/") if base else []
                    for seg in t.split("/"):
                        p = p[:-1] if seg == ".." else p + [seg]
                    usados.add("/".join(p))
    for k in [k for k in datos if k.startswith("ppt/media/") and k not in usados]:
        del datos[k]
        print("  imagen sin uso eliminada:", k)
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", datos.pop("[Content_Types].xml"))
        for k, v in datos.items():
            z.writestr(k, v)
    print("Listo:", salida)


if __name__ == "__main__":
    main()

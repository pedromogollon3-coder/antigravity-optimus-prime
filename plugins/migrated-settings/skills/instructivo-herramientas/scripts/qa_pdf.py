# -*- coding: utf-8 -*-
"""
qa_pdf.py — Control de calidad del instructivo PDF generado.

  python qa_pdf.py "Instructivo.pdf" --salida qa [--cifras "150.834,34" "241,11"]

Reporta:
  1. Nº de páginas y páginas casi vacías (posibles saltos mal ubicados).
  2. Marcado crudo visible (<b>, </i>, &gt;, &amp;) → celdas mal escapadas.
  3. Palabras en español que suelen perder la tilde (dias, calculo, informacion...) con contexto.
     Solo informa: corrija en el texto fuente; no aplique reemplazos masivos automáticos
     (rompen nombres de hojas, rutas de archivo y nombres definidos).
  4. Encabezados huérfanos al pie de página y páginas con más de la mitad en blanco.
  5. Cifras esperadas (--cifras) que deben aparecer en el texto (verifica el ejemplo resuelto).
Genera montajes <salida>/montaje_<n>.png (8 páginas por imagen) para revisión visual.
Requiere pymupdf y Pillow.
"""
import argparse, io, os, re
import fitz
from PIL import Image

SIN_TILDE = r"\b(dias|dia|ano|anos|calculo|calculos|pagina|paginas|numero|numeros|informacion|codigo|formula|formulas|" \
            r"tambien|ademas|ultimo|ultima|ultimos|periodo|periodos|minimo|maximo|parametro|parametros|automatico|" \
            r"automaticamente|unico|unica|despues|segun|aqui|alicuota|garantia|indemnizacion|liquidacion|nomina|" \
            r"descripcion|seccion|relacion|opcion|funcion|version|configuracion|validacion|direccion|" \
            r"[a-z]{3,}cion|[a-z]{3,}sion|esta[nr]?a?)\b"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("pdf"); ap.add_argument("--salida", default="qa")
    ap.add_argument("--cifras", nargs="*", default=[]); a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    d = fitz.open(a.pdf)
    textos = [p.get_text() for p in d]
    todo = "\n".join(textos)
    print(f"Páginas: {len(d)}")
    vacias = [i + 1 for i, t in enumerate(textos) if len(t.strip()) < 250 and i > 0]
    if vacias: print(f"Páginas casi vacías (revisar saltos): {vacias}")
    crudo = sorted(set(re.findall(r"</?(?:b|i|u|font|br)\s*/?>|&(?:gt|lt|amp|nbsp);", todo)))
    print("Marcado crudo visible:", crudo or "ninguno")
    sosp = {}
    for m in re.finditer(SIN_TILDE, todo, flags=re.IGNORECASE):
        w = m.group(0)
        if w.lower() in ("esta", "estar", "estara"):  # demostrativo frecuente: revisar solo si hay muchos
            continue
        sosp.setdefault(w, todo[max(0, m.start() - 35): m.end() + 25].replace("\n", " "))
    if sosp:
        print(f"Posibles tildes faltantes ({len(sosp)}). Revise cada una (algunas pueden ser nombres de hoja o archivo):")
        for w, ctx in list(sosp.items())[:80]:
            print(f"  - {w!r}: …{ctx}…")
    else:
        print("Posibles tildes faltantes: ninguna detectada")
    # encabezados huérfanos: última línea de la página es un título numerado corto
    huerf = []
    for i, p in enumerate(d):
        bloques = [b for b in p.get_text("blocks") if b[4].strip() and not b[4].strip().startswith(("Página", "Pagina"))]
        if not bloques: continue
        cuerpo = [b for b in bloques if b[1] < p.rect.height - 60]
        if cuerpo:
            ult = max(cuerpo, key=lambda b: b[3])
            txt = ult[4].strip()
            if i > 2 and chr(10) not in txt and re.match(r"^\d+(\.\d+)*\.?\s+[A-ZÁÉÍÓÚÑ]", txt) and len(txt) < 90 and ult[3] > p.rect.height * 0.80:
                huerf.append((i + 1, txt))
    print("Encabezados al pie de página:", huerf or "ninguno")
    # páginas con más de la mitad en blanco (suelen indicar bloques que saltaron de página sin necesidad)
    medias = []
    for i in range(len(d) - 1):
        p = d[i]; H = p.rect.height
        ys = [b[3] for b in p.get_text("blocks") if b[4].strip() and 60 < b[1] < H - 60]
        ys += [r.y1 for r in (p.get_image_bbox(x) for x in p.get_images(full=True)) if r.y1 < H - 60]
        es_indice = textos[i].count(" .  . ") > 3 or textos[i].count(". . .") > 3
        if i > 1 and ys and max(ys) / H < 0.5 and not es_indice:
            medias.append(i + 1)
    print("Páginas con más de la mitad en blanco:", medias or "ninguna")
    for c in a.cifras:
        print(f"Cifra {c!r}: {'OK' if c in todo else 'NO ENCONTRADA'}")
    ims = [Image.open(io.BytesIO(p.get_pixmap(dpi=75).tobytes("png"))) for p in d]
    w, h = ims[0].size
    for k in range(0, len(ims), 8):
        sub = ims[k:k + 8]; hoja = Image.new("RGB", (w * 4, h * 2), "white")
        for i, im in enumerate(sub): hoja.paste(im, ((i % 4) * w, (i // 4) * h))
        ruta = os.path.join(a.salida, f"montaje_{k // 8}.png"); hoja.save(ruta); print("Montaje:", ruta)

if __name__ == "__main__":
    main()

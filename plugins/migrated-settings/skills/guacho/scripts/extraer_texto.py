#!/usr/bin/env python3
"""
extraer_texto.py — Vuelca el texto de un informe a un .txt con marcas de página,
para poder citar «p. N» en el guacho.

Uso:
    python extraer_texto.py informe.pdf|.docx|.pptx|.xlsx|.txt|.md [--salida informe.txt]

PDF   → «=== Página N ===» (numeración física del archivo) + tablas detectadas.
DOCX  → párrafos y tablas en orden; marca «=== Sección/Tabla N ===».
PPTX  → «=== Lámina N ===».
XLSX  → «=== Hoja: nombre ===» con valores calculados (no fórmulas).
Si el PDF es escaneado (sin texto), lo avisa: hay que leerlo como imagen.
"""
import argparse
import sys
from pathlib import Path


def pdf(ruta):
    import fitz  # PyMuPDF
    doc = fitz.open(ruta)
    partes, vacias = [], 0
    for i, pag in enumerate(doc, 1):
        txt = pag.get_text("text").strip()
        if len(txt) < 30:
            vacias += 1
        partes.append(f"\n=== Página {i} ===\n{txt}")
        try:
            for k, tab in enumerate(pag.find_tables().tables, 1):
                filas = tab.extract()
                if filas:
                    partes.append(f"--- Tabla {k} (p. {i}) ---")
                    partes.extend(" | ".join("" if c is None else str(c).replace("\n", " ") for c in f) for f in filas)
        except Exception:  # noqa: BLE001
            pass
    aviso = ""
    if vacias > len(doc) * 0.5:
        aviso = (f"AVISO: {vacias} de {len(doc)} páginas casi no tienen texto; el PDF parece escaneado. "
                 "Lea esas páginas como imagen (Read con pages=) para no perder cifras.\n")
    return aviso + "\n".join(partes)


def docx(ruta):
    import docx as d
    doc = d.Document(ruta)
    partes = []
    cuerpo = doc.element.body
    ntab = 0
    for hijo in cuerpo.iterchildren():
        tag = hijo.tag.split("}")[-1]
        if tag == "p":
            t = "".join(n.text or "" for n in hijo.iter() if n.tag.endswith("}t")).strip()
            if t:
                partes.append(t)
        elif tag == "tbl":
            ntab += 1
            partes.append(f"--- Tabla {ntab} ---")
            tabla = d.table.Table(hijo, doc)
            for fila in tabla.rows:
                celdas = []
                for c in fila.cells:
                    v = c.text.strip().replace("\n", " ")
                    if not celdas or celdas[-1] != v:
                        celdas.append(v)
                partes.append(" | ".join(celdas))
    return "\n".join(partes)


def pptx(ruta):
    from pptx import Presentation
    prs = Presentation(ruta)
    partes = []
    for i, s in enumerate(prs.slides, 1):
        partes.append(f"\n=== Lámina {i} ===")
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip():
                partes.append(sh.text_frame.text.strip())
            if getattr(sh, "has_table", False) and sh.has_table:
                for f in sh.table.rows:
                    partes.append(" | ".join(c.text for c in f.cells))
            if getattr(sh, "has_chart", False) and sh.has_chart:
                ch = sh.chart
                try:
                    cats = list(ch.plots[0].categories)
                    for se in ch.plots[0].series:
                        partes.append(f"[Gráfico] {se.name}: " + ", ".join(f"{c}={v}" for c, v in zip(cats, se.values)))
                except Exception:  # noqa: BLE001
                    partes.append("[Gráfico sin datos legibles]")
    return "\n".join(partes)


def xlsx(ruta):
    import openpyxl
    wb = openpyxl.load_workbook(ruta, data_only=True, read_only=True)
    partes = []
    for ws in wb.worksheets:
        partes.append(f"\n=== Hoja: {ws.title} ===")
        for fila in ws.iter_rows(values_only=True):
            if any(v is not None for v in fila):
                partes.append(" | ".join("" if v is None else str(v) for v in fila))
    return "\n".join(partes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--salida")
    a = ap.parse_args()
    r = Path(a.archivo)
    ext = r.suffix.lower()
    fn = {".pdf": pdf, ".docx": docx, ".pptx": pptx, ".xlsx": xlsx, ".xlsm": xlsx}.get(ext)
    texto = fn(r) if fn else r.read_text(encoding="utf-8", errors="replace")
    sal = Path(a.salida) if a.salida else r.with_suffix(".txt")
    if sal.resolve() == r.resolve():
        sal = r.with_name(r.stem + "_texto.txt")
    sal.write_text(texto, encoding="utf-8")
    palabras = len(texto.split())
    print(f"Texto extraído: {sal}  ({palabras:,} palabras)".replace(",", "."))


if __name__ == "__main__":
    sys.exit(main())

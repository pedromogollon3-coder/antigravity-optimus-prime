# -*- coding: utf-8 -*-
"""
inventario_excel.py — Radiografía de un libro de Excel ANTES de escribir su instructivo.

  python inventario_excel.py "Libro.xlsx" [--salida inventario.md] [--max-celdas 60]

Produce un Markdown con, por hoja:
  - rango usado, nº de fórmulas, estado (visible/oculta), paneles inmovilizados
  - CELDAS DE ENTRADA probables: constantes con fuente azul o relleno amarillo/crema,
    o con validación de datos (listas desplegables), junto a la etiqueta de su izquierda
  - validaciones de datos (rango, tipo, lista/fórmula)
  - celdas con error (#¡REF!, #N/A, ...) según los valores guardados
  - formato condicional (rangos)
Además: nombres definidos y su referencia.

Sirve para que cada celda citada en el instructivo (p. ej. "Principal, C9") sea real.
Para .xls conviértalo antes a .xlsx (Excel: Guardar como; o LibreOffice --convert-to xlsx).
Los valores calculados solo aparecen si el archivo fue guardado por Excel/LibreOffice.
"""
import argparse, openpyxl
from openpyxl.utils import get_column_letter

AZULES = {"FF0000FF", "000000FF", "0000FF"}
def es_entrada(c):
    f = c.font; fill = c.fill
    color = (f.color.rgb if f and f.color is not None and isinstance(f.color.rgb, str) else "") or ""
    rgbfill = (fill.fgColor.rgb if fill and fill.fill_type == "solid" and isinstance(fill.fgColor.rgb, str) else "") or ""
    azul = color.upper() in AZULES
    amarillo = rgbfill.upper()[-6:] in {"FFF2CC", "FFFF00", "FFFFCC", "FFF2CB", "FEF2CB", "FFEB9C"}
    return azul or amarillo

def etiqueta(ws, c):
    for col in range(c.column - 1, 0, -1):
        v = ws.cell(row=c.row, column=col).value
        if isinstance(v, str) and v.strip() and not v.startswith("="):
            return v.strip()[:70]
    return ""

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("archivo"); ap.add_argument("--salida", default="")
    ap.add_argument("--max-celdas", type=int, default=60); a = ap.parse_args()
    wbf = openpyxl.load_workbook(a.archivo)                  # fórmulas
    wbv = openpyxl.load_workbook(a.archivo, data_only=True)  # valores guardados
    out = [f"# Inventario de {a.archivo}\n", f"Hojas: {', '.join(wbf.sheetnames)}\n"]
    out.append("## Nombres definidos\n")
    try:
        nombres = list(wbf.defined_names.items())
    except Exception:
        nombres = [(n.name, n) for n in wbf.defined_names.definedName]
    for n, d in nombres:
        out.append(f"- `{n}` → {d.attr_text}")
    out.append("")
    for ws in wbf.worksheets:
        wv = wbv[ws.title]
        nform = 0; entradas = []; errores = []
        dv_celdas = set()
        for dv in ws.data_validations.dataValidation:
            for rng in str(dv.sqref).split():
                try:
                    for row in ws[rng] if ":" in rng else [[ws[rng]]]:
                        for c in row: dv_celdas.add(c.coordinate)
                except Exception:
                    pass
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and v.startswith("="): nform += 1
                vv = wv[c.coordinate].value
                if isinstance(vv, str) and vv.startswith("#") and vv.endswith(("!", "?", "A", "0")): errores.append(f"{c.coordinate}={vv}")
                if v is not None or c.coordinate in dv_celdas:
                    if (es_entrada(c) or c.coordinate in dv_celdas) and not (isinstance(v, str) and v.startswith("=") and not es_entrada(c)):
                        entradas.append(c)
        out.append(f"## Hoja «{ws.title}»  ({'visible' if ws.sheet_state == 'visible' else ws.sheet_state})")
        out.append(f"- Rango usado: {ws.dimensions} · Fórmulas: {nform} · Paneles: {ws.freeze_panes or '-'}")
        if entradas:
            out.append(f"- Celdas de entrada probables ({len(entradas)}; se muestran {min(len(entradas), a.max_celdas)}):")
            for c in entradas[: a.max_celdas]:
                vv = wv[c.coordinate].value
                out.append(f"  - {c.coordinate} | etiqueta: «{etiqueta(ws, c)}» | valor: {vv!r}{' | lista/validación' if c.coordinate in dv_celdas else ''}")
        if ws.data_validations.dataValidation:
            out.append("- Validaciones:")
            for dv in ws.data_validations.dataValidation:
                out.append(f"  - {dv.sqref}: {dv.type} {dv.formula1 or ''} {('a ' + dv.formula2) if dv.formula2 else ''}".rstrip())
        try:
            cf = [str(r.sqref) for r in ws.conditional_formatting]
            if cf: out.append(f"- Formato condicional en: {', '.join(cf[:15])}")
        except Exception:
            pass
        if errores: out.append(f"- ⚠ Celdas con error guardado: {', '.join(errores[:30])}")
        out.append("")
    texto = "\n".join(out)
    if a.salida:
        open(a.salida, "w", encoding="utf-8").write(texto); print("Inventario guardado en", a.salida)
    else:
        print(texto)

if __name__ == "__main__":
    main()

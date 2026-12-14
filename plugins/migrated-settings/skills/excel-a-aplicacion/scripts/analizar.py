"""Primer paso con un libro nuevo: lo revisa y propone la configuración de la app.

Uso: python -I analizar.py Libro.xlsx [config_propuesta.json]

Informa:
- colores de relleno candidatos a "celda de captura" (los que casi nunca tienen
  fórmula) y celdas desbloqueadas de hojas protegidas;
- funciones usadas y cuáles no soporta el motor (HyperFormula + agregados);
- palabras de verificación ("CUADRA", "OK"...) halladas en las fórmulas;
- riesgos: macros, vínculos externos, gráficos, tablas dinámicas, fórmulas sin
  valor guardado, nombres locales.
Escribe una configuración propuesta (menú, títulos, sigla) para revisar a mano.
"""
import collections
import importlib.util
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.worksheet.formula import ArrayFormula

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extraer", AQUI / "extraer.py")
extraer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extraer)

AGREGADAS = {"LOOKUP", "COUNTIFVEC", "N", "FIXED", "CONCAT", "TEXTJOIN"}  # funciones que motor.js agrega
PALABRAS_OK = ["CUADRA", "OK", "CORRECTO", "BIEN", "CONFORME", "VALIDO", "VÁLIDO"]
GUIAS = re.compile(r"^(GU[IÍ]A|INICIO|INSTRUCCIONES|L[EÉ]EME|LEAME|INDICE|ÍNDICE|PORTADA|MEN[UÚ])$", re.I)


def funciones_motor():
    hf = AQUI.parent / "assets" / "hyperformula.full.min.js"
    js = (f"const HF=require({json.dumps(str(hf))});"
          "console.log(JSON.stringify(HF.HyperFormula.getRegisteredFunctionNames('enGB')))")
    try:
        return set(json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60).stdout))
    except Exception:
        return None


def titulo_hoja(ws):
    for fila in ws.iter_rows(min_row=1, max_row=8):
        for c in fila:
            v = c.value
            if isinstance(v, str) and not v.startswith("=") and 4 <= len(v.strip()) <= 90 and not v.strip().startswith("("):
                t = v.strip()
                return t[0] + t[1:].lower() if t.isupper() else t
    return ws.title


def main(ruta, salida=None):
    wb = openpyxl.load_workbook(ruta)
    color = extraer.hacer_color(extraer.colores_tema(wb))
    rellenos = collections.Counter()      # color -> celdas sin fórmula
    rellenos_f = collections.Counter()    # color -> celdas con fórmula
    funciones = collections.Counter()
    literales = collections.Counter()
    desbloqueadas = collections.Counter()
    sin_valor = total_f = 0
    por_hoja = {}
    sin_v = extraer.formulas_sin_valor(ruta)
    for ws in wb.worksheets:
        nf = nv = 0
        protegida = bool(ws.protection.sheet)
        for fila in ws.iter_rows():
            for c in fila:
                v = c.value
                if isinstance(v, ArrayFormula):
                    v = "=" + v.text.lstrip("=")
                es_f = isinstance(v, str) and v.startswith("=")
                bg = color(c.fill.fgColor) if c.fill is not None and c.fill.fill_type == "solid" else None
                if bg and bg != "FFFFFF":
                    (rellenos_f if es_f else rellenos)[bg] += 1
                if protegida and c.protection is not None and c.protection.locked is False:
                    desbloqueadas[ws.title] += 1
                if es_f:
                    nf += 1
                    total_f += 1
                    for f in re.findall(r"([A-Z_][A-Z0-9_.]*)\(", v):
                        funciones[f.replace("_xlfn.", "").replace("_xlws.", "")] += 1
                    for lit in re.findall(r'"([^"]{2,30})"', v):
                        literales[lit.strip().upper()] += 1
                    if c.coordinate in sin_v.get(ws.title, ()):
                        sin_valor += 1
                elif v is not None:
                    nv += 1
        por_hoja[ws.title] = {"formulas": nf, "valores": nv, "filas": ws.max_row, "columnas": ws.max_column,
                              "visible": ws.sheet_state == "visible", "titulo": titulo_hoja(ws)}

    print(f"Libro: {ruta}\n")
    print("HOJAS")
    for n, d in por_hoja.items():
        oculta = "" if d["visible"] else "  (oculta)"
        print(f"  {n:<24} {d['filas']:>5} filas x {d['columnas']:>3} col  {d['formulas']:>6} fórmulas  {d['valores']:>6} valores{oculta}  | {d['titulo'][:60]}")

    print("\nCOLORES DE RELLENO (candidatos a celda de captura: casi sin fórmulas)")
    candidatos = []
    for bg, n in (rellenos + rellenos_f).most_common(15):
        sinf, conf = rellenos[bg], rellenos_f[bg]
        prop = conf / (sinf + conf)
        marca = ""
        if prop < 0.05 and sinf >= 5:
            candidatos.append(bg)
            marca = "  <- candidato"
        print(f"  #{bg}: {sinf:>6} sin fórmula, {conf:>6} con fórmula{marca}")
    if desbloqueadas:
        print("  Celdas desbloqueadas en hojas protegidas:", dict(desbloqueadas), "-> se puede usar --captura desbloqueadas")
    azules = [c for c in candidatos if c in ("BDD7EE", "DDEBF7", "DEEAF6", "D9E1F2", "B4C6E7", "9BC2E6")]
    sugerido = "desbloqueadas" if desbloqueadas and not candidatos else ",".join(azules or candidatos[:1])
    print(f"  Sugerencia: --captura {sugerido or '(ninguna clara: preguntar al usuario qué celdas se escriben)'}")

    print("\nFUNCIONES")
    soportadas = funciones_motor()
    faltan = []
    for f, n in funciones.most_common():
        ok = soportadas is None or f in soportadas or f in AGREGADAS
        if not ok:
            faltan.append(f)
        print(f"  {f:<16} {n:>7}{'' if ok else '   <- NO LA SOPORTA EL MOTOR'}")
    if soportadas is None:
        print("  (no se pudo consultar el motor: ¿está Node instalado?)")

    print("\nPALABRAS DE VERIFICACIÓN EN LAS FÓRMULAS")
    vistas = [(p, literales[p]) for p in PALABRAS_OK if literales[p]]
    otras = [(p, n) for p, n in literales.most_common(12) if p not in PALABRAS_OK]
    print("  ", vistas or "ninguna de las usuales", "| otros textos frecuentes:", otras[:8])
    ok = vistas[0][0] if vistas else None
    general = next((p for p in literales if ok and p != ok and p.endswith(ok) and p.startswith("TODO")), None)

    print("\nRIESGOS")
    with zipfile.ZipFile(ruta) as z:
        partes = z.namelist()
    riesgos = []
    if any("vbaProject" in p for p in partes):
        riesgos.append("Tiene macros VBA: la app NO las ejecuta; hay que traducir su lógica a mano.")
    if any(p.startswith("xl/externalLinks/") for p in partes):
        riesgos.append("Tiene vínculos a otros libros: la app usará los valores guardados, no los actualiza.")
    if any(p.startswith("xl/charts/") for p in partes):
        riesgos.append("Tiene gráficos: la app no los muestra (se pueden agregar aparte).")
    if any(p.startswith("xl/pivotTables/") for p in partes):
        riesgos.append("Tiene tablas dinámicas: la app las muestra como valores fijos.")
    if sin_valor:
        riesgos.append(f"{sin_valor} de {total_f} fórmulas sin valor guardado: abrir y guardar en Excel antes de extraer.")
    if faltan:
        riesgos.append("Funciones no soportadas: " + ", ".join(faltan) + " (ver references/trampas.md).")
    locales = [f"{ws.title}!{n}" for ws in wb.worksheets for n in getattr(ws, "defined_names", {}) if not n.startswith("Print_")]
    if locales:
        riesgos.append("Nombres definidos locales a una hoja (la app no los sustituye): " + ", ".join(locales[:8]))
    for r in riesgos or ["ninguno detectado"]:
        print("  -", r)

    if salida:
        guia = next((n for n in por_hoja if GUIAS.match(n)), None)
        captura_hojas, calculadas = [], []
        colores = set(sugerido.split(",")) if sugerido and sugerido != "desbloqueadas" else set()
        for ws in wb.worksheets:
            if ws.title == guia or ws.sheet_state != "visible":
                continue
            tiene = desbloqueadas[ws.title] > 0 if sugerido == "desbloqueadas" else any(
                c.fill is not None and c.fill.fill_type == "solid" and color(c.fill.fgColor) in colores
                and not (isinstance(c.value, str) and c.value.startswith("="))
                for fila in ws.iter_rows() for c in fila)
            (captura_hojas if tiene else calculadas).append(ws.title)
        nombre = Path(ruta).stem
        config = {
            "titulo": nombre,
            "subtitulo": "",
            "sigla": "".join(w[0] for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]+", nombre)[:2]).upper() or "APP",
            "clave": re.sub(r"[^a-z0-9]+", "-", nombre.lower()).strip("-"),
            "archivoExcel": nombre + " - con datos.xlsx",
            "captura": sugerido,
            "verificacion": {"ok": ok, "general": general} if ok else {},
            "inicio": {"hoja": guia, "pasos": None} if guia else None,
            "subtituloCelda": None,
            "grupos": [g for g in ({"nombre": "Para escribir", "hojas": captura_hojas},
                                   {"nombre": "Se calculan solas", "hojas": calculadas}) if g["hojas"]],
            "titulos": {n: d["titulo"] for n, d in por_hoja.items()},
            "codigos": {},
        }
        Path(salida).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nConfiguración propuesta: {salida} (revisar títulos, grupos, inicio.pasos y subtituloCelda)")


if __name__ == "__main__":
    main(*sys.argv[1:])

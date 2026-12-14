"""Arma la aplicación: un solo .html que funciona sin internet, con el motor de
fórmulas, el plano del libro, la configuración, la captura "en blanco" y el
.xlsx base que se usa para exportar.

Uso:
  python -I construir.py --plano plano.json --config config.json --base Libro.xlsx --salida App.html
                         [--blanco plano_blanco.json]

--base es el .xlsx sobre el que se exporta (el libro en blanco si existe, si no
el mismo libro original: la exportación reescribe todas las celdas de captura).
--blanco es el plano del libro en blanco; sin él, "Empezar en blanco" deja
todas las celdas de captura vacías.
"""
import argparse
import base64
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI.parent / "assets"


def captura(plano):
    return {f"{h['nombre']}|{c['r']}|{c['c']}": c["v"]
            for h in plano["hojas"] for c in h["celdas"]
            if c.get("in") and c.get("v") not in (None, "")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plano", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--blanco")
    a = ap.parse_args()

    plano = json.loads(Path(a.plano).read_text(encoding="utf-8"))
    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    nombres = {h["nombre"] for h in plano["hojas"]}
    citadas = [n for g in config.get("grupos", []) for n in g["hojas"]]
    if config.get("inicio"):
        citadas.append(config["inicio"]["hoja"])
    if config.get("subtituloCelda"):
        citadas.append(config["subtituloCelda"][0])
    for n in citadas:
        if n not in nombres:
            raise SystemExit(f"La configuración nombra la hoja {n!r}, que no existe en el libro")
    blanco = captura(json.loads(Path(a.blanco).read_text(encoding="utf-8"))) if a.blanco else {}
    datos = {
        "plano": plano,
        "config": config,
        "blanco": blanco,
        "baseXlsx": base64.b64encode(Path(a.base).read_bytes()).decode("ascii"),
    }
    texto_datos = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    hf = (ASSETS / "hyperformula.full.min.js").read_text(encoding="utf-8")
    motor = (AQUI / "motor.js").read_text(encoding="utf-8")
    exportar = (AQUI / "exportar.js").read_text(encoding="utf-8")
    for nombre, js in (("HyperFormula", hf), ("motor", motor), ("exportar", exportar)):
        if "</script" in js.lower():
            raise SystemExit(f"{nombre} contiene </script> y rompería el HTML")
    html = (AQUI / "plantilla.html").read_text(encoding="utf-8")
    titulo = config.get("titulo", plano["libro"]).replace("&", "&amp;").replace("<", "&lt;")
    for marca, valor in (("__HF__", hf), ("__MOTOR__", motor), ("__EXPORTAR__", exportar),
                         ("__DATOS__", texto_datos), ("__TITULO__", titulo)):
        if html.count(marca) != 1:
            raise SystemExit(f"La plantilla debe tener {marca} una sola vez")
        html = html.replace(marca, valor)
    Path(a.salida).write_text(html, encoding="utf-8")
    print(f"{a.salida}: {len(html.encode('utf-8')) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

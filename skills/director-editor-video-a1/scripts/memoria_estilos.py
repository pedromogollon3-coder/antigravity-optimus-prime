#!/usr/bin/env python3
"""Gestiona la memoria viva de estilos, marcas y preferencias audiovisuales del usuario."""

import argparse
import json
from datetime import datetime
from pathlib import Path

DEFAULT_MEM = Path(__file__).resolve().parent.parent / "references" / "memoria-estilos.json"


def load_mem(path: Path) -> dict:
    if not path.exists():
        return {"preferencias_globales": {}, "estilos": {}, "aprendizajes": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_mem(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Consulta o actualiza la memoria viva de estilos y preferencias de video."
    )
    parser.add_argument("--archivo", default=str(DEFAULT_MEM), help="Ruta al JSON de memoria")
    sub = parser.add_subparsers(dest="accion", required=True)

    sub.add_parser("leer", help="Muestra toda la memoria viva guardada")

    p_add = sub.add_parser("guardar-estilo", help="Guarda o actualiza un estilo de marca/visual")
    p_add.add_argument("--id", required=True, help="Identificador corto (ej. marca-personal, institucional)")
    p_add.add_argument("--formato", default="16:9", help="Formato preferido (16:9, 9:16, hibrido)")
    p_add.add_argument("--paleta", default="", help="Colores HEX principales")
    p_add.add_argument("--tipografia", default="", help="Fuentes preferidas")
    p_add.add_argument("--tono", default="", help="Tono narrativo y ritmo")
    p_add.add_argument("--flujo", default="", help="Flujo principal preferido")
    p_add.add_argument("--notas", default="", help="Reglas extra del estilo")

    p_note = sub.add_parser("agregar-aprendizaje", help="Registra una preferencia o corrección aprendida")
    p_note.add_argument("texto", help="Lección aprendida o preferencia fija del usuario")

    args = parser.parse_args()
    path = Path(args.archivo)
    data = load_mem(path)

    if args.accion == "leer":
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    if args.accion == "guardar-estilo":
        data.setdefault("estilos", {})[args.id] = {
            "formato": args.formato,
            "paleta": args.paleta,
            "tipografia": args.tipografia,
            "tono": args.tono,
            "flujo_preferido": args.flujo,
            "notas": args.notas,
            "actualizado": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        save_mem(path, data)
        print(json.dumps({"ok": True, "estilo_guardado": args.id}, ensure_ascii=False))
        return

    if args.accion == "agregar-aprendizaje":
        entry = {"fecha": datetime.now().strftime("%Y-%m-%d"), "nota": args.texto}
        data.setdefault("aprendizajes", []).append(entry)
        save_mem(path, data)
        print(json.dumps({"ok": True, "aprendizaje_agregado": entry}, ensure_ascii=False))


if __name__ == "__main__":
    main()

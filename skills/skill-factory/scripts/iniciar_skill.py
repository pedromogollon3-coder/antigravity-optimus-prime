#!/usr/bin/env python3
"""Crea el esqueleto limpio de una nueva skill en el directorio indicado."""

import argparse
import os
import re
import sys

SKILL_TEMPLATE = """---
name: {name}
description: >-
  [Describir qué hace esta skill, cuándo activarla con frases naturales del
  usuario y cuál es su frontera frente a otras skills.]
---

# {title}

[Rol y propósito principal de la skill.]

## Reglas epistémicas
- No inventes datos, cifras, citas ni referencias no verificadas.
- Si falta un dato primario, márcalo explícitamente como "por verificar".

## Flujo de trabajo

### Paso 1 — Extracción y preparación
[Invocar script extractor en `scripts/` si aplica.]

### Paso 2 — Análisis y validación
[Dividir en bloques si hay muchos ítems; validar completitud con `scripts/`.]

### Paso 3 — Generación de entregables
[Generar salidas desde JSON compacto usando `scripts/`.]
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Inicializa una nueva skill modular.")
    parser.add_argument("nombre", help="Nombre de la skill (minúsculas y guiones).")
    parser.add_argument(
        "--salida",
        default=os.path.join(os.path.expanduser("~"), ".gemini", "config", "skills"),
        help="Directorio raíz de skills.",
    )
    args = parser.parse_args()

    nombre = args.nombre.strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", nombre):
        print("Error: el nombre debe usar solo minúsculas, números y guiones.", file=sys.stderr)
        return 1

    destino = os.path.join(args.salida, nombre)
    if os.path.exists(destino):
        print(f"Error: la carpeta ya existe: {destino}", file=sys.stderr)
        return 1

    for sub in ("references", "scripts", "ejemplo"):
        os.makedirs(os.path.join(destino, sub), exist_ok=True)

    title = " ".join(p.capitalize() for p in nombre.split("-"))
    skill_md = os.path.join(destino, "SKILL.md")
    with open(skill_md, "w", encoding="utf-8") as f:
        f.write(SKILL_TEMPLATE.format(name=nombre, title=title))

    print(f"Skill inicializada en: {destino}")
    print("Carpetas creadas: references/, scripts/, ejemplo/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

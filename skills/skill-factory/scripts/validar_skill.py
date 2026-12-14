#!/usr/bin/env python3
"""Valida la estructura, frontmatter, enlaces y scripts Python de una skill, y opcionalmente la empaqueta en .zip."""

import argparse
import os
import py_compile
import re
import sys
import zipfile


def parse_frontmatter(text: str) -> dict:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        return {}
    block = match.group(1)
    data = {}
    for key in ("name", "description"):
        m = re.search(rf"^{key}:\s*(.+)$", block, re.MULTILINE)
        if m:
            data[key] = m.group(1).strip()
    return data


def find_referenced_paths(text: str) -> list[str]:
    pattern = re.compile(r"(?:references|scripts|ejemplo|examples|resources)/[A-Za-z0-9_.\-/]+")
    found = sorted(set(pattern.findall(text)))
    # Ignorar comodines o placeholders como scripts/*.py o scripts/<archivo>
    return [p for p in found if "*" not in p and "<" not in p and ">" not in p]


def validate_skill(skill_dir: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        errors.append("Falta SKILL.md en la raíz de la skill.")
        return errors, warnings

    with open(skill_md, "r", encoding="utf-8") as f:
        content = f.read()

    fm = parse_frontmatter(content)
    if not fm.get("name"):
        errors.append("Frontmatter YAML sin campo 'name'.")
    if not fm.get("description"):
        errors.append("Frontmatter YAML sin campo 'description'.")

    for rel_path in find_referenced_paths(content):
        full_path = os.path.join(skill_dir, rel_path.replace("/", os.sep))
        if not os.path.exists(full_path):
            warnings.append(f"Ruta referenciada en SKILL.md no existe aún: {rel_path}")

    for root, _, files in os.walk(skill_dir):
        for fname in files:
            if fname.endswith(".py"):
                py_path = os.path.join(root, fname)
                try:
                    py_compile.compile(py_path, doraise=True)
                except py_compile.PyCompileError as exc:
                    errors.append(f"Error de sintaxis en {os.path.relpath(py_path, skill_dir)}: {exc.msg}")

    return errors, warnings


def build_zip(skill_dir: str, zip_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(zip_path)), exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(skill_dir):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fname in files:
                if fname.endswith(".pyc"):
                    continue
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, skill_dir)
                zf.write(full, rel)


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida y opcionalmente empaqueta una skill.")
    parser.add_argument("skill_dir", help="Ruta a la carpeta de la skill.")
    parser.add_argument("--zip", dest="zip_out", help="Ruta opcional para exportar .zip portátil.")
    args = parser.parse_args()

    skill_dir = os.path.abspath(args.skill_dir)
    if not os.path.isdir(skill_dir):
        print(f"Error: no existe la carpeta {skill_dir}", file=sys.stderr)
        return 1

    errors, warnings = validate_skill(skill_dir)
    print(f"Validando: {skill_dir}")
    for w in warnings:
        print(f"  [AVISO] {w}")
    for e in errors:
        print(f"  [ERROR] {e}")

    if errors:
        print(f"Resultado: FALLÓ ({len(errors)} errores, {len(warnings)} avisos)")
        return 1

    print(f"Resultado: OK (0 errores, {len(warnings)} avisos)")
    if args.zip_out:
        build_zip(skill_dir, args.zip_out)
        print(f"Paquete generado: {args.zip_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Crea una carpeta de proyecto audiovisual aislada con BRIEF.md y SHOTLIST.md."""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", text.strip().lower()).strip("-")
    return slug or "proyecto-video"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inicializa una carpeta de proyecto limpia y aislada para un video o estilo nuevo."
    )
    parser.add_argument("nombre", help="Nombre del proyecto (ej. 'anuncio-lampara-solis' o 'estilo-pixel')")
    parser.add_argument(
        "--base",
        default=str(Path.home() / "Videos" / "AntigravityStudio"),
        help="Directorio raíz donde crear el proyecto (default: ~/Videos/AntigravityStudio)",
    )
    parser.add_argument("--flujo", default="por-definir", help="Flujo elegido (flujo-1..flujo-5)")
    parser.add_argument("--formato", default="16:9", choices=["16:9", "9:16", "1:1", "4:5"], help="Relación de aspecto")
    parser.add_argument("--duracion", type=int, default=30, help="Duración objetivo en segundos")
    args = parser.parse_args()

    slug = slugify(args.nombre)
    project_dir = Path(args.base) / slug
    subdirs = ["assets", "stills", "referencias", "audio", "renders"]
    for sub in subdirs:
        (project_dir / sub).mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d %H:%M")

    brief_path = project_dir / "BRIEF.md"
    if not brief_path.exists():
        brief_path.write_text(
            f"# Brief de Producción — {args.nombre}\n\n"
            f"- **Fecha:** {today}\n"
            f"- **Flujo seleccionado:** `{args.flujo}`\n"
            f"- **Formato:** `{args.formato}`\n"
            f"- **Duración objetivo:** `{args.duracion} s`\n"
            f"- **Objetivo / Audiencia:** por definir en entrevista\n"
            f"- **Paleta y tipografía:** por definir\n"
            f"- **Audio (voz / música / subtítulos):** por definir\n"
            f"- **Presupuesto máximo Flow:** por aprobar\n",
            encoding="utf-8",
        )

    shotlist_path = project_dir / "SHOTLIST.md"
    if not shotlist_path.exists():
        shotlist_path.write_text(
            f"# Hoja de Planos (6 Capas · shot-director) — {args.nombre}\n\n"
            "| # | TC In | Propósito / Beat | Tamaño · Ángulo · Lente | Acción del sujeto | Movimiento sellado | Inicio → Fin | Fijos (Holds) | Audio / Corte | Dur |\n"
            "|---|---|---|---|---|---|---|---|---|---|\n"
            "| 01 | 00:00 | Portada / Gancho (Frame 0) | Plano medio · Nivel ojos · 35mm | ... | ... | ... | ... | Downbeat | 4s |\n",
            encoding="utf-8",
        )

    print(
        json.dumps(
            {
                "proyecto": str(project_dir),
                "subcarpetas": subdirs,
                "archivos_creados": [str(brief_path), str(shotlist_path)],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

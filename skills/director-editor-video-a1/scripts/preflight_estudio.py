#!/usr/bin/env python3
"""Preflight determinista del estudio de video A1 (binarios, skills y Google Flow CDP)."""

import argparse
import importlib.util
import json
import shutil
import urllib.request
from pathlib import Path


def check_cdp(port: int) -> dict:
    url = f"http://127.0.0.1:{port}/json/list"
    try:
        with urllib.request.urlopen(url, timeout=1.8) as resp:
            tabs = json.loads(resp.read().decode("utf-8"))
        flow_tabs = [
            t.get("url", "")
            for t in tabs
            if t.get("type") == "page"
            and ("flow.google.com" in t.get("url", "") or "labs.google/fx" in t.get("url", ""))
        ]
        in_project = any("/project/" in u for u in flow_tabs)
        return {
            "cdp_activo": True,
            "puerto": port,
            "pestanas_flow": flow_tabs,
            "en_proyecto": in_project,
        }
    except Exception:
        return {
            "cdp_activo": False,
            "puerto": port,
            "pestanas_flow": [],
            "en_proyecto": False,
        }


def run_preflight(cdp_port: int) -> dict:
    home = Path.home()
    skills_dir = home / ".gemini" / "config" / "skills"
    flow_launcher = home / "flow-mcp" / "Abrir-Flow-Login.cmd"

    binaries = {}
    for cmd in ("node", "hyperframes", "ffmpeg", "yt-dlp", "rea-video", "uv"):
        binaries[cmd] = shutil.which(cmd) is not None

    python_playwright = importlib.util.find_spec("playwright") is not None

    installed_skills = []
    if skills_dir.is_dir():
        installed_skills = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())

    key_groups = {
        "hyperframes": all(s in installed_skills for s in ("hyperframes", "hyperframes-cli")),
        "threejs_count": sum(1 for s in installed_skills if s.startswith("threejs-")),
        "remotion_count": sum(1 for s in installed_skills if s.startswith("remotion-")),
        "cinematic": all(s in installed_skills for s in ("shot-director", "still-to-film")),
        "qa_playwright": ("webapp-testing" in installed_skills) and python_playwright,
        "clonado_viral": all(s in installed_skills for s in ("rea-video", "watch")) and binaries["yt-dlp"],
    }

    flow_cdp = check_cdp(cdp_port)

    rutas_listas = {
        "flujo_1_codigo_3d": binaries["hyperframes"] and binaries["ffmpeg"] and key_groups["hyperframes"],
        "flujo_2_cine_25d": key_groups["cinematic"] and binaries["hyperframes"] and binaries["ffmpeg"],
        "flujo_3_clonado_viral": key_groups["clonado_viral"] and binaries["rea-video"],
        "flujo_4_google_flow": flow_cdp["cdp_activo"],
        "flujo_5_hibrido": binaries["hyperframes"] and flow_cdp["cdp_activo"],
    }

    alertas = []
    if not flow_cdp["cdp_activo"]:
        alertas.append(
            f"Google Flow Chrome no está abierto en puerto {cdp_port}. "
            f"Si vas a usar Flow MCP, abre: {flow_launcher}"
        )
    elif not flow_cdp["en_proyecto"]:
        alertas.append("Chrome de Flow está abierto pero sin un proyecto activo (abre o crea uno en Flow).")
    if not binaries["hyperframes"]:
        alertas.append("Falta CLI global 'hyperframes' (instalar con: npm install -g hyperframes).")
    if not binaries["ffmpeg"]:
        alertas.append("Falta FFmpeg en PATH.")

    return {
        "binarios": binaries,
        "python_playwright": python_playwright,
        "grupos_skills": key_groups,
        "google_flow": flow_cdp,
        "rutas_listas": rutas_listas,
        "alertas": alertas,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verifica herramientas, skills y estado de Google Flow CDP antes de producir un video."
    )
    parser.add_argument("--cdp-port", type=int, default=9333, help="Puerto CDP de Chrome para Flow MCP (default: 9333)")
    parser.add_argument("--compact", action="store_true", help="Salida JSON en una sola línea")
    args = parser.parse_args()

    result = run_preflight(args.cdp_port)
    if args.compact:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

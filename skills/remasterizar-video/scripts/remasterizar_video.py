#!/usr/bin/env python3
"""Remasteriza un video completo o un tramo horario específico usando ffmpeg y verifica la salida con ffprobe."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from typing import Any

from inspeccionar_video import build_summary, format_hms, resolve_video_path


def parse_timestamp(value: str) -> float:
    """Convierte formatos como '2:57', '00:02:57', '177', '2m57s', '90s' a segundos."""
    raw = value.strip().lower()
    if not raw:
        raise ValueError("Marca de tiempo vacía.")

    if re.fullmatch(r"\d+(?:\.\d+)?", raw):
        return float(raw)

    hms_match = re.fullmatch(r"(?:(\d+):)?(\d{1,2}):(\d{1,2}(?:\.\d+)?)", raw)
    if hms_match:
        h = int(hms_match.group(1) or 0)
        m = int(hms_match.group(2))
        s = float(hms_match.group(3))
        if m >= 60 or s >= 60:
            raise ValueError(f"Minutos o segundos fuera de rango en '{value}'.")
        return h * 3600 + m * 60 + s

    word_match = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s?)?", raw)
    if word_match and any(word_match.groups()):
        h = int(word_match.group(1) or 0)
        m = int(word_match.group(2) or 0)
        s = float(word_match.group(3) or 0)
        return h * 3600 + m * 60 + s

    raise ValueError(f"Formato de tiempo no reconocido: '{value}'. Usa SS, MM:SS o HH:MM:SS.")


def format_ffmpeg_time(seconds: float) -> str:
    h = int(seconds // 3600)
    rem = seconds - h * 3600
    m = int(rem // 60)
    s = rem - m * 60
    if abs(s - round(s)) < 1e-3:
        return f"{h:02d}:{m:02d}:{int(round(s)):02d}"
    return f"{h:02d}:{m:02d}:{s:06.3f}"


def format_tag_time(seconds: float) -> str:
    total = int(round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h:02d}h{m:02d}m{s:02d}s"
    return f"{m:02d}m{s:02d}s"


def compute_target_1080_size(width: int, height: int) -> tuple[int, int]:
    """Calcula dimensiones pares para escalar a 1080p respetando relación de aspecto."""
    if width <= 0 or height <= 0:
        return 1920, 1080
    if width >= height:
        # Horizontal o cuadrado: fija ancho máx 1920 o alto 1080 según aspecto
        if width / height >= 16 / 9:
            target_w = 1920
            target_h = int(round(height * (1920 / width) / 2)) * 2
        else:
            target_h = 1080
            target_w = int(round(width * (1080 / height) / 2)) * 2
    else:
        # Vertical (ej. 9:16)
        target_w = 1080
        target_h = int(round(height * (1080 / width) / 2)) * 2
    return max(2, target_w), max(2, target_h)


def build_filter_chains(
    preset: str,
    src_info: dict[str, Any],
    deinterlace_mode: str,
    crop: str | None,
) -> tuple[str, str | None]:
    v_info = src_info.get("video") or {}
    a_info = src_info.get("audio")
    w = int(v_info.get("width") or 1280)
    h = int(v_info.get("height") or 720)
    is_interlaced = bool(v_info.get("entrelazado"))

    vf_parts: list[str] = []
    if deinterlace_mode == "on" or (deinterlace_mode == "auto" and is_interlaced):
        vf_parts.append("bwdif=mode=send_frame:parity=auto:deint=all")

    if crop:
        vf_parts.append(f"crop={crop}")

    if preset == "A":
        vf_parts.extend(
            [
                "deblock=filter=weak:block=4:alpha=0.06:beta=0.03",
                "hqdn3d=1.2:1.2:2.5:2.5",
                "cas=strength=0.35",
            ]
        )
        af = "loudnorm=I=-16:TP=-1.5:LRA=11" if a_info else None
    elif preset == "B":
        tw, th = compute_target_1080_size(w, h)
        vf_parts.extend(
            [
                "deblock=filter=weak:block=4:alpha=0.08:beta=0.04",
                "hqdn3d=1.5:1.5:3.0:3.0",
                f"scale={tw}:{th}:flags=lanczos",
                "eq=contrast=1.04:brightness=0.01:saturation=1.06:gamma=1.02",
                "cas=strength=0.45",
            ]
        )
        af = "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11" if a_info else None
    elif preset == "C":
        vf_parts.append("hqdn3d=1.2:1.2:2.5:2.5")
        if max(w, h) < 1280:
            tw, th = compute_target_1080_size(w, h)
            vf_parts.append(f"scale={tw}:{th}:flags=lanczos")
        vf_parts.append("cas=strength=0.35")
        af = "loudnorm=I=-16:TP=-1.5:LRA=11" if a_info else None
    else:
        raise ValueError(f"Preset desconocido: {preset}. Usa A, B o C.")

    return ",".join(vf_parts), af


def default_output_path(input_path: str, preset: str, start_s: float | None, end_s: float | None) -> str:
    folder = os.path.dirname(input_path)
    stem = os.path.splitext(os.path.basename(input_path))[0]
    safe_stem = re.sub(r"\s+", " ", stem).strip()[:60].strip()
    if start_s is not None and end_s is not None:
        tramo = f"{format_tag_time(start_s)}_{format_tag_time(end_s)}"
    elif start_s is not None:
        tramo = f"desde_{format_tag_time(start_s)}"
    else:
        tramo = "completo"

    candidate = os.path.join(folder, f"{safe_stem}_remaster_{preset}_{tramo}.mp4")
    idx = 2
    while os.path.exists(candidate):
        candidate = os.path.join(folder, f"{safe_stem}_remaster_{preset}_{tramo}_v{idx}.mp4")
        idx += 1
    return candidate


def main() -> int:
    parser = argparse.ArgumentParser(description="Remasteriza un video o tramo con ffmpeg.")
    parser.add_argument("--entrada", required=True, help="Ruta al video o carpeta que contiene el video.")
    parser.add_argument("--inicio", help="Inicio del tramo (ej. 2:57, 00:02:57, 177).")
    parser.add_argument("--fin", help="Fin del tramo (ej. 3:57, 00:03:57).")
    parser.add_argument("--duracion", help="Duración del tramo alternativa a --fin (ej. 60, 1:00).")
    parser.add_argument("--preset", choices=("A", "B", "C"), default="B", help="Preset: A (Natural), B (1080p+Color/Audio), C (Rápido/Ligero).")
    parser.add_argument("--crf", type=int, help="Calidad libx264 (menor = más calidad/peso). Por defecto: A=19, B=18, C=21.")
    parser.add_argument("--x264-preset", help="Velocidad libx264 (ultrafast..slow). Por defecto: A/B=medium, C=fast.")
    parser.add_argument("--ar", type=int, default=48000, help="Frecuencia de muestreo de audio en Hz (default: 48000).")
    parser.add_argument("--deinterlace", choices=("auto", "on", "off"), default="auto", help="Desentrelazado (default: auto).")
    parser.add_argument("--crop", help="Recorte opcional W:H:X:Y (ej. 1280:680:0:20).")
    parser.add_argument("--salida", help="Ruta del MP4 de salida. Por defecto se crea junto al original sin sobrescribirlo.")
    parser.add_argument("--sobrescribir", action="store_true", help="Permite sobrescribir --salida si ya existe.")
    parser.add_argument("--simular", action="store_true", help="Muestra el comando ffmpeg sin ejecutarlo.")
    args = parser.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("Error: ffmpeg y ffprobe deben estar instalados y en PATH.", file=sys.stderr)
        return 1

    if args.fin and args.duracion:
        print("Error: usa --fin o --duracion, no ambos a la vez.", file=sys.stderr)
        return 1

    try:
        video_path, candidates = resolve_video_path(args.entrada)
        if len(candidates) > 1 and os.path.isdir(os.path.abspath(args.entrada)):
            print(
                "Error: hay varios videos en la carpeta; indica la ruta exacta del archivo con --entrada.\n"
                + "\n".join(f" - {c}" for c in candidates),
                file=sys.stderr,
            )
            return 1
        src_info = build_summary(video_path, candidates, do_crop=False, check_gpu=False)
    except Exception as exc:
        print(f"Error inspeccionando entrada: {exc}", file=sys.stderr)
        return 1

    src_duration = src_info.get("duracion_s")
    try:
        start_s = parse_timestamp(args.inicio) if args.inicio else None
        if args.fin:
            end_s = parse_timestamp(args.fin)
            base_start = start_s or 0.0
            if end_s <= base_start:
                raise ValueError("--fin debe ser mayor que --inicio.")
            dur_s = end_s - base_start
        elif args.duracion:
            dur_s = parse_timestamp(args.duracion)
            if dur_s <= 0:
                raise ValueError("--duracion debe ser mayor que 0.")
            end_s = (start_s or 0.0) + dur_s
        else:
            dur_s = None
            end_s = None
    except ValueError as exc:
        print(f"Error en tiempo: {exc}", file=sys.stderr)
        return 1

    if src_duration is not None and start_s is not None and start_s >= src_duration:
        print(f"Error: --inicio ({format_hms(start_s)}) supera la duración del video ({format_hms(src_duration)}).", file=sys.stderr)
        return 1

    out_path = os.path.abspath(args.salida) if args.salida else default_output_path(video_path, args.preset, start_s, end_s)
    if os.path.abspath(out_path) == os.path.abspath(video_path):
        print("Error: la ruta de salida no puede ser igual al archivo original.", file=sys.stderr)
        return 1
    if os.path.exists(out_path) and not args.sobrescribir:
        print(f"Error: el archivo de salida ya existe: {out_path} (usa --sobrescribir o deja --salida vacío).", file=sys.stderr)
        return 1

    default_crf = {"A": 19, "B": 18, "C": 21}[args.preset]
    default_x264 = {"A": "medium", "B": "medium", "C": "fast"}[args.preset]
    crf = args.crf if args.crf is not None else default_crf
    x264_preset = args.x264_preset or default_x264

    vf, af = build_filter_chains(args.preset, src_info, args.deinterlace, args.crop)

    cmd = ["ffmpeg", "-y" if args.sobrescribir or not os.path.exists(out_path) else "-n"]
    if start_s is not None:
        cmd.extend(["-ss", format_ffmpeg_time(start_s)])
    cmd.extend(["-i", video_path])
    if dur_s is not None:
        cmd.extend(["-t", f"{dur_s:.3f}".rstrip("0").rstrip(".")])

    cmd.extend(["-vf", vf, "-c:v", "libx264", "-preset", x264_preset, "-crf", str(crf), "-pix_fmt", "yuv420p"])
    if af:
        cmd.extend(["-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", str(args.ar)])
    else:
        cmd.append("-an")
    cmd.extend(["-movflags", "+faststart", out_path])

    if args.simular:
        plan = {
            "modo": "simulacion",
            "entrada": video_path,
            "salida": out_path,
            "preset": args.preset,
            "tramo": {"inicio_s": start_s, "duracion_s": dur_s},
            "comando": " ".join(shlex.quote(c) for c in cmd),
        }
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        print(f"Error: ffmpeg terminó con código {proc.returncode}.", file=sys.stderr)
        return proc.returncode

    out_info = build_summary(out_path, [out_path], do_crop=False, check_gpu=False)
    report = {
        "estado": "ok",
        "entrada": {
            "archivo": src_info["archivo"],
            "duracion_hms": src_info["duracion_hms"],
            "tamano_mb": src_info["tamano_mb"],
            "video": src_info["video"],
            "audio": src_info["audio"],
        },
        "salida": {
            "archivo": out_info["archivo"],
            "duracion_hms": out_info["duracion_hms"],
            "tamano_mb": out_info["tamano_mb"],
            "video": out_info["video"],
            "audio": out_info["audio"],
        },
        "preset": args.preset,
        "crf": crf,
        "x264_preset": x264_preset,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

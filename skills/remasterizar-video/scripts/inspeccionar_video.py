#!/usr/bin/env python3
"""Inspecciona un archivo de video (o carpeta con video) usando ffprobe/ffmpeg y devuelve un resumen JSON."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from typing import Any

VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".flv", ".ts", ".m4v", ".wmv"}


def format_hms(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "desconocida"
    total = int(round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def parse_fps(rate_str: str | None) -> float | None:
    if not rate_str or rate_str == "0/0":
        return None
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            d = float(den)
            return round(float(num) / d, 3) if d != 0 else None
        except ValueError:
            return None
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return None


def resolve_video_path(entrada: str) -> tuple[str, list[str]]:
    """Resuelve ruta de archivo o busca videos originales en una carpeta."""
    path = os.path.abspath(entrada)
    if os.path.isfile(path):
        return path, [path]
    if os.path.isdir(path):
        all_videos = [
            os.path.join(path, name)
            for name in sorted(os.listdir(path))
            if os.path.isfile(os.path.join(path, name))
            and os.path.splitext(name)[1].lower() in VIDEO_EXTS
        ]
        originals = [
            p
            for p in all_videos
            if not os.path.basename(p).lower().startswith("remaster_")
            and "_remaster" not in os.path.splitext(os.path.basename(p))[0].lower()
        ]
        candidates = originals if originals else all_videos
        if not candidates:
            raise FileNotFoundError(f"No se encontraron archivos de video en la carpeta: {path}")
        candidates.sort(key=lambda p: os.path.getsize(p), reverse=True)
        return candidates[0], candidates
    raise FileNotFoundError(f"No existe el archivo o carpeta: {path}")


def run_ffprobe(video_path: str) -> dict[str, Any]:
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe no está disponible en PATH.")
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        video_path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe falló ({proc.returncode}): {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def detect_crop(video_path: str, duration_s: float | None) -> str | None:
    if not shutil.which("ffmpeg"):
        return None
    seek_s = int(max(1.0, (duration_s or 30.0) * 0.2))
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-ss",
        str(seek_s),
        "-i",
        video_path,
        "-t",
        "3",
        "-vf",
        "cropdetect=24:2:0",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    matches = re.findall(r"crop=(\d+:\d+:\d+:\d+)", proc.stderr)
    return matches[-1] if matches else None


def detect_h264_encoders() -> list[str]:
    if not shutil.which("ffmpeg"):
        return []
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        return []
    candidates = ("libx264", "h264_nvenc", "h264_amf", "h264_qsv")
    found = []
    for enc in candidates:
        if re.search(rf"\b{re.escape(enc)}\b", proc.stdout):
            found.append(enc)
    return found


def build_summary(video_path: str, candidates: list[str], do_crop: bool, check_gpu: bool) -> dict[str, Any]:
    raw = run_ffprobe(video_path)
    fmt = raw.get("format", {})
    streams = raw.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration_s = float(fmt["duration"]) if fmt.get("duration") else None
    size_bytes = int(fmt["size"]) if fmt.get("size") else os.path.getsize(video_path)

    field_order = (v_stream or {}).get("field_order", "unknown")
    is_interlaced = field_order not in ("progressive", "unknown", None, "")

    v_bitrate = (v_stream or {}).get("bit_rate")
    a_bitrate = (a_stream or {}).get("bit_rate")

    result: dict[str, Any] = {
        "archivo": video_path,
        "candidatos_en_carpeta": candidates if len(candidates) > 1 else [],
        "contenedor": fmt.get("format_name"),
        "duracion_s": round(duration_s, 3) if duration_s is not None else None,
        "duracion_hms": format_hms(duration_s),
        "tamano_bytes": size_bytes,
        "tamano_mb": round(size_bytes / (1024 * 1024), 2),
        "bitrate_total_kbps": round(int(fmt["bit_rate"]) / 1000, 1) if fmt.get("bit_rate") else None,
        "video": {
            "codec": (v_stream or {}).get("codec_name"),
            "perfil": (v_stream or {}).get("profile"),
            "width": (v_stream or {}).get("width"),
            "height": (v_stream or {}).get("height"),
            "pix_fmt": (v_stream or {}).get("pix_fmt"),
            "fps": parse_fps((v_stream or {}).get("r_frame_rate")),
            "field_order": field_order,
            "entrelazado": is_interlaced,
            "bitrate_kbps": round(int(v_bitrate) / 1000, 1) if v_bitrate else None,
        }
        if v_stream
        else None,
        "audio": {
            "codec": a_stream.get("codec_name"),
            "sample_rate": int(a_stream["sample_rate"]) if a_stream.get("sample_rate") else None,
            "channels": a_stream.get("channels"),
            "channel_layout": a_stream.get("channel_layout"),
            "bitrate_kbps": round(int(a_bitrate) / 1000, 1) if a_bitrate else None,
        }
        if a_stream
        else None,
    }

    if do_crop and v_stream:
        suggested = detect_crop(video_path, duration_s)
        w, h = v_stream.get("width"), v_stream.get("height")
        result["crop_sugerido"] = suggested if suggested and suggested != f"{w}:{h}:0:0" else None

    if check_gpu:
        result["encoders_h264_compilados"] = detect_h264_encoders()

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspecciona un video o carpeta con ffprobe.")
    parser.add_argument("--entrada", required=True, help="Ruta al archivo de video o carpeta que lo contiene.")
    parser.add_argument("--cropdetect", action="store_true", help="Muestrea 3s para detectar bordes negros.")
    parser.add_argument("--check-gpu", action="store_true", help="Lista encoders H.264 disponibles en ffmpeg.")
    parser.add_argument("--salida", help="Ruta opcional para guardar el JSON.")
    args = parser.parse_args()

    try:
        video_path, candidates = resolve_video_path(args.entrada)
        summary = build_summary(video_path, candidates, args.cropdetect, args.check_gpu)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    output_json = json.dumps(summary, ensure_ascii=False, indent=2)
    if args.salida:
        out_path = os.path.abspath(args.salida)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output_json + "\n")
    print(output_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

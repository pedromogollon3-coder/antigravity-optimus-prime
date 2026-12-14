#!/usr/bin/env python3
"""Calculadora determinista de créditos Google Flow y rejilla musical BPM."""

import argparse
import json


def calc_omni_credits(seconds: float, resolution: str) -> int:
    sec = max(3, min(15, round(seconds)))
    if resolution == "360p":
        base = sec if sec <= 10 else 10 + (sec - 10) * 2
        return int(base)
    if resolution == "720p":
        base = sec * 3 if sec <= 10 else 30 + (sec - 10) * 6
        return int(base)
    raise ValueError(f"Resolución no soportada: {resolution}")


def calc_scene(spec: str) -> dict:
    """
    Formato de escena:
      nano:<cantidad>          -> Nano Banana 3 stills (0 cr)
      omni360:<segundos>       -> Omni 1.2 Flash 360p
      omni720:<segundos>       -> Omni 1.2 Flash 720p
      veo:<cantidad>           -> Veo 3.1 Lite (8 s, 10 cr c/u)
      code:<segundos>          -> HyperFrames / Three.js / Still-to-Film (0 cr)
    """
    parts = spec.strip().lower().split(":")
    if len(parts) != 2:
        raise ValueError(f"Formato inválido '{spec}'. Usa tipo:valor (ej. omni360:5, omni720:8, nano:4, veo:1, code:30).")
    kind, raw_val = parts[0], float(parts[1])

    if kind == "nano":
        return {"tipo": "Nano Banana 3 (stills 2K)", "cantidad": int(raw_val), "duracion_s": 0, "creditos": 0}
    if kind == "code":
        return {"tipo": "Código (HyperFrames/Three.js/2.5D)", "cantidad": 1, "duracion_s": raw_val, "creditos": 0}
    if kind == "omni360":
        cr = calc_omni_credits(raw_val, "360p")
        return {"tipo": "Omni 1.2 Flash (360p)", "cantidad": 1, "duracion_s": raw_val, "creditos": cr}
    if kind == "omni720":
        cr = calc_omni_credits(raw_val, "720p")
        return {"tipo": "Omni 1.2 Flash (720p)", "cantidad": 1, "duracion_s": raw_val, "creditos": cr}
    if kind == "veo":
        qty = int(raw_val)
        return {"tipo": "Veo 3.1 - Lite (8s fijos)", "cantidad": qty, "duracion_s": qty * 8, "creditos": qty * 10}
    raise ValueError(f"Tipo desconocido '{kind}'. Válidos: nano, omni360, omni720, veo, code.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calcula créditos exactos de Google Flow y rejilla de edición BPM."
    )
    parser.add_argument(
        "--escenas",
        nargs="+",
        required=True,
        help="Lista de escenas en formato tipo:valor (ej. nano:4 omni360:5 omni360:5 omni720:8 veo:1 code:20)",
    )
    parser.add_argument("--bpm", type=float, default=120.0, help="Tempo musical en BPM para rejilla de cortes (default: 120)")
    parser.add_argument("--cupo-diario", type=int, default=50, help="Créditos diarios disponibles (default: 50 gratis)")
    args = parser.parse_args()

    desglose = [calc_scene(s) for s in args.escenas]
    total_creditos = sum(x["creditos"] for x in desglose)
    total_duracion = sum(x["duracion_s"] for x in desglose)

    beat_s = round(60.0 / args.bpm, 3)
    bar_4_4_s = round(240.0 / args.bpm, 3)

    alertas = []
    if total_creditos > args.cupo_diario:
        alertas.append(
            f"El total ({total_creditos} cr.) supera el cupo diario configurado ({args.cupo_diario} cr.). "
            "Sugerencia: pasa borradores a omni360 o reduce clips >10 s."
        )
    for idx, item in enumerate(desglose, 1):
        if item["creditos"] > 25:
            alertas.append(
                f"Escena #{idx} ({item['tipo']}, {item['duracion_s']}s = {item['creditos']} cr.) supera el límite "
                "default max_credits=25 de Flow MCP; requiere subir max_credits con aprobación del usuario."
            )
        if "Omni" in item["tipo"] and item["duracion_s"] > 10:
            alertas.append(
                f"Escena #{idx} pasa de 10 s: del segundo 11 al 15 cada segundo cuesta el doble. "
                "Conviene dividir en 2 planos encadenados."
            )

    salida = {
        "resumen": {
            "total_creditos": total_creditos,
            "cupo_diario": args.cupo_diario,
            "saldo_estimado_restante": args.cupo_diario - total_creditos,
            "duracion_total_video_s": round(total_duracion, 2),
        },
        "rejilla_musical": {
            "bpm": args.bpm,
            "un_beat_s": beat_s,
            "un_compas_4_4_s": bar_4_4_s,
        },
        "desglose": desglose,
        "alertas": alertas,
    }
    print(json.dumps(salida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

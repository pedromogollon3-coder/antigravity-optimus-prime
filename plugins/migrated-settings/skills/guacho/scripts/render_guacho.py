#!/usr/bin/env python3
"""
render_guacho.py — Convierte un guacho.json en un guacho visual (HTML + PDF + PNG).

Uso:
    python render_guacho.py guacho.json --salida carpeta [--nombre guacho] [--sin-pdf]

Produce en la carpeta de salida:
    <nombre>.html            página autocontenida (abre en cualquier navegador)
    <nombre>.pdf             tamaño carta, una hoja por página del JSON
    <nombre>_p1.png, ...     vista previa de cada página (para revisar visualmente)
    <nombre>_trazabilidad.md cada cifra con su referencia en el informe fuente

La página se ajusta sola: el contenido se escala (zoom 0,72–1,25) hasta llenar
la hoja sin desbordar. Si aun al mínimo no cabe, el script termina con código 2
e indica qué página hay que recortar.
"""
import argparse
import html
import json
import math
import re
import sys
from pathlib import Path

# ----------------------------------------------------------------------------
# Temas de color
# ----------------------------------------------------------------------------
TEMAS = {
    "azul": dict(primario="#1F4E79", oscuro="#13314D", secundario="#2E8B7A", acento="#E0A526",
                 tinta="#1C2733", suave="#5B6B7D", panel="#F4F7FA", linea="#DCE3EA",
                 series=["#1F4E79", "#2E8B7A", "#E0A526", "#8FA3B8", "#B5523B", "#5DA5DA"]),
    "pizarra": dict(primario="#2B3A4C", oscuro="#222E3C", secundario="#7AA98A", acento="#D4A017",
                    tinta="#26313D", suave="#5F6B78", panel="#F6F7F9", linea="#DDE1E6",
                    series=["#2B3A4C", "#7AA98A", "#D4A017", "#8D96A1", "#A65D57", "#5E7FA3"]),
    "vino": dict(primario="#7A1F2B", oscuro="#55141D", secundario="#2F6E8C", acento="#D9A21B",
                 tinta="#2A1E21", suave="#6E5A5E", panel="#FAF6F6", linea="#E8DCDD",
                 series=["#7A1F2B", "#2F6E8C", "#D9A21B", "#A8949A", "#4F8A5B", "#C46A4A"]),
    "verde": dict(primario="#1E5E3B", oscuro="#14432A", secundario="#2F6E8C", acento="#D9A21B",
                  tinta="#1B2A22", suave="#55665C", panel="#F4F8F5", linea="#DCE6DF",
                  series=["#1E5E3B", "#2F6E8C", "#D9A21B", "#93A89A", "#B5523B", "#6AAE7E"]),
}
SEM = {"verde": "#2E9E5B", "amarillo": "#E5A800", "rojo": "#D0453A", "gris": "#9AA5B1"}

# ----------------------------------------------------------------------------
# Íconos (24×24, trazo). Dibujos propios y simples.
# ----------------------------------------------------------------------------
ICONOS = {
    "personas": '<circle cx="9" cy="7" r="3.5"/><path d="M2 21v-1a7 7 0 0 1 14 0v1"/><circle cx="17.5" cy="8" r="2.5"/><path d="M17 13.5a5 5 0 0 1 5 5V20"/>',
    "dinero": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 10v4M18 10v4"/>',
    "edificio": '<path d="M3 21h18M5 21V8l7-5 7 5v13M9 11h2M13 11h2M9 15h2M13 15h2"/>',
    "obra": '<path d="M3 21h10M5 21V4h12M5 4l12 7M17 4v4M15 8h4v3h-4z"/>',
    "agua": '<path d="M12 3s6.5 7 6.5 11.5a6.5 6.5 0 0 1-13 0C5.5 10 12 3 12 3z"/><path d="M9 15a3 3 0 0 0 3 3"/>',
    "vivienda": '<path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-5h4v5"/>',
    "salud": '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
    "educacion": '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>',
    "energia": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "alimento": '<path d="M3 11h18a9 9 0 0 1-18 0zM8 7c0-2 2-2 2-4M13 7c0-2 2-2 2-4"/>',
    "transporte": '<path d="M2 6h11v10H2zM13 10h5l3 3v3h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
    "vialidad": '<path d="M8 3L4 21M16 3l4 18M12 4v3M12 10v3M12 16v4"/>',
    "alerta": '<path d="M12 3l10 18H2zM12 10v5M12 18h.01"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
    "calendario": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "grafico": '<path d="M3 3v18h18M7 15l4-4 3 3 6-7"/>',
    "documento": '<path d="M6 2h9l5 5v15H6zM14 2v6h6M9 13h8M9 17h8"/>',
    "ubicacion": '<path d="M12 22s7-7 7-12a7 7 0 0 0-14 0c0 5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    "reloj": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "industria": '<path d="M2 21h20M3 21V11l6 4v-4l6 4V5h4v16"/>',
    "seguridad": '<path d="M12 2l8 4v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6z"/>',
    "ambiente": '<path d="M5 20c0-9 6-15 15-15 0 9-6 15-15 15zM5 20l8-8"/>',
    "meta": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "gente_mano": '<circle cx="12" cy="6" r="3"/><path d="M6 21v-4a6 6 0 0 1 12 0v4"/>',
    "comunicacion": '<path d="M4 5h16v11H9l-5 4z"/>',
    "tecnologia": '<rect x="3" y="4" width="18" height="12" rx="1"/><path d="M8 20h8M12 16v4"/>',
    "petroleo": '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/><path d="M4 21h16"/>',
    "agro": '<path d="M12 21V9M12 13c-4 0-6-3-6-6 4 0 6 3 6 6zM12 11c4 0 6-3 6-6-4 0-6 3-6 6z"/>',
}


def icono(nombre, tam=18, color="currentColor"):
    cuerpo = ICONOS.get(nombre or "", None)
    if not cuerpo:
        return ""
    return (f'<svg class="ico" width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</svg>')


# ----------------------------------------------------------------------------
# Formato numérico venezolano
# ----------------------------------------------------------------------------
def _ve(x, dec):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt(v, formato="auto", dec=None, unidad="", prefijo=""):
    """Formatea un número al estilo venezolano (1.234.567,89)."""
    if v is None:
        return "—"
    if isinstance(v, str):
        return v
    a = abs(v)
    f = formato or "auto"
    if f == "auto":
        if a >= 1_000_000:
            f = "compacto"
        elif float(v).is_integer():
            f = "entero"
        else:
            f = "decimal1"
    if f == "entero":
        s = _ve(v, 0)
    elif f == "decimal1":
        s = _ve(v, 1 if dec is None else dec)
    elif f in ("decimal", "moneda"):
        s = _ve(v, 2 if dec is None else dec)
    elif f == "porcentaje":
        d = dec if dec is not None else (0 if float(v).is_integer() else 1)
        s = _ve(v, d) + " %"
    elif f in ("compacto", "compacto_corto"):
        corto = f == "compacto_corto"
        d = 1 if dec is None else dec
        if a >= 1e12:
            s = _ve(v / 1e12, d) + (" B" if corto else " billones")
        elif a >= 1e9:
            s = _ve(v / 1e9, d) + (" mil M" if corto else " mil millones")
        elif a >= 1e6:
            s = _ve(v / 1e6, d) + (" M" if corto else " millones")
        elif a >= 1e3:
            s = _ve(v / 1e3, d) + (" mil")
        else:
            s = _ve(v, 0 if float(v).is_integer() else 1)
        s = re.sub(r",0 ", " ", s)
    else:
        s = _ve(v, 0)
    return f"{prefijo}{s}{(' ' + unidad) if unidad else ''}"


def esc(t):
    """Escapa HTML y convierte **negritas**."""
    if t is None:
        return ""
    s = html.escape(str(t))
    # Un número nunca queda separado de su unidad al saltar de línea («387,4 M», «Bs. 1.676»).
    s = re.sub(r"(\d) (M|MM|mil|millones|%|km|h|L/s)(?=[\s.,;:)»]|$)", "\\1\u00a0\\2", s)
    s = re.sub(r"(Bs\.|US\$) (\d)", "\\1\u00a0\\2", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def envolver(texto, maxc, lineas=2):
    palabras = str(texto).split()
    out, act = [], ""
    for p in palabras:
        if len(act) + len(p) + (1 if act else 0) <= maxc:
            act = f"{act} {p}".strip()
        else:
            if act:
                out.append(act)
            act = p
    if act:
        out.append(act)
    if len(out) > lineas:
        out = out[:lineas]
        out[-1] = out[-1][: max(1, maxc - 1)].rstrip() + "…"
    return out or [""]


def tspans(lineas, x, y0, dy):
    return "".join(f'<tspan x="{x}" y="{y0 + i * dy:.1f}">{html.escape(l)}</tspan>' for i, l in enumerate(lineas))


# ----------------------------------------------------------------------------
# Componentes
# ----------------------------------------------------------------------------
class Ctx:
    def __init__(self, tema):
        self.t = tema
        self.avisos = []
        self.traza = []

    def ref(self, bloque, dato, valor, ref):
        self.traza.append((bloque, dato, valor, ref or ""))


def cabecera_bloque(b, ico=None):
    t = b.get("titulo")
    if not t:
        return ""
    return f'<h3>{icono(b.get("icono") or ico, 13)}<span>{esc(t)}</span></h3>'


def c_mensaje(b, ctx):
    etq = b.get("etiqueta", "Mensaje central")
    txt = b.get("texto", "")
    if len(txt) > 240:
        ctx.avisos.append(f"Mensaje central largo ({len(txt)} caracteres); ideal < 200.")
    return (f'<div class="mensaje"><div class="mensaje-etq">{esc(etq)}</div>'
            f'<div class="mensaje-txt">{esc(txt)}</div></div>')


def _flecha(tendencia, sentido):
    if tendencia not in ("sube", "baja", "igual"):
        return "", "gris"
    simb = {"sube": "▲", "baja": "▼", "igual": "■"}[tendencia]
    if tendencia == "igual":
        col = "gris"
    else:
        bueno = (tendencia == "sube") == (sentido != "malo")
        col = "verde" if bueno else "rojo"
    return simb, col


def c_kpis(b, ctx):
    items = b.get("items", [])
    if len(items) > 8:
        ctx.avisos.append(f"Bloque KPI con {len(items)} cifras; un guacho rinde mejor con 4–6.")
    w = b["_ancho"]
    cols = b.get("columnas") or max(1, min(len(items), round(w / 3) if w >= 6 else (2 if w >= 4 else 1)))
    t = ctx.t
    tarjetas = []
    for it in items:
        estado = it.get("estado")
        borde = SEM.get(estado, t["primario"]) if estado else t["primario"]
        simb, colvar = _flecha(it.get("tendencia"), it.get("sentido"))
        var = ""
        if it.get("variacion"):
            var = (f'<span class="kpi-var" style="color:{SEM[colvar]}">{simb} {esc(it["variacion"])}</span>')
        nota = f'<div class="kpi-nota">{esc(it["nota"])}</div>' if it.get("nota") else ""
        ico = icono(it.get("icono"), 17, "#fff")
        icohtml = f'<div class="kpi-ico" style="background:{borde}">{ico}</div>' if ico else ""
        ctx.ref(b.get("titulo") or "Cifras clave", it.get("etiqueta"), it.get("valor"), it.get("ref"))
        # Las cifras no se parten: si son largas para la columna, se reduce la letra.
        largo = len(str(it.get("valor", "")))
        espacio = (w / cols) * 4.6 - (3 if ico else 0)  # caracteres que caben a 22 px
        tam = 22 if largo <= espacio else max(13, round(22 * espacio / largo))
        if largo > 14:
            ctx.avisos.append(f"Cifra KPI larga «{it.get('valor')}»: abrevie (p. ej. «Bs. 1,9 mil M») y pase el detalle a la nota.")
        tarjetas.append(
            f'<div class="kpi" style="border-top-color:{borde}">'
            f'<div class="kpi-top">{icohtml}<div class="kpi-val" style="font-size:{tam}px">{esc(it.get("valor"))}</div></div>'
            f'<div class="kpi-etq">{esc(it.get("etiqueta"))}</div>{var}{nota}</div>')
    return f'{cabecera_bloque(b)}<div class="kpis" style="grid-template-columns:repeat({cols},1fr)">{"".join(tarjetas)}</div>'


def c_cifra_grande(b, ctx):
    t = ctx.t
    ctx.ref(b.get("titulo") or "Cifra", b.get("etiqueta"), b.get("valor"), b.get("ref"))
    ico = icono(b.get("icono"), 34, t["primario"])
    largo = len(str(b.get("valor", "")))
    espacio = b["_ancho"] * 2.1 - (1.5 if ico else 0)
    tam = 34 if largo <= espacio else max(18, round(34 * espacio / largo))
    ctxt = f'<div class="hero-ctx">{esc(b["contexto"])}</div>' if b.get("contexto") else ""
    return (f'{cabecera_bloque(b)}<div class="hero">{ico}<div><div class="hero-val" style="font-size:{tam}px">{esc(b.get("valor"))}</div>'
            f'<div class="hero-etq">{esc(b.get("etiqueta"))}</div>{ctxt}</div></div>')


def ancho_svg(b):
    """Ancho del lienzo SVG ≈ ancho real del bloque en px, para que la letra no cambie de tamaño."""
    por_col = 83.75 if b.get("_horizontal") else 63.75
    return max(260, int(b["_ancho"] * por_col - 31))


def _leyenda(series, colores):
    return '<div class="leyenda">' + "".join(
        f'<span><i style="background:{c}"></i>{esc(s)}</span>' for s, c in zip(series, colores)) + "</div>"


def c_barras(b, ctx):
    t = ctx.t
    datos = b.get("datos", [])
    if len(datos) > 12:
        ctx.avisos.append(f"Gráfico de barras con {len(datos)} categorías; agrupe el resto en «Otros».")
    series = b.get("series")
    formato, unidad, pref = b.get("formato", "auto"), b.get("unidad", ""), b.get("prefijo", "")
    fmtv = lambda v: fmt(v, formato, b.get("decimales"), unidad if b.get("unidad_en_etiqueta") else "", pref)
    dest = b.get("destacar")
    orient = b.get("orientacion", "horizontal")
    for d in datos:
        ctx.ref(b.get("titulo") or "Barras", d.get("etiqueta"),
                d.get("valor") if not series else d.get("valores"), d.get("ref"))
    valores = [v for d in datos for v in (d.get("valores") if series else [d.get("valor", 0)]) if v is not None]
    vmax = max(valores + [b.get("meta") or 0, 1e-9])
    ns = len(series) if series else 1
    colores = t["series"][:ns] if series else None
    unidad_txt = f'<div class="unidad">{esc(unidad)}</div>' if unidad and not b.get("unidad_en_etiqueta") else ""

    if orient == "horizontal":
        W = ancho_svg(b)
        lab_w = b.get("ancho_etiqueta", min(150, int(W * 0.32)))
        val_w = 62
        bh = 15 if ns == 1 else 10
        gap_s = 2
        fila = bh * ns + gap_s * (ns - 1) + 11
        H = fila * len(datos) + 6
        area = W - lab_w - val_w
        out = []
        for i, d in enumerate(datos):
            y = 4 + i * fila
            lines = envolver(d.get("etiqueta", ""), int(lab_w / 6.3), 2)
            cy = y + (fila - 11) / 2
            ty = cy - (len(lines) - 1) * 6 + 4
            out.append(f'<text x="{lab_w - 8}" text-anchor="end" class="sv-lab">{tspans(lines, lab_w - 8, ty, 12)}</text>')
            vals = d.get("valores") if series else [d.get("valor", 0)]
            for k, v in enumerate(vals):
                if v is None:
                    continue
                if series:
                    col = colores[k]
                else:
                    col = t["acento"] if dest and d.get("etiqueta") == dest else (d.get("color") or t["primario"])
                yy = y + k * (bh + gap_s)
                bw = max(1.5, area * v / vmax)
                out.append(f'<rect x="{lab_w}" y="{yy}" width="{bw:.1f}" height="{bh}" rx="2.5" fill="{col}"/>')
                out.append(f'<text x="{lab_w + bw + 5:.1f}" y="{yy + bh / 2 + 4:.1f}" class="sv-val">{html.escape(fmtv(v))}</text>')
        if b.get("meta"):
            mx = lab_w + area * b["meta"] / vmax
            out.append(f'<line x1="{mx:.1f}" x2="{mx:.1f}" y1="0" y2="{H}" stroke="{SEM["rojo"]}" stroke-dasharray="4 3" stroke-width="1.4"/>')
            out.append(f'<text x="{mx + 3:.1f}" y="{H - 2}" class="sv-meta">{html.escape(b.get("meta_etiqueta", "Meta"))}</text>')
        out.append(f'<line x1="{lab_w}" x2="{lab_w}" y1="0" y2="{H}" stroke="{t["linea"]}" stroke-width="1.2"/>')
        svg = f'<svg viewBox="0 0 {W} {H}" class="grafico" style="max-width:{W}px">{"".join(out)}</svg>'
    else:
        W, H = ancho_svg(b), 210
        base = H - 34
        top = 20
        n = len(datos)
        slot = (W - 10) / max(n, 1)
        gw = slot * 0.7
        bw = gw / ns
        out = []
        maxc = max(6, int(slot / 5.6))
        for i, d in enumerate(datos):
            x0 = 5 + i * slot + (slot - gw) / 2
            vals = d.get("valores") if series else [d.get("valor", 0)]
            for k, v in enumerate(vals):
                if v is None:
                    continue
                if series:
                    col = colores[k]
                else:
                    col = t["acento"] if dest and d.get("etiqueta") == dest else (d.get("color") or t["primario"])
                h = (base - top) * v / vmax
                x = x0 + k * bw
                out.append(f'<rect x="{x + 1:.1f}" y="{base - h:.1f}" width="{bw - 2:.1f}" height="{max(h, 1):.1f}" rx="2" fill="{col}"/>')
                out.append(f'<text x="{x + bw / 2:.1f}" y="{base - h - 4:.1f}" text-anchor="middle" class="sv-val{"-s" if ns > 1 else ""}">{html.escape(fmtv(v))}</text>')
            lines = envolver(d.get("etiqueta", ""), maxc, 2)
            out.append(f'<text text-anchor="middle" class="sv-lab">{tspans(lines, x0 + gw / 2, base + 13, 11)}</text>')
        out.append(f'<line x1="0" x2="{W}" y1="{base}" y2="{base}" stroke="{t["linea"]}" stroke-width="1.2"/>')
        if b.get("meta"):
            my = base - (base - top) * b["meta"] / vmax
            out.append(f'<line x1="0" x2="{W}" y1="{my:.1f}" y2="{my:.1f}" stroke="{SEM["rojo"]}" stroke-dasharray="4 3" stroke-width="1.4"/>')
            out.append(f'<text x="{W - 2}" y="{my - 3:.1f}" text-anchor="end" class="sv-meta">{html.escape(b.get("meta_etiqueta", "Meta"))}</text>')
        svg = f'<svg viewBox="0 0 {W} {H}" class="grafico" style="max-width:{W}px">{"".join(out)}</svg>'
    ley = _leyenda(series, colores) if series else ""
    return f'{cabecera_bloque(b)}{ley}{svg}{unidad_txt}'


def _arco_anular(cx, cy, r1, r2, a0, a1):
    if a1 - a0 >= 2 * math.pi - 1e-6:
        return (f'M{cx - r2},{cy} a{r2},{r2} 0 1,0 {2 * r2},0 a{r2},{r2} 0 1,0 {-2 * r2},0 '
                f'M{cx - r1},{cy} a{r1},{r1} 0 1,1 {2 * r1},0 a{r1},{r1} 0 1,1 {-2 * r1},0')
    large = 1 if a1 - a0 > math.pi else 0
    p = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    x0, y0 = p(r2, a0); x1, y1 = p(r2, a1); x2, y2 = p(r1, a1); x3, y3 = p(r1, a0)
    return (f"M{x0:.2f},{y0:.2f} A{r2},{r2} 0 {large},1 {x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f} "
            f"A{r1},{r1} 0 {large},0 {x3:.2f},{y3:.2f} Z")


def c_dona(b, ctx):
    t = ctx.t
    datos = b.get("datos", [])
    if len(datos) > 6:
        ctx.avisos.append(f"Dona con {len(datos)} partes; más de 6 no se lee. Agrupe en «Otros».")
    tot = sum(d.get("valor", 0) for d in datos) or 1
    W, H = ancho_svg(b), 190
    r2 = min(86, int(W * 0.24))
    r1 = int(r2 * 0.63)
    cx, cy = r2 + 8, 95
    lx = 2 * cx + 16
    maxc = max(12, int((W - lx - 20) / 5.8))
    a = -math.pi / 2
    out, ley = [], []
    pal = t["series"]
    formato, unidad, pref = b.get("formato", "auto"), b.get("unidad", ""), b.get("prefijo", "")
    etiquetas = [envolver(d.get("etiqueta", ""), maxc, 2) for d in datos]
    alto_ley = sum(13 * len(l) + 17 for l in etiquetas)
    ly = cy - alto_ley / 2 + 11
    for i, d in enumerate(datos):
        v = d.get("valor", 0)
        frac = v / tot
        col = d.get("color") or pal[i % len(pal)]
        a1 = a + 2 * math.pi * frac
        out.append(f'<path d="{_arco_anular(cx, cy, r1, r2, a, a1)}" fill="{col}" stroke="#fff" stroke-width="1.5"/>')
        if frac >= 0.07:
            am = (a + a1) / 2
            rx, ry = cx + (r1 + r2) / 2 * math.cos(am), cy + (r1 + r2) / 2 * math.sin(am)
            out.append(f'<text x="{rx:.1f}" y="{ry + 4:.1f}" text-anchor="middle" class="sv-pct">{_ve(frac * 100, 0)}%</text>')
        a = a1
        ctx.ref(b.get("titulo") or "Composición", d.get("etiqueta"), v, d.get("ref"))
        lines = etiquetas[i]
        ley.append(f'<rect x="{lx}" y="{ly - 10:.1f}" width="11" height="11" rx="2" fill="{col}"/>'
                   f'<text class="sv-lab-l">{tspans(lines, lx + 17, ly, 13)}</text>'
                   f'<text x="{lx + 17}" y="{ly + 13 * len(lines):.1f}" class="sv-sub">'
                   f'{html.escape(fmt(v, formato, b.get("decimales"), unidad, pref))} · {_ve(frac * 100, 1)} %</text>')
        ly += 13 * len(lines) + 17
    c = b.get("centro") or {}
    if c:
        out.append(f'<text x="{cx}" y="{cy + 2}" text-anchor="middle" class="sv-centro">{html.escape(str(c.get("valor", "")))}</text>')
        out.append(f'<text x="{cx}" y="{cy + 16}" text-anchor="middle" class="sv-sub">{html.escape(str(c.get("etiqueta", "")))}</text>')
    svg = f'<svg viewBox="0 0 {W} {H}" class="grafico" style="max-width:{W}px">{"".join(out)}{"".join(ley)}</svg>'
    return f'{cabecera_bloque(b)}{svg}'


def _color_pct(p, umbrales=(90, 60)):
    return SEM["verde"] if p >= umbrales[0] else (SEM["amarillo"] if p >= umbrales[1] else SEM["rojo"])


def c_avance(b, ctx):
    filas = []
    um = tuple(b.get("umbrales", [90, 60]))
    for it in b.get("items", []):
        lg, mt = it.get("logrado"), it.get("meta")
        p = it.get("porcentaje")
        if p is None and lg is not None and mt:
            p = lg / mt * 100
        p = p or 0
        if lg is not None and mt and lg > mt * 1.5:
            ctx.avisos.append(f"Avance «{it.get('etiqueta')}»: logrado supera la meta en más de 50 %; verifique.")
        col = SEM.get(it.get("estado")) or _color_pct(p, um)
        ctx.ref(b.get("titulo") or "Avance", it.get("etiqueta"), f"{lg} / {mt}" if lg is not None else f"{p} %", it.get("ref"))
        det = ""
        if lg is not None and mt is not None:
            u = it.get("unidad", "")
            f = it.get("formato", "auto")
            det = f'<span class="av-det">{fmt(lg, f)} de {fmt(mt, f)}{(" " + esc(u)) if u else ""}</span>'
        filas.append(
            f'<div class="av"><div class="av-cab"><span class="av-etq">{icono(it.get("icono"), 12)}{esc(it.get("etiqueta"))}</span>{det}'
            f'<span class="av-pct" style="background:{col}">{_ve(p, 0)} %</span></div>'
            f'<div class="av-pista"><div class="av-relleno" style="width:{min(p, 100):.1f}%;background:{col}"></div></div></div>')
    return f'{cabecera_bloque(b)}<div class="avances">{"".join(filas)}</div>'


def c_medidor(b, ctx):
    t = ctx.t
    items = b.get("items", [])
    um = tuple(b.get("umbrales", [90, 60]))
    out = []
    for it in items:
        p = it.get("valor", 0)
        col = SEM.get(it.get("estado")) or _color_pct(p, um)
        cx, cy, r = 70, 70, 56
        frac = max(0, min(p, 100)) / 100
        th = math.pi * (1 - frac)
        x, y = cx + r * math.cos(th), cy - r * math.sin(th)
        fondo = f'<path d="M{cx - r},{cy} A{r},{r} 0 0,1 {cx + r},{cy}" fill="none" stroke="{t["linea"]}" stroke-width="13" stroke-linecap="round"/>'
        arco = (f'<path d="M{cx - r},{cy} A{r},{r} 0 0,1 {x:.2f},{y:.2f}" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round"/>'
                if frac > 0 else "")
        txt = f'<text x="{cx}" y="{cy - 6}" text-anchor="middle" class="sv-gauge">{_ve(p, 0 if float(p).is_integer() else 1)}%</text>'
        ctx.ref(b.get("titulo") or "Medidor", it.get("etiqueta"), f"{p} %", it.get("ref"))
        sub = f'<div class="med-sub">{esc(it["nota"])}</div>' if it.get("nota") else ""
        out.append(f'<div class="med"><svg viewBox="0 0 140 80" class="grafico" style="max-width:170px">{fondo}{arco}{txt}</svg>'
                   f'<div class="med-etq">{esc(it.get("etiqueta"))}</div>{sub}</div>')
    return f'{cabecera_bloque(b)}<div class="medidores" style="grid-template-columns:repeat({max(1, len(items))},1fr)">{"".join(out)}</div>'


def c_tendencia(b, ctx):
    t = ctx.t
    etq = b.get("etiquetas", [])
    series = b.get("series", [])
    formato, pref = b.get("formato", "auto"), b.get("prefijo", "")
    vals = [v for s in series for v in s.get("valores", []) if v is not None]
    if not vals:
        return cabecera_bloque(b)
    vmin, vmax = min(vals), max(vals)
    if vmin >= 0 and (vmax - vmin) / (vmax or 1) > 0.35:
        lo = 0
    else:
        lo = vmin - (vmax - vmin) * 0.6
    hi = vmax + (vmax - lo) * 0.18
    W, H = ancho_svg(b), 200
    L, R, T, B = 10, 14, 18, 26
    n = len(etq)
    X = lambda i: L + (W - L - R) * (i / max(n - 1, 1))
    Y = lambda v: T + (H - T - B) * (1 - (v - lo) / ((hi - lo) or 1))
    out = [f'<line x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}" stroke="{t["linea"]}" stroke-width="1.2"/>']
    paso = max(1, math.ceil(n / 10))
    for i, e in enumerate(etq):
        if i % paso == 0 or i == n - 1:
            out.append(f'<text x="{X(i):.1f}" y="{H - B + 14}" text-anchor="middle" class="sv-lab">{html.escape(str(e))}</text>')
    etiquetar_todo = n <= 8 and len(series) == 1
    for k, s in enumerate(series):
        col = s.get("color") or t["series"][k % len(t["series"])]
        pts = [(X(i), Y(v)) for i, v in enumerate(s.get("valores", [])) if v is not None]
        if len(series) == 1 and pts:
            area = f"M{pts[0][0]:.1f},{H - B} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts) + f" L{pts[-1][0]:.1f},{H - B} Z"
            out.append(f'<path d="{area}" fill="{col}" opacity="0.10"/>')
        out.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round"/>')
        for j, (x, y) in enumerate(pts):
            ultimo = j == len(pts) - 1
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.6 if ultimo else 2.6}" fill="{col if ultimo else "#fff"}" stroke="{col}" stroke-width="1.8"/>')
            if etiquetar_todo or ultimo:
                v = [v for v in s["valores"] if v is not None][j]
                anc = "end" if ultimo and n > 1 else "middle"
                out.append(f'<text x="{x + (4 if anc == "end" else 0):.1f}" y="{y - 7:.1f}" text-anchor="{anc}" class="sv-val{"" if ultimo else "-s"}" fill="{col}">{html.escape(fmt(v, formato, b.get("decimales"), "", pref))}</text>')
        ctx.ref(b.get("titulo") or "Tendencia", s.get("nombre"), s.get("valores"), s.get("ref") or b.get("ref"))
    ley = _leyenda([s.get("nombre", "") for s in series], [s.get("color") or t["series"][k] for k, s in enumerate(series)]) if len(series) > 1 else ""
    u = f'<div class="unidad">{esc(b["unidad"])}</div>' if b.get("unidad") else ""
    return f'{cabecera_bloque(b)}{ley}<svg viewBox="0 0 {W} {H}" class="grafico" style="max-width:{W}px">{"".join(out)}</svg>{u}'


def c_semaforo(b, ctx):
    filas = []
    con_av = any("avance" in it for it in b.get("items", []))
    for it in b.get("items", []):
        col = SEM.get(it.get("estado"), SEM["gris"])
        av = ""
        if con_av:
            p = it.get("avance")
            av = ('<td class="sm-av"></td>' if p is None else
                  f'<td class="sm-av"><div class="av-pista mini"><div class="av-relleno" style="width:{min(p, 100)}%;background:{col}"></div></div>'
                  f'<span>{_ve(p, 0)} %</span></td>')
        ctx.ref(b.get("titulo") or "Semáforo", it.get("nombre"), it.get("estado"), it.get("ref"))
        filas.append(f'<tr><td class="sm-dot"><i style="background:{col}"></i></td><td class="sm-nom{" nw" if len(str(it.get("nombre", ""))) <= 26 else ""}">{esc(it.get("nombre"))}</td>'
                     f'{av}<td class="sm-nota">{esc(it.get("nota", ""))}</td></tr>')
    resumen = ""
    if b.get("resumen", True):
        cuenta = {k: sum(1 for it in b.get("items", []) if it.get("estado") == k) for k in ("verde", "amarillo", "rojo")}
        resumen = '<div class="sm-res">' + "".join(
            f'<span><i style="background:{SEM[k]}"></i>{cuenta[k]} {n if cuenta[k] != 1 else n1}</span>'
            for k, n, n1 in (("verde", "en orden", "en orden"), ("amarillo", "con riesgo", "con riesgo"),
                             ("rojo", "críticos", "crítico")) if cuenta[k]) + "</div>"
    return f'{cabecera_bloque(b)}{resumen}<table class="semaforo">{"".join(filas)}</table>'


def c_hitos(b, ctx):
    items = b.get("items", [])
    est = {"hecho": "hecho", "en_curso": "curso", "pendiente": "pend"}
    horizontal = b["_ancho"] >= 8 and len(items) <= 7
    partes = []
    for it in items:
        e = est.get(it.get("estado", "pendiente"), "pend")
        ctx.ref(b.get("titulo") or "Hitos", it.get("texto"), it.get("fecha"), it.get("ref"))
        partes.append(f'<div class="hito {e}"><div class="h-fecha">{esc(it.get("fecha"))}</div><div class="h-punto"></div>'
                      f'<div class="h-txt">{esc(it.get("texto"))}</div></div>')
    clase = "hitos-h" if horizontal else "hitos-v"
    return f'{cabecera_bloque(b)}<div class="{clase}">{"".join(partes)}</div>'


def c_proceso(b, ctx):
    pasos = b.get("pasos", [])
    t = ctx.t
    partes = []
    for i, p in enumerate(pasos):
        ico = icono(p.get("icono"), 18, t["primario"])
        txt = f'<div class="ps-txt">{esc(p["texto"])}</div>' if p.get("texto") else ""
        partes.append(f'<div class="paso"><div class="ps-num">{i + 1}</div>{ico}<div class="ps-tit">{esc(p.get("titulo"))}</div>{txt}</div>')
        if i < len(pasos) - 1:
            partes.append('<div class="ps-flecha"><svg viewBox="0 0 16 24" width="13" height="20"><path d="M3 3l9 9-9 9" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
    return f'{cabecera_bloque(b)}<div class="proceso">{"".join(partes)}</div>'


def c_alertas(b, ctx):
    niv = {"alto": ("rojo", "ALTO"), "medio": ("amarillo", "MEDIO"), "bajo": ("verde", "BAJO")}
    items = []
    for it in b.get("items", []):
        k, rot = niv.get(it.get("nivel", "medio"), ("amarillo", "MEDIO"))
        acc = f'<div class="al-acc">→ {esc(it["accion"])}</div>' if it.get("accion") else ""
        ctx.ref(b.get("titulo") or "Nudos críticos", it.get("texto"), it.get("nivel"), it.get("ref"))
        items.append(f'<div class="alerta" style="border-left-color:{SEM[k]}"><span class="al-niv" style="background:{SEM[k]}">{rot}</span>'
                     f'<div><div class="al-txt">{esc(it.get("texto"))}</div>{acc}</div></div>')
    if not b.get("titulo"):
        b["titulo"] = "Nudos críticos"
    return f'{cabecera_bloque(b, "alerta")}<div class="alertas">{"".join(items)}</div>'


def c_puntos(b, ctx):
    numerado = b.get("estilo", "numerado") == "numerado"
    items = []
    for i, it in enumerate(b.get("items", [])):
        txt = it if isinstance(it, str) else it.get("texto")
        marca = f'<span class="pt-num">{i + 1}</span>' if numerado else '<span class="pt-vin"></span>'
        items.append(f'<div class="punto">{marca}<div>{esc(txt)}</div></div>')
    return f'{cabecera_bloque(b, "comunicacion")}<div class="puntos">{"".join(items)}</div>'


def c_preguntas(b, ctx):
    items = []
    for it in b.get("items", []):
        items.append(f'<div class="qa"><div class="qa-p"><span>P</span>{esc(it.get("p"))}</div>'
                     f'<div class="qa-r"><span>R</span>{esc(it.get("r"))}</div></div>')
    if not b.get("titulo"):
        b["titulo"] = "Preguntas probables"
    return f'{cabecera_bloque(b)}<div class="preguntas">{"".join(items)}</div>'


def c_antes_despues(b, ctx):
    et = b.get("etiquetas", ["Antes", "Ahora"])
    tarjetas = []
    for it in b.get("items", []):
        a, d = it.get("antes"), it.get("despues")
        f, u, pre = it.get("formato", "auto"), it.get("unidad", ""), it.get("prefijo", "")
        delta = ""
        if isinstance(a, (int, float)) and isinstance(d, (int, float)) and a:
            pct = (d - a) / abs(a) * 100
            bueno = (pct >= 0) == (it.get("sentido") != "malo")
            col = SEM["verde"] if bueno else SEM["rojo"]
            delta = f'<span class="ad-delta" style="background:{col}">{"▲" if pct >= 0 else "▼"} {_ve(abs(pct), 0 if abs(pct) >= 10 else 1)} %</span>'
        ctx.ref(b.get("titulo") or "Antes/después", it.get("etiqueta"), f"{a} → {d}", it.get("ref"))
        tarjetas.append(
            f'<div class="ad"><div class="ad-etq">{icono(it.get("icono"), 13)}{esc(it.get("etiqueta"))}</div><div class="ad-fila">'
            f'<div class="ad-a"><small>{esc(et[0])}</small>{esc(fmt(a, f, None, u, pre))}</div>'
            f'<div class="ad-fl">➜</div>'
            f'<div class="ad-d"><small>{esc(et[1])}</small>{esc(fmt(d, f, None, u, pre))}</div></div>{delta}</div>')
    cols = b.get("columnas") or max(1, min(len(tarjetas), round(b["_ancho"] / 4)))
    return f'{cabecera_bloque(b)}<div class="ads" style="grid-template-columns:repeat({cols},1fr)">{"".join(tarjetas)}</div>'


def c_tabla(b, ctx):
    cols = b.get("columnas", [])
    filas = b.get("filas", [])
    if len(filas) > 10:
        ctx.avisos.append(f"Tabla con {len(filas)} filas; un guacho no es un anexo. Considere un gráfico.")
    num = [all(isinstance(f[i], (int, float)) for f in filas if i < len(f)) for i in range(len(cols))]
    th = "".join(f'<th class="{"num" if num[i] else ""}">{esc(c)}</th>' for i, c in enumerate(cols))
    trs = []
    for f in filas:
        tds = "".join(f'<td class="{"num" if (i < len(num) and num[i]) else ""}">{esc(fmt(v, b.get("formato", "auto")) if isinstance(v, (int, float)) else v)}</td>' for i, v in enumerate(f))
        trs.append(f"<tr>{tds}</tr>")
    tot = ""
    if b.get("total"):
        tot = "<tr class='tot'>" + "".join(f'<td class="{"num" if (i < len(num) and num[i]) else ""}">{esc(fmt(v, b.get("formato", "auto")) if isinstance(v, (int, float)) else v)}</td>' for i, v in enumerate(b["total"])) + "</tr>"
    return f'{cabecera_bloque(b)}<table class="tabla"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}{tot}</tbody></table>'


def c_texto(b, ctx):
    return f'{cabecera_bloque(b)}<div class="texto">{esc(b.get("texto"))}</div>'


COMPONENTES = {
    "mensaje": c_mensaje, "kpis": c_kpis, "cifra_grande": c_cifra_grande, "barras": c_barras,
    "dona": c_dona, "avance": c_avance, "medidor": c_medidor, "tendencia": c_tendencia,
    "semaforo": c_semaforo, "hitos": c_hitos, "proceso": c_proceso, "alertas": c_alertas,
    "puntos": c_puntos, "preguntas": c_preguntas, "antes_despues": c_antes_despues,
    "tabla": c_tabla, "texto": c_texto,
}
SIN_MARCO = {"mensaje"}

# ----------------------------------------------------------------------------
# Página
# ----------------------------------------------------------------------------
CSS = r"""
@page { size: __PAGE__; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { background: #D5DAE0; font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif; color: var(--tinta);
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.pagina { width: __W__px; height: __H__px; margin: 18px auto; background: #fff; box-shadow: 0 4px 18px rgba(0,0,0,.18);
          padding: 26px 30px 18px; display: flex; flex-direction: column; overflow: hidden; position: relative;
          page-break-after: always; break-after: page; }
.pagina:last-child { page-break-after: auto; break-after: auto; }
@media print { body { background: none; } .pagina { margin: 0; box-shadow: none; } }
.franja { position: absolute; left: 0; top: 0; bottom: 0; width: 7px; background: linear-gradient(var(--primario), var(--secundario)); }
/* Encabezado */
.enc { display: flex; justify-content: space-between; align-items: flex-start; gap: 14px; padding-bottom: 9px;
       border-bottom: 2.5px solid var(--primario); }
.enc-izq { display: flex; gap: 12px; align-items: center; min-width: 0; }
.enc-logo { height: 46px; }
.enc-inst { font-size: 9.5px; letter-spacing: .09em; text-transform: uppercase; color: var(--suave); font-weight: 600; }
.enc-tit { font-size: 21px; font-weight: 800; color: var(--oscuro); line-height: 1.12; margin-top: 2px; }
.enc-sub { font-size: 11.5px; color: var(--suave); margin-top: 3px; }
.enc-der { text-align: right; flex-shrink: 0; font-size: 10px; color: var(--suave); line-height: 1.5; }
.enc-der b { color: var(--tinta); }
.clasif { display: inline-block; background: var(--oscuro); color: #fff; font-weight: 700; font-size: 8.5px;
          letter-spacing: .12em; padding: 3px 8px; border-radius: 3px; margin-bottom: 4px; }
.part { font-size: 9.5px; color: var(--suave); padding: 5px 0 0; }
.part b { color: var(--tinta); }
.enc-mini { display: flex; justify-content: space-between; font-size: 10px; color: var(--suave); padding-bottom: 6px;
            border-bottom: 2px solid var(--primario); }
.enc-mini b { color: var(--oscuro); font-size: 12px; }
/* Cuerpo */
.cuerpo { flex: 1; min-height: 0; position: relative; overflow: hidden; margin: 10px 0 6px; }
.rejilla { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 9px; align-content: start; font-size: 10.5px; }
.bloque { background: var(--panel); border: 1px solid var(--linea); border-radius: 8px; padding: 8px 10px 9px; min-width: 0;
          display: flex; flex-direction: column; }
/* Si el bloque es más alto que su contenido (lo estira el vecino de fila), el contenido se centra bajo el título */
.bloque > h3 + * { margin-top: auto; }
.bloque > :first-child:not(h3) { margin-top: auto; }
.bloque > :last-child { margin-bottom: auto; }.bloque.libre { background: none; border: none; padding: 0; }
.bloque h3 { margin: 0 0 7px; font-size: 10.5px; letter-spacing: .07em; text-transform: uppercase; color: var(--primario);
             font-weight: 800; display: flex; align-items: center; gap: 6px; }
.bloque h3::before { content: ""; width: 4px; height: 12px; background: var(--acento); border-radius: 2px; }
.bloque h3 .ico { color: var(--primario); }
.ico { flex-shrink: 0; vertical-align: middle; }
/* Mensaje */
.mensaje { background: linear-gradient(100deg, var(--oscuro), var(--primario)); color: #fff; border-radius: 8px;
           padding: 11px 16px 12px; border-left: 6px solid var(--acento); }
.mensaje-etq { font-size: 9px; letter-spacing: .14em; text-transform: uppercase; opacity: .8; font-weight: 700; }
.mensaje-txt { font-size: 14.5px; font-weight: 600; line-height: 1.3; margin-top: 3px; }
.mensaje-txt b { color: #FFD873; }
/* KPIs */
.kpis { display: grid; gap: 7px; }
.kpi { background: #fff; border: 1px solid var(--linea); border-top: 4px solid var(--primario); border-radius: 7px; padding: 7px 9px 8px; }
.kpi-top { display: flex; align-items: center; gap: 7px; }
.kpi-ico { width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.kpi-val { font-size: 22px; font-weight: 800; color: var(--oscuro); line-height: 1.05; letter-spacing: -.01em; white-space: nowrap; }
.kpi-etq { font-size: 10px; color: var(--tinta); margin-top: 4px; line-height: 1.25; font-weight: 600; }
.kpi-var { display: inline-block; font-size: 9.5px; font-weight: 800; margin-top: 3px; }
.kpi-nota { font-size: 8.8px; color: var(--suave); margin-top: 2px; line-height: 1.25; }
/* Cifra grande */
.hero { display: flex; align-items: center; gap: 12px; }
.hero-val { font-size: 34px; font-weight: 900; color: var(--primario); line-height: 1; white-space: nowrap; }
.hero-etq { font-size: 11px; font-weight: 700; margin-top: 3px; }
.hero-ctx { font-size: 9.5px; color: var(--suave); margin-top: 2px; }
/* Gráficos SVG */
.grafico { width: 100%; height: auto; display: block; overflow: visible; margin: 0 auto; }
.sv-lab { font-size: 10.8px; fill: var(--tinta); }
.sv-lab-l { font-size: 11px; fill: var(--tinta); font-weight: 600; }
.sv-sub { font-size: 9.5px; fill: var(--suave); }
.sv-val { font-size: 11.2px; font-weight: 800; fill: var(--oscuro); }
.sv-val-s { font-size: 9px; font-weight: 700; fill: var(--suave); }
.sv-meta { font-size: 9.5px; font-weight: 800; fill: #D0453A; paint-order: stroke; stroke: #fff; stroke-width: 3.5px; stroke-linejoin: round; }
.sv-pct { font-size: 10.5px; font-weight: 800; fill: #fff; }
.sv-centro { font-size: 20px; font-weight: 900; fill: var(--oscuro); }
.sv-gauge { font-size: 22px; font-weight: 900; fill: var(--oscuro); }
.leyenda { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 9.5px; margin-bottom: 4px; color: var(--suave); }
.leyenda i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
.unidad { font-size: 8.8px; color: var(--suave); text-align: right; margin-top: 2px; font-style: italic; }
/* Avance */
.avances { display: flex; flex-direction: column; gap: 7px; }
.av-cab { display: flex; align-items: center; gap: 6px; font-size: 10px; margin-bottom: 3px; }
.av-etq { flex: 1; font-weight: 700; display: flex; align-items: center; gap: 4px; }
.av-det { color: var(--suave); font-size: 9.3px; }
.av-pct { color: #fff; font-weight: 800; font-size: 9.5px; padding: 1px 6px; border-radius: 9px; min-width: 38px; text-align: center; }
.av-pista { height: 9px; background: var(--linea); border-radius: 5px; overflow: hidden; }
.av-pista.mini { height: 6px; width: 60px; display: inline-block; vertical-align: middle; margin-right: 5px; }
.av-relleno { height: 100%; border-radius: 5px; }
/* Medidores */
.medidores { display: grid; gap: 6px; }
.med { text-align: center; }
.med-etq { font-size: 10px; font-weight: 700; margin-top: -2px; }
.med-sub { font-size: 9px; color: var(--suave); }
/* Semáforo */
.semaforo { width: 100%; border-collapse: collapse; font-size: 10px; }
.semaforo td { padding: 4px 4px; border-bottom: 1px solid var(--linea); vertical-align: middle; }
.semaforo tr:last-child td { border-bottom: none; }
.sm-dot { width: 18px; }
.sm-dot i { display: block; width: 12px; height: 12px; border-radius: 50%; box-shadow: 0 0 0 2px rgba(0,0,0,.06); }
.sm-nom { font-weight: 700; }
.sm-nom.nw { white-space: nowrap; }
.sm-av { white-space: nowrap; font-size: 9.5px; font-weight: 700; }
.sm-nota { color: var(--suave); font-size: 9.3px; }
.sm-res { display: flex; gap: 12px; font-size: 9.5px; font-weight: 700; margin-bottom: 4px; }
.sm-res i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; }
/* Hitos */
.hitos-h { display: flex; position: relative; padding-top: 2px; }
.hitos-h::before { content: ""; position: absolute; left: 4%; right: 4%; top: 25px; height: 3px; background: var(--linea); }
.hitos-h .hito { flex: 1; text-align: center; position: relative; padding: 0 3px; }
.h-fecha { font-size: 9.5px; font-weight: 800; color: var(--primario); height: 15px; }
.h-punto { width: 14px; height: 14px; border-radius: 50%; margin: 2px auto 4px; position: relative; z-index: 1; border: 3px solid var(--linea); background: #fff; }
.hito.hecho .h-punto { background: #2E9E5B; border-color: #2E9E5B; }
.hito.curso .h-punto { background: #fff; border-color: #E5A800; box-shadow: 0 0 0 3px rgba(229,168,0,.25); }
.h-txt { font-size: 9.3px; line-height: 1.25; }
.hito.pend .h-txt { color: var(--suave); }
.hitos-v { display: flex; flex-direction: column; border-left: 3px solid var(--linea); margin-left: 6px; padding-left: 0; }
.hitos-v .hito { display: grid; grid-template-columns: 14px 64px 1fr; align-items: start; gap: 6px; margin-left: -8.5px; padding: 2px 0 5px; }
.hitos-v .h-punto { margin: 1px 0 0; order: -1; }
.hitos-v .h-fecha { height: auto; text-align: left; }
/* Proceso */
.proceso { display: flex; align-items: stretch; gap: 3px; }
.paso { flex: 1; background: #fff; border: 1px solid var(--linea); border-radius: 7px; padding: 7px 7px 8px; text-align: center; position: relative; }
.ps-num { position: absolute; top: -1px; left: -1px; background: var(--primario); color: #fff; font-weight: 800; font-size: 9.5px;
          width: 18px; height: 18px; border-radius: 7px 0 7px 0; display: flex; align-items: center; justify-content: center; }
.paso .ico { display: block; margin: 0 auto 3px; }
.ps-tit { font-weight: 800; font-size: 10px; color: var(--oscuro); line-height: 1.2; }
.ps-txt { font-size: 9px; color: var(--suave); margin-top: 2px; line-height: 1.25; }
.ps-flecha { display: flex; align-items: center; color: var(--acento); }
/* Alertas */
.alertas { display: flex; flex-direction: column; gap: 5px; }
.alerta { display: flex; gap: 7px; align-items: flex-start; background: #fff; border: 1px solid var(--linea); border-left: 5px solid;
          border-radius: 6px; padding: 5px 7px; }
.al-niv { color: #fff; font-size: 8px; font-weight: 800; letter-spacing: .06em; padding: 2px 5px; border-radius: 3px; flex-shrink: 0; margin-top: 1px; }
.al-txt { font-size: 10px; font-weight: 600; line-height: 1.28; }
.al-acc { font-size: 9.3px; color: var(--primario); margin-top: 2px; font-weight: 600; }
/* Puntos */
.puntos { display: flex; flex-direction: column; gap: 6px; }
.punto { display: flex; gap: 8px; align-items: flex-start; font-size: 10.5px; line-height: 1.3; }
.punto b { color: var(--primario); }
.pt-num { background: var(--primario); color: #fff; font-weight: 800; width: 19px; height: 19px; border-radius: 50%; flex-shrink: 0;
          display: flex; align-items: center; justify-content: center; font-size: 10px; }
.pt-vin { width: 8px; height: 8px; background: var(--acento); border-radius: 2px; flex-shrink: 0; margin-top: 4px; }
/* Preguntas */
.preguntas { display: flex; flex-direction: column; gap: 6px; }
.qa-p, .qa-r { display: flex; gap: 6px; font-size: 10px; line-height: 1.28; }
.qa-p { font-weight: 700; }
.qa-r { color: var(--tinta); margin-top: 2px; }
.qa-p span, .qa-r span { flex-shrink: 0; width: 15px; height: 15px; border-radius: 4px; font-size: 8.5px; font-weight: 900; color: #fff;
                          display: flex; align-items: center; justify-content: center; }
.qa-p span { background: var(--acento); }
.qa-r span { background: var(--secundario); }
/* Antes / después */
.ads { display: grid; gap: 7px; }
.ad { background: #fff; border: 1px solid var(--linea); border-radius: 7px; padding: 6px 8px 7px; position: relative; }
.ad-etq { font-size: 9.8px; font-weight: 700; display: flex; gap: 4px; align-items: center; }
.ad-fila { display: flex; align-items: flex-end; gap: 6px; margin-top: 4px; }
.ad-a { font-size: 12px; color: var(--suave); font-weight: 700; }
.ad-d { font-size: 18px; color: var(--oscuro); font-weight: 900; line-height: 1; }
.ad-a small, .ad-d small { display: block; font-size: 8px; font-weight: 600; color: var(--suave); text-transform: uppercase; letter-spacing: .05em; }
.ad-fl { color: var(--acento); font-size: 14px; padding-bottom: 1px; }
.ad-delta { position: absolute; right: 6px; top: 6px; color: #fff; font-size: 8.8px; font-weight: 800; padding: 1px 5px; border-radius: 8px; }
/* Tabla */
.tabla { width: 100%; border-collapse: collapse; font-size: 9.8px; }
.tabla th { background: var(--primario); color: #fff; padding: 4px 6px; text-align: left; font-weight: 700; }
.tabla td { padding: 3.5px 6px; border-bottom: 1px solid var(--linea); }
.tabla .num { text-align: right; font-variant-numeric: tabular-nums; }
.tabla tr.tot td { font-weight: 800; background: var(--linea); }
.texto { font-size: 10.3px; line-height: 1.38; }
/* Pie */
.pie { display: flex; justify-content: space-between; gap: 10px; font-size: 8.5px; color: var(--suave); border-top: 1px solid var(--linea); padding-top: 5px; }
"""

AJUSTE_JS = r"""
(function(){
  function cabe(c, r){ return r.getBoundingClientRect().height <= c.getBoundingClientRect().height + 0.5; }
  function ajustar(){
    document.querySelectorAll('.pagina').forEach(function(p){
      var c = p.querySelector('.cuerpo'), r = p.querySelector('.rejilla');
      var lo = 0.72, hi = 1.25, z;
      r.style.zoom = hi;
      if (cabe(c, r)) { z = hi; }
      else {
        r.style.zoom = lo;
        if (!cabe(c, r)) { z = lo; }
        else {
          for (var i = 0; i < 14; i++) { var m = (lo + hi) / 2; r.style.zoom = m; if (cabe(c, r)) lo = m; else hi = m; }
          z = lo;
        }
      }
      r.style.zoom = z;
      if (z >= 1.25) {
        // Aun a escala máxima sobra hoja: se reparte el espacio entre las filas en vez de dejarlo al pie.
        r.style.minHeight = (c.getBoundingClientRect().height / z - 1) + 'px';
        r.style.alignContent = 'stretch';
      }
      p.dataset.zoom = z.toFixed(3);
      p.dataset.desborda = cabe(c, r) ? '0' : '1';
    });
    document.body.dataset.listo = '1';
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ajustar); else window.addEventListener('load', ajustar);
})();
"""


def construir_html(spec, base_dir):
    meta = spec.get("meta", {})
    tema = TEMAS.get(meta.get("tema", "azul"), TEMAS["azul"])
    ctx = Ctx(tema)
    horizontal = meta.get("orientacion", "vertical") == "horizontal"
    W, H = (1056, 816) if horizontal else (816, 1056)
    paginas = spec.get("paginas") or [{"bloques": spec.get("bloques", [])}]
    npag = len(paginas)

    logo = ""
    if meta.get("logo"):
        lp = Path(meta["logo"])
        if not lp.is_absolute():
            lp = base_dir / lp
        if lp.exists():
            import base64
            mime = "image/svg+xml" if lp.suffix.lower() == ".svg" else f"image/{lp.suffix.lower().lstrip('.').replace('jpg', 'jpeg')}"
            logo = f'<img class="enc-logo" src="data:{mime};base64,{base64.b64encode(lp.read_bytes()).decode()}">'
        else:
            ctx.avisos.append(f"No se encontró el logo: {lp}")

    der = []
    if meta.get("clasificacion"):
        der.append(f'<div class="clasif">{esc(meta["clasificacion"])}</div>')
    for k, rot in (("fecha", "Fecha"), ("hora", "Hora"), ("lugar", "Lugar")):
        if meta.get(k):
            der.append(f"<div>{rot}: <b>{esc(meta[k])}</b></div>")
    part = ""
    if meta.get("participantes"):
        part = f'<div class="part"><b>Participan:</b> {esc(" · ".join(meta["participantes"]))}</div>'
    sub = f'<div class="enc-sub">{esc(meta["subtitulo"])}</div>' if meta.get("subtitulo") else ""
    inst = " · ".join(x for x in (meta.get("institucion"), meta.get("dependencia")) if x)
    enc_completo = (f'<div class="enc"><div class="enc-izq">{logo}<div><div class="enc-inst">{esc(inst)}</div>'
                    f'<div class="enc-tit">{esc(meta.get("titulo", "Guacho"))}</div>{sub}</div></div>'
                    f'<div class="enc-der">{"".join(der)}</div></div>{part}')

    pie_izq = " · ".join(x for x in (
        f"Fuente: {meta['fuente']}" if meta.get("fuente") else None,
        meta.get("corte"),
        f"Elaboró: {meta['elaborado_por']}" if meta.get("elaborado_por") else None) if x)

    paginas_html = []
    for n, pg in enumerate(paginas, 1):
        bloques = []
        for b in pg.get("bloques", []):
            tipo = b.get("tipo")
            fn = COMPONENTES.get(tipo)
            if not fn:
                ctx.avisos.append(f"Tipo de bloque desconocido: «{tipo}» (se omitió). Válidos: {', '.join(COMPONENTES)}")
                continue
            w = int(b.get("ancho", 12))
            w = max(1, min(12, w))
            b["_ancho"] = w
            b["_horizontal"] = horizontal
            contenido = fn(b, ctx)
            clase = "bloque libre" if (tipo in SIN_MARCO or b.get("sin_marco")) else "bloque"
            bloques.append(f'<section class="{clase}" style="grid-column:span {w}">{contenido}</section>')
        enc = enc_completo if n == 1 else (
            f'<div class="enc-mini"><b>{esc(meta.get("titulo", ""))}</b><span>{esc(pg.get("titulo", "continuación"))}</span></div>')
        pie = f'<div class="pie"><span>{esc(pie_izq)}</span><span>Página {n} de {npag}</span></div>'
        paginas_html.append(f'<div class="pagina"><div class="franja"></div>{enc}<div class="cuerpo"><div class="rejilla">'
                            f'{"".join(bloques)}</div></div>{pie}</div>')

    vars_css = ":root{" + "".join(f"--{k}:{v};" for k, v in tema.items() if k != "series") + "}"
    css = CSS.replace("__W__", str(W)).replace("__H__", str(H)).replace(
        "__PAGE__", "letter landscape" if horizontal else "letter")
    titulo = esc(meta.get("titulo", "Guacho"))
    doc = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>Guacho · {titulo}</title><style>{vars_css}{css}</style></head><body>'
           f'{"".join(paginas_html)}<script>{AJUSTE_JS}</script></body></html>')
    return doc, ctx, (W, H), horizontal


def escribir_traza(ctx, ruta, meta):
    lineas = [f"# Trazabilidad del guacho — {meta.get('titulo', '')}", "",
              f"Fuente: {meta.get('fuente', '(no indicada)')}", "",
              "Cada dato del guacho con su referencia en el informe original. Revise los que dicen **SIN REFERENCIA** antes de entregar.", "",
              "| Bloque | Dato | Valor | Referencia |", "|---|---|---|---|"]
    sin = 0
    for bl, dato, val, ref in ctx.traza:
        if not ref:
            sin += 1
        v = json.dumps(val, ensure_ascii=False) if isinstance(val, list) else str(val)
        lineas.append(f"| {bl} | {str(dato or '').replace('|', '/')} | {v.replace('|', '/')} | {ref or '**SIN REFERENCIA**'} |")
    Path(ruta).write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return sin


def lanzar_navegador(p):
    errores = []
    for kw in ({}, {"channel": "msedge"}, {"channel": "chrome"}):
        try:
            return p.chromium.launch(**kw)
        except Exception as e:  # noqa: BLE001
            errores.append(str(e).splitlines()[0])
    raise RuntimeError("No se pudo abrir Chromium/Edge/Chrome: " + " | ".join(errores))


def main():
    ap = argparse.ArgumentParser(description="Genera un guacho visual desde un JSON.")
    ap.add_argument("json")
    ap.add_argument("--salida", default=".")
    ap.add_argument("--nombre", default=None)
    ap.add_argument("--sin-pdf", action="store_true", help="solo escribe el HTML")
    a = ap.parse_args()

    src = Path(a.json).resolve()
    spec = json.loads(src.read_text(encoding="utf-8"))
    out = Path(a.salida).resolve()
    out.mkdir(parents=True, exist_ok=True)
    nombre = a.nombre or src.stem
    doc, ctx, (W, H), horizontal = construir_html(spec, src.parent)
    html_path = out / f"{nombre}.html"
    html_path.write_text(doc, encoding="utf-8")
    meta = spec.get("meta", {})
    sin_ref = escribir_traza(ctx, out / f"{nombre}_trazabilidad.md", meta)

    informe = {"html": str(html_path), "avisos": ctx.avisos, "datos_sin_referencia": sin_ref}
    codigo = 0
    if not a.sin_pdf:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            nav = lanzar_navegador(p)
            pg = nav.new_page(viewport={"width": W + 60, "height": H + 40}, device_scale_factor=2)
            pg.goto(html_path.as_uri())
            pg.wait_for_selector("body[data-listo='1']", timeout=15000)
            estado = pg.evaluate("Array.from(document.querySelectorAll('.pagina')).map(p=>({zoom:+p.dataset.zoom, desborda:p.dataset.desborda==='1'}))")
            pngs = []
            for i, el in enumerate(pg.query_selector_all(".pagina"), 1):
                ruta = out / f"{nombre}_p{i}.png"
                el.screenshot(path=str(ruta))
                pngs.append(str(ruta))
            pdf_path = out / f"{nombre}.pdf"
            pg.emulate_media(media="print")
            pg.pdf(path=str(pdf_path), prefer_css_page_size=True, print_background=True,
                   width=f"{W}px", height=f"{H}px", margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
            nav.close()
        try:
            from pypdf import PdfReader
            n_pdf = len(PdfReader(str(pdf_path)).pages)
        except Exception:  # noqa: BLE001
            n_pdf = None
        npag = len(estado)
        informe.update({"pdf": str(pdf_path), "png": pngs, "paginas": estado, "paginas_pdf": n_pdf})
        for i, e in enumerate(estado, 1):
            if e["desborda"]:
                informe["avisos"].append(f"ERROR: la página {i} no cabe ni al 72 %. Recorte contenido o pase bloques a otra página.")
                codigo = 2
            elif e["zoom"] < 0.86:
                informe["avisos"].append(f"Página {i} densa (escala {e['zoom']:.2f}); la letra quedó pequeña. Considere recortar.")
            elif e["zoom"] >= 1.24:
                informe["avisos"].append(f"Página {i} con espacio libre (escala máxima); puede añadir un gráfico o ampliar bloques.")
        if n_pdf is not None and n_pdf != npag:
            informe["avisos"].append(f"ERROR: el PDF tiene {n_pdf} hojas pero el guacho define {npag} páginas.")
            codigo = 2
    print(json.dumps(informe, ensure_ascii=False, indent=2))
    sys.exit(codigo)


if __name__ == "__main__":
    main()

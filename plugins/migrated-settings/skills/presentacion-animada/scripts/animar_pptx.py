# -*- coding: utf-8 -*-
"""Aplica transiciones y animaciones NATIVAS de PowerPoint a un .pptx segun un guion JSON.
No toca el contenido: solo reemplaza <p:transition> y <p:timing> de cada diapositiva.

Uso:  python animar_pptx.py original.pptx plan.json salida.pptx

Formato de plan.json (ver references/efectos-pptx.md):
{
  "1": {"transicion": "fade", "velocidad": "slow",
        "pasos": [ {"auto": true, "grupos": [ [ {"id": 5, "efecto": "zoom", "ms": 700} ],
                                              [ {"id": 7, "efecto": "subir", "ms": 600} ] ] },
                   {"grupos": [ ... ]} ] }
}
- Cada PASO es un clic (o arranca solo si "auto": true; solo tiene sentido como primer paso).
- Dentro de un paso, los GRUPOS van uno detras de otro ("despues de la anterior").
- Los efectos de un mismo grupo arrancan juntos ("con la anterior"); "retardo" (ms) los escalona.
Diapositivas que no esten en el plan conservan sus animaciones originales.
"""
import re, sys, json, zipfile

sys.stdout.reconfigure(encoding="utf-8")

TRANSICIONES = {
    "fade": "<p:fade/>", "fade-negro": '<p:fade thruBlk="1"/>',
    "push-u": '<p:push dir="u"/>', "push-d": '<p:push dir="d"/>', "push-l": '<p:push dir="l"/>', "push-r": '<p:push dir="r"/>',
    "wipe-r": '<p:wipe dir="r"/>', "wipe-l": '<p:wipe dir="l"/>', "wipe-u": '<p:wipe dir="u"/>', "wipe-d": '<p:wipe dir="d"/>',
    "cover-l": '<p:cover dir="l"/>', "cover-u": '<p:cover dir="u"/>', "cover-r": '<p:cover dir="r"/>', "cover-d": '<p:cover dir="d"/>',
    "split": '<p:split orient="vert" dir="out"/>', "split-h": '<p:split orient="horz" dir="out"/>',
    "circle": "<p:circle/>", "zoom": '<p:zoom dir="in"/>', "dissolve": "<p:dissolve/>",
}
VELOCIDADES = {"slow", "med", "fast"}

class Ids:
    def __init__(self): self.n = 2
    def __call__(self):
        self.n += 1
        return self.n

def _vis(nid, sp):
    return (f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>')

def _anim(nid, sp, attr, a, b, ms, decel=False):
    d = ' decel="100000"' if decel else ''
    return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{nid()}"{d} dur="{ms}" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl><p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="{a}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="{b}"/></p:val></p:tav></p:tavLst></p:anim>')

def _filtro(nid, sp, f, ms):
    return (f'<p:animEffect transition="in" filter="{f}"><p:cBhvr><p:cTn id="{nid()}" dur="{ms}"/>'
            f'<p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl></p:cBhvr></p:animEffect>')

def efecto(nid, sp, ef, nodo, retardo, ms, opc):
    """Devuelve (xml_par, clase) de un efecto. clase: entr|emph|path"""
    cid = nid()
    if ef == "desvanecer":
        pre, body = ("10", "entr", "0"), _vis(nid, sp) + _filtro(nid, sp, "fade", ms)
    elif ef in ("barrido-arriba", "barrido-derecha", "barrido-izquierda", "barrido-abajo"):
        sub, f = {"barrido-arriba": ("4", "wipe(up)"), "barrido-derecha": ("8", "wipe(right)"),
                  "barrido-izquierda": ("2", "wipe(left)"), "barrido-abajo": ("1", "wipe(down)")}[ef]
        pre, body = ("22", "entr", sub), _vis(nid, sp) + _filtro(nid, sp, f, ms)
    elif ef in ("desde-izquierda", "desde-derecha", "subir", "bajar"):
        sub, x0, y0 = {"desde-izquierda": ("8", "0-#ppt_w/2", "#ppt_y"), "desde-derecha": ("2", "1+#ppt_w/2", "#ppt_y"),
                       "subir": ("4", "#ppt_x", "1+#ppt_h/2"), "bajar": ("1", "#ppt_x", "0-#ppt_h/2")}[ef]
        pre = ("2", "entr", sub)
        body = _vis(nid, sp) + _anim(nid, sp, "ppt_x", x0, "#ppt_x", ms, True) + _anim(nid, sp, "ppt_y", y0, "#ppt_y", ms, True)
    elif ef == "zoom":
        pre = ("53", "entr", "16")
        body = (_vis(nid, sp) + _anim(nid, sp, "ppt_w", "0", "#ppt_w", ms) + _anim(nid, sp, "ppt_h", "0", "#ppt_h", ms)
                + _filtro(nid, sp, "fade", ms))
    elif ef == "latido":
        esc = int(opc.get("escala", 112) * 1000)
        pre = ("6", "emph", "0")
        body = (f'<p:animScale><p:cBhvr><p:cTn id="{nid()}" dur="{ms}" autoRev="1" fill="hold"/><p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl></p:cBhvr>'
                f'<p:by x="{esc}" y="{esc}"/></p:animScale>')
    elif ef == "vaiven":
        dx, dy = opc.get("dx", 0.025), opc.get("dy", 0)
        rep = "indefinite" if opc.get("bucle", True) else str(int(opc.get("veces", 3)) * 1000)
        pre = ("0", "path", "0")
        body = (f'<p:animMotion origin="layout" path="M 0 0 L {dx} {dy} E" pathEditMode="relative" ptsTypes="">'
                f'<p:cBhvr><p:cTn id="{nid()}" dur="{ms}" autoRev="1" repeatCount="{rep}" fill="hold"/><p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl>'
                f'<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>')
    else:
        raise SystemExit(f"Efecto desconocido: {ef!r}")
    pid, cls, sub = pre
    grp = "0" if cls == "entr" else "1"
    extra = ' accel="50000" decel="50000"' if ef == "vaiven" else ""
    xml = (f'<p:par><p:cTn id="{cid}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}"{extra} fill="hold" grpId="{grp}" nodeType="{nodo}">'
           f'<p:stCondLst><p:cond delay="{retardo}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')
    return xml, cls

def duracion(ef, ms, retardo):
    if ef == "vaiven":
        return 0  # en bucle: no retrasa lo siguiente
    return retardo + ms * (2 if ef == "latido" else 1)

def timing(pasos, ids_validos, ids_sp, n):
    nid, pars, usados = Ids(), [], {}
    for pi, paso in enumerate(pasos):
        auto = bool(paso.get("auto"))
        pid = nid()
        cond = '<p:cond delay="indefinite"/>' + ('<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' if auto else "")
        internos, t = [], 0
        for gi, grupo in enumerate(paso["grupos"]):
            gid, efs, gmax = nid(), [], 0
            for ei, e in enumerate(grupo):
                sp = int(e["id"])
                if sp not in ids_validos:
                    raise SystemExit(f"Diapositiva {n}: no existe una forma de primer nivel con id={sp}")
                ef, ms, ret = e["efecto"], int(e.get("ms", 500)), int(e.get("retardo", 0))
                nodo = ("afterEffect" if auto else "clickEffect") if gi == 0 and ei == 0 else ("withEffect" if ei else "afterEffect")
                xml, cls = efecto(nid, sp, ef, nodo, ret, ms, e)
                efs.append(xml)
                usados.setdefault(sp, set()).add("0" if cls == "entr" else "1")
                gmax = max(gmax, duracion(ef, ms, ret))
            internos.append(f'<p:par><p:cTn id="{gid}" fill="hold"><p:stCondLst><p:cond delay="{t}"/></p:stCondLst>'
                            f'<p:childTnLst>{"".join(efs)}</p:childTnLst></p:cTn></p:par>')
            t += gmax
        pars.append(f'<p:par><p:cTn id="{pid}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>{"".join(internos)}</p:childTnLst></p:cTn></p:par>')
    bld = "".join(f'<p:bldP spid="{sp}" grpId="{g}"/>' for sp in sorted(usados) if sp in ids_sp for g in sorted(usados[sp]))
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>' + "".join(pars) +
            '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst>' + (f"<p:bldLst>{bld}</p:bldLst>" if bld else "") + "</p:timing>")

def ids_primer_nivel(x):
    """ids de los hijos directos de <p:spTree> (formas animables) y, aparte, los que son <p:sp>."""
    arbol = re.search(r"<p:spTree>(.*)</p:spTree>", x, re.S).group(1)
    validos, sps, prof, i = set(), set(), 0, 0
    for m in re.finditer(r"<(/?)p:(sp|grpSp|pic|cxnSp|graphicFrame)\b[^>]*?(/?)>", arbol):
        cierre, tag, auto = m.group(1), m.group(2), m.group(3)
        if cierre:
            prof -= 1
            continue
        if prof == 0:
            cid = re.search(r'<p:cNvPr id="(\d+)"', arbol[m.end():])
            if cid:
                validos.add(int(cid.group(1)))
                if tag == "sp":
                    sps.add(int(cid.group(1)))
        if not auto:
            prof += 1
    return validos, sps

def posiciones(zin):
    """archivo de diapositiva -> posicion en la presentacion (1, 2, ...). Tras insertar o reordenar
    laminas, slide11.xml puede ser la 9: el plan siempre habla de la posicion que ve el usuario."""
    pres = zin.read("ppt/presentation.xml").decode("utf-8")
    rels = zin.read("ppt/_rels/presentation.xml.rels").decode("utf-8")
    destino = {}
    for rel in re.findall(r"<Relationship\b[^>]*>", rels):
        rid, tgt = re.search(r'Id="([^"]+)"', rel), re.search(r'Target="([^"]+)"', rel)
        if rid and tgt:
            destino[rid.group(1)] = tgt.group(1).lstrip("/").replace("ppt/", "", 1)
    lst = re.search(r"<p:sldIdLst>(.*?)</p:sldIdLst>", pres, re.S)
    rids = re.findall(r'r:id="([^"]+)"', lst.group(1)) if lst else []
    return {"ppt/" + destino[r]: i for i, r in enumerate(rids, 1)}

def main():
    src, plan_path, dst = sys.argv[1:4]
    plan = json.load(open(plan_path, encoding="utf-8"))
    zin, zout = zipfile.ZipFile(src), zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
    pos = posiciones(zin)
    faltan = sorted(set(plan) - {str(p) for p in pos.values()}, key=int)
    if faltan:
        raise SystemExit(f"El plan menciona diapositivas que no existen: {faltan} (el deck tiene {len(pos)})")
    hechas = []
    for item in zin.infolist():
        data = zin.read(item.filename)
        n = str(pos.get(item.filename, ""))
        if n in plan:
            cfg = plan[n]
            x = data.decode("utf-8")
            tr = cfg.get("transicion", "fade")
            if tr not in TRANSICIONES:
                raise SystemExit(f"Diapositiva {n}: transicion desconocida {tr!r}. Use: {', '.join(TRANSICIONES)}")
            vel = cfg.get("velocidad", "med")
            vel = vel if vel in VELOCIDADES else "med"
            validos, sps = ids_primer_nivel(x)
            x = re.sub(r"<mc:AlternateContent[^>]*>(?:(?!</mc:AlternateContent>).)*?<p:transition.*?</mc:AlternateContent>", "", x, flags=re.S)
            x = re.sub(r"<p:transition\b[^>]*/>|<p:transition\b[^>]*>.*?</p:transition>", "", x, flags=re.S)
            x = re.sub(r"<p:timing>.*?</p:timing>", "", x, flags=re.S)
            nuevo = f'<p:transition spd="{vel}" advClick="1">{TRANSICIONES[tr]}</p:transition>' + timing(cfg["pasos"], validos, sps, n)
            ancla = "</p:clrMapOvr>" if "</p:clrMapOvr>" in x else "</p:cSld>"
            x = x.replace(ancla, ancla + nuevo, 1)
            data = x.encode("utf-8")
            hechas.append(int(n))
        zout.writestr(item, data)
    zout.close()
    print(f"Listo: {dst} · diapositivas animadas: {sorted(hechas)}")

if __name__ == "__main__":
    main()

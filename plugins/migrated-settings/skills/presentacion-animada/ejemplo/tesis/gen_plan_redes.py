# Guion de animación de las redes (láminas 14-20) a partir de los nombres "Red · ..." de cada forma.
import json, re
inv = json.load(open("inv_redes/inventario.json", encoding="utf-8"))
plan = json.load(open("plan.json", encoding="utf-8"))
e = lambda i, ef, ms=500, r=0: dict(id=i, efecto=ef, ms=ms, **({"retardo": r} if r else {}))

for d in inv["diapositivas"]:
    n = d["n"]
    if not 14 <= n <= 20:
        continue
    por = {f["nombre"]: f for f in d["formas"]}
    ID = lambda nombre: por[nombre]["id"]
    tiene = lambda nombre: nombre in por
    titulo = next(f["id"] for f in d["formas"] if f["texto"].startswith(("Red Semántica", "Red Sem")))
    pasos = [{"auto": True, "grupos": [[e(titulo, "desde-izquierda", 600)], [e(ID("Red · fondo"), "desvanecer", 400)]]}]
    if tiene("Red · principal"):                       # subred
        pasos.append({"grupos": [[e(ID("Red · principal"), "zoom", 600), e(ID("Red · principal texto"), "zoom", 600)],
                                 [e(ID("Red · principal"), "latido", 400), e(ID("Red · principal texto"), "latido", 400)]]})
        subs = sorted({m.group(1) for k in por if (m := re.fullmatch(r"Red · sub (\w+)", k))}, key=lambda s: por["Red · sub " + s]["x"])
        anterior = None
        for s in subs:
            g = []
            rel = f"Red · relacion {anterior}-{s}" if anterior else None
            if rel and tiene(rel):
                contra = "contradice" in por[rel + " texto"]["texto"]
                g.append([e(ID(rel), "barrido-derecha", 500), e(ID(rel + " texto"), "desvanecer", 400, 200)])
            g.append([e(ID("Red · parte " + s), "desvanecer", 300), e(ID("Red · sub " + s), "zoom", 500), e(ID("Red · sub " + s + " texto"), "zoom", 500)])
            if rel and tiene(rel) and contra:
                g.append([e(ID(rel + " texto"), "latido", 400, 0)])
            if tiene("Red · eje " + s):
                g.append([e(ID("Red · eje " + s), "barrido-abajo", 500)])
            k = 1
            while tiene(f"Red · cita {s} {k}"):
                c = f"Red · cita {s} {k}"
                g.append([e(ID(c), "subir", 350), e(ID(c + " texto"), "subir", 350)])
                k += 1
            pasos.append({"grupos": g})
            anterior = s
    else:                                              # red integradora
        cats = sorted({m.group(1) for k in por if (m := re.fullmatch(r"Red · cat (\w+)", k))}, key=lambda s: por["Red · cat " + s]["x"])
        g, anterior = [], None
        for c in cats:
            if anterior and tiene(f"Red · causa {anterior}-{c}"):
                g.append([e(ID(f"Red · causa {anterior}-{c}"), "barrido-derecha", 350)])
            g.append([e(ID("Red · cat " + c), "zoom", 450), e(ID("Red · cat " + c + " texto"), "zoom", 450)])
            anterior = c
        pasos.append({"grupos": g})
        hub = next(k for k in por if k.startswith("Red · hub") and not k.endswith("texto"))
        pasos.append({"grupos": [[e(ID("Red · asocia " + c), "desvanecer", 500, 120 * i) for i, c in enumerate(cats)],
                                 [e(ID(hub), "zoom", 700), e(ID(hub + " texto"), "zoom", 700)],
                                 [e(ID(hub), "latido", 450), e(ID(hub + " texto"), "latido", 450)]]})
    plan[str(n)]["pasos"] = pasos
json.dump(plan, open("plan_redes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({n: len(plan[str(n)]["pasos"]) - 1 for n in range(14, 21)}, "clics por lámina")

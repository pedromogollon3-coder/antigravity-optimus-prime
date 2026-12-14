import json
def e(i, ef, ms=500, r=0):
    d = {"id": i, "efecto": ef, "ms": ms}
    if r: d["retardo"] = r
    return d
def head(t, extra=()):
    return {"auto": True, "grupos": [[e(t, "desde-izquierda", 600)]] + [list(g) for g in extra]}
def paso(*grupos): return {"grupos": [list(g) for g in grupos]}
TR = ["push-u","wipe-r","split","cover-l","push-l","wipe-d","cover-u","zoom","circle","dissolve"]
P = {}
# 1 portada
P[1] = ("fade", "slow", [{"auto": True, "grupos": [[e(6,"desvanecer",600)],[e(8,"subir",700)],[e(10,"desde-izquierda",600)],[e(12,"desvanecer",500)],[e(52,"barrido-derecha",700)]]}])
def lista(t, bar):
    pasos = [head(t, [[e(bar, "barrido-abajo", 800)]])]
    items = [(9,8),(11,10),(13,12),(15,14),(17,16)]; con = [None,5,4,3,2]
    for k,(n,tx) in enumerate(items):
        g = [[e(n,"zoom",400), e(tx,"desde-derecha",500)]]
        if con[k]: g.insert(0,[e(con[k],"desvanecer",300)])
        pasos.append(paso(*g))
    pasos[-1]["grupos"].append([e(18,"desvanecer",300)])
    return pasos
P[2] = ("push-u","med", lista(7,6))
P[6] = ("push-l","med", lista(7,6))
P[11] = ("wipe-d","med", lista(7,6))
P[28] = ("circle","med", lista(7,6))
P[3] = ("wipe-r","med",[head(2),
  paso([e(4,"desde-izquierda",600),e(3,"desde-izquierda",600)]),
  paso([e(9,"barrido-derecha",400)],[e(6,"zoom",500),e(5,"zoom",500)]),
  paso([e(10,"barrido-derecha",400)],[e(8,"zoom",500),e(7,"zoom",500)])])
P[4] = ("split","med",[{"auto":True,"grupos":[[e(3,"desvanecer",500)],[e(5,"barrido-derecha",600)]]},
  paso([e(4,"zoom",700)],[e(6,"barrido-derecha",600)],[e(4,"latido",450)])])
P[5] = ("cover-l","med",[head(17),
  paso([e(3,"zoom",400),e(2,"zoom",600)],[e(2,"latido",450)]),
  paso([e(19,"desvanecer",400)],[e(4,"barrido-derecha",500),e(7,"barrido-derecha",500),e(10,"barrido-derecha",500),e(13,"barrido-derecha",500)]),
  paso([e(6,"zoom",300),e(5,"subir",500)]),paso([e(9,"zoom",300),e(8,"subir",500)]),
  paso([e(12,"zoom",300),e(11,"subir",500)]),paso([e(15,"zoom",300),e(14,"subir",500)])])
def tarjetas(t, cards, extra=None):
    pasos=[head(t)]
    for c in cards:
        pasos.append(paso([e(c[0],"zoom",500)]+[e(x,"desvanecer",500,100) for x in c[1:]]))
    if extra: pasos.append(paso(*extra))
    return pasos
P[7] = ("cover-u","med",[head(7),
  paso(*[[e(a,"zoom",450),e(a+1,"barrido-arriba",450)]+[e(a+k,"desvanecer",400,150) for k in (2,3,4)] for a in (19,24,29)]),
  paso(*[[e(a,"zoom",450),e(a+1,"barrido-arriba",450)]+[e(a+k,"desvanecer",400,150) for k in (2,3,4)] for a in (34,39,44)])])
cards4=[(6,7,8,9,10),(5,11,12,13,14),(3,15,16,17,18),(2,19,20,21,22,4)]
P[8] = ("zoom","med",tarjetas(23,cards4[:2])+tarjetas(23,[])[1:]) 
P[8] = ("zoom","med",[head(23),paso([e(6,"desde-izquierda",500)]+[e(x,"desvanecer",400,100) for x in (7,8,9,10)]),
  paso([e(5,"desde-derecha",500)]+[e(x,"desvanecer",400,100) for x in (11,12,13,14)]),
  paso([e(25,"desvanecer",500)]),
  paso([e(3,"desde-izquierda",500)]+[e(x,"desvanecer",400,100) for x in (15,16,17,18)]),
  paso([e(2,"desde-derecha",500),e(4,"desvanecer",500)]+[e(x,"desvanecer",400,100) for x in (19,20,21,22)])])
P[9] = ("push-u","med",[head(21,[[e(20,"barrido-derecha",600)]]),
  paso([e(24,"zoom",400),e(25,"zoom",400),e(26,"desde-izquierda",600),e(27,"desvanecer",500,200)]),
  paso([e(28,"barrido-abajo",400)],[e(29,"desvanecer",400)]),
  paso([e(30,"zoom",400),e(31,"zoom",400),e(32,"desde-derecha",600),e(33,"desvanecer",500,200)])])
P[10] = ("wipe-r","med",[{"auto":True,"grupos":[[e(5,"zoom",700)]]},
  paso([e(29,"barrido-derecha",500)],[e(7,"zoom",300),e(6,"desde-derecha",600)]),
  paso([e(35,"barrido-derecha",500)],[e(9,"zoom",300),e(8,"desde-derecha",600)]),
  paso([e(32,"barrido-derecha",500)],[e(11,"zoom",300),e(10,"desde-derecha",600)])])
P[12] = ("cover-l","med",[head(2),
  paso([e(3,"zoom",600)]),
  paso([e(14,"barrido-derecha",400)],[e(5,"zoom",300),e(4,"desde-derecha",500)]),
  paso([e(15,"barrido-derecha",400)],[e(7,"zoom",300),e(6,"desde-derecha",500)]),
  paso([e(16,"barrido-derecha",400)],[e(9,"zoom",300),e(8,"desde-derecha",500)]),
  paso([e(17,"barrido-derecha",400)],[e(11,"zoom",300),e(10,"desde-derecha",500)]),
  paso([e(18,"barrido-derecha",400)],[e(13,"zoom",300),e(12,"desde-derecha",500)])])
P[13] = ("push-l","med",[head(23),
  paso([e(6,"desde-izquierda",500)]+[e(x,"desvanecer",400,100) for x in (7,8,9,10)]),
  paso([e(5,"desde-derecha",500)]+[e(x,"desvanecer",400,100) for x in (11,12,13,14)]),
  paso([e(3,"desde-izquierda",500)]+[e(x,"desvanecer",400,100) for x in (15,16,17,18)]),
  paso([e(2,"desde-derecha",500),e(4,"desvanecer",500)]+[e(x,"desvanecer",400,100) for x in (19,20,21,22)])])
img = {14:81,15:79,16:73,17:79,18:75,19:77,20:101}
for n,i in img.items():
    P[n] = (None,"med",[{"auto":True,"grupos":[[e(13,"desde-izquierda",600)]]}, paso([e(i,"barrido-derecha",1800)])])
P[21] = (None,"med",[head(2)]+[paso([e(c,"zoom",300),e(t,"desde-izquierda",600)]) for c,t in ((3,4),(5,6),(7,8))])
for n in range(22,28):
    P[n] = (None,"med",[head(2)]+[paso([e(c,"zoom",300),e(t,"subir",600)]) for c,t in ((3,4),(5,6),(7,8))])
P[28] = ("circle","med", lista(7,6)) 
out, k = {}, 0
prev = None
for n in range(1,29):
    tr, vel, pasos = P[n]
    if tr is None or (n not in (1,2,6,11,28,3,4,5,7,8,9,10,12,13)):
        pass
    if n == 1: tr = "fade"
    elif n == 28: tr = "fade-negro"; vel = "slow"
    else:
        tr = TR[k % len(TR)]; k += 1
        if tr == prev: tr = TR[k % len(TR)]; k += 1
    prev = tr
    out[str(n)] = {"transicion": tr, "velocidad": vel, "pasos": pasos}
json.dump(out, open("plan.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), [v["transicion"] for v in out.values()])

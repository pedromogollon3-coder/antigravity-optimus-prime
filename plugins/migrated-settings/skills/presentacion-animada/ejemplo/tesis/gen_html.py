import html, json, re
from pptx import Presentation
prs = Presentation('orig.pptx')
S = {i + 1: s for i, s in enumerate(prs.slides)}

def shp(n, i):
    for sh in S[n].shapes:
        if sh.shape_id == i:
            return sh

def paras(n, i):
    out = []
    for p in shp(n, i).text_frame.paragraphs:
        t = p.text.replace('\xa0', ' ').strip()
        if not t:
            continue
        h = ''
        todos = all(r.font.bold for r in p.runs if r.text.strip())
        for r in p.runs:
            tx = html.escape(r.text.replace('\xa0', ' '))
            h += f'<b>{tx}</b>' if (r.font.bold and not todos and tx.strip()) else tx
        out.append((t, h.strip(), todos))
    return out

def lines(n, i, cls=''):
    h, buf = '', []
    def flush():
        nonlocal h, buf
        if buf:
            h += '<ul>' + ''.join(f'<li>{b}</li>' for b in buf) + '</ul>'
            buf = []
    for t, x, _ in paras(n, i):
        if t.startswith('•'):
            buf.append(re.sub(r'^•\s*', '', x))
        else:
            flush()
            h += f'<p{cls}>{x}</p>'
    flush()
    return h

def titulo(n, i):
    ps = paras(n, i)
    h = f'<h2>{html.escape(ps[0][0])}</h2>'
    for t, x, _ in ps[1:]:
        h += f'<div class="sub">{x}</div>'
    return f'<header>{h}</header>'

def pie(n):
    return f'<footer class="pie"><img data-logo alt="">Tesis Doctoral · Pedro Mogollón · UNESR<span class="num">{n:02d}</span></footer>'

def sec(n, cuerpo, tr='slide'):
    return f'<!-- {n} -->\n<section class="deck" data-transition="{tr}">\n{cuerpo}\n{pie(n)}\n<aside class="notes" data-nota="{n}"></aside>\n</section>\n'

out = []
t1 = ''.join(f'<div>{html.escape(t)}</div>' for t, _, _ in paras(1, 6))
tt = [t for t, _, _ in paras(1, 8)]
out.append(f'''<!-- 1 -->
<section class="portada" data-transition="zoom"><div class="centro" style="padding:0 50px">
  <img class="escudo" data-logo alt="Logo UNESR" style="border-radius:12px;width:200px;height:auto">
  <div class="inst">{t1}</div>
  <h1 class="tesis">{html.escape(tt[0])}</h1>
  <p class="tenue" style="font-size:17px;margin:6px 40px">{html.escape(tt[1])}</p>
  <div class="firma" style="margin-top:22px">Autor: Lcdo. Pedro Mogollón · Tutora: Dra. Amada Mercado</div>
  <div class="firma" style="margin-top:6px;color:var(--tenue)">Los Teques, 2026</div></div>
  <aside class="notes" data-nota="1"></aside>
</section>
''')

TRL = ['slide', 'convex', 'zoom']
def lista(n):
    items = [(9, 8), (11, 10), (13, 12), (15, 14), (17, 16)]
    cols = ['acento', 'info', 'positivo', 'alerta', 'peligro']
    li = ''.join(f'<li class="card prop fragment der"><span class="num-c bg-{c}">{k + 1}</span><div><strong>{html.escape(paras(n, t)[0][0])}</strong></div></li>' for k, ((nm, t), c) in enumerate(zip(items, cols)))
    return sec(n, titulo(n, 7) + f'<ol class="filas" style="margin-top:14px">{li}</ol>', TRL[n % 3])

out.append(lista(2))

def col3(n, h, b):
    ps = paras(n, h)
    return (f'<article class="card fragment subir"><h3 class="acento">{ps[0][1]}</h3>'
            f'<div class="tenue" style="font-size:14px;margin-bottom:6px">{"".join(x for _, x, _ in ps[1:])}</div>{lines(n, b)}</article>')
arrow = '<div class="mueve fragment"><svg viewBox="0 0 100 40" aria-hidden="true"><line x1="0" y1="20" x2="74" y2="20"/><polygon points="70,4 100,20 70,36"/></svg></div>'
out.append(sec(3, titulo(3, 2) + f'<div class="cadena" style="grid-template-columns:1fr 56px 1fr 56px 1fr;align-items:start">{col3(3, 4, 3)}{arrow}{col3(3, 6, 5)}{arrow}{col3(3, 8, 7)}</div>', 'convex'))

q = ''.join(f'<p>{x}</p>' for _, x, _ in paras(4, 4))
out.append(sec(4, f'<header><h2 style="text-align:center">{html.escape(paras(4, 3)[0][0])}</h2></header><blockquote class="pregunta fragment zoom">{q}</blockquote>', 'zoom'))

cards = ''.join(f'<article class="card fragment subir"><span class="num-c bg-{c}">{k + 1}</span>{lines(5, i)}</article>' for k, (i, c) in enumerate(zip((5, 8, 11, 14), ('acento', 'info', 'positivo', 'alerta'))))
out.append(sec(5, titulo(5, 17) + f'<div class="card general fragment zoom"><small>{html.escape(paras(5, 3)[0][0])}</small>{lines(5, 2)}</div><div class="eti fragment">{html.escape(paras(5, 19)[0][0])}</div><div class="cuatro">{cards}</div>', 'slide'))

out.append(lista(6))

seis = ''
for a in (19, 24, 29, 34, 39, 44):
    seis += f'<article class="card mini fragment subir"><h3 class="info">{html.escape(paras(7, a + 2)[0][0])}</h3><div class="acento tag">{html.escape(paras(7, a + 3)[0][0])}</div>{lines(7, a + 4)}</article>'
out.append(sec(7, titulo(7, 7) + f'<div class="seis">{seis}</div>', 'convex'))

def cuatro(n, tit, remate=None):
    spec = [((8, 9, 10), 'acento'), ((12, 13, 14), 'info'), ((16, 17, 18), 'positivo'), ((20, 21, 22), 'alerta')]
    h = ''
    for (a, b, c), col in spec:
        h += (f'<article class="card fragment subir"><h3 class="{col}">{"".join(x for _, x, _ in paras(n, a))}</h3>'
              f'<div class="tag acento">{"".join(x for _, x, _ in paras(n, b))}</div>{lines(n, c)}</article>')
    r = f'<p class="llamado fragment zoom" style="margin-top:12px">{html.escape(paras(n, remate)[0][0])}</p>' if remate else ''
    return titulo(n, tit) + f'<div class="cuatro2">{h}</div>' + r
out.append(sec(8, cuatro(8, 23, 25), 'zoom'))

def caja(n, i):
    ps = paras(n, i)
    return f'<strong class="acento">{html.escape(ps[0][0])}</strong>' + ''.join(f'<p>{x}</p>' for _, x, _ in ps[1:])
out.append(sec(9, f'<header><h2>{html.escape(paras(9, 21)[0][0])}</h2></header>'
  f'<div class="metodo"><div class="card b-acento fragment izq"><span class="num-c bg-acento">1</span><div>{caja(9, 27)}</div></div>'
  f'<div class="subordina fragment"><svg viewBox="0 0 30 50"><path d="M15 2 V40 M5 30 L15 44 L25 30"/></svg><span>subordina</span></div>'
  f'<div class="card b-info fragment der"><span class="num-c bg-info">2</span><div>{caja(9, 33)}</div></div></div>', 'slide'))

def caja2(n, i):
    ps = paras(n, i)
    return f'<h3 class="acento">{html.escape(ps[0][0])}</h3>' + ''.join(
        (f'<ul><li>{re.sub(r"^•\s*", "", x)}</li></ul>' if t.startswith('•') else f'<p class="tenue">{x}</p>') for t, x, _ in ps[1:])
cen = ''.join(f'<div>{html.escape(t)}</div>' for t, _, _ in paras(10, 5))
out.append(sec(10, f'<header><h2>Estrategia metodológica</h2></header><div class="estrategia"><div class="card centro-e fragment zoom">{cen}</div><div class="tres-c">'
  + ''.join(f'<article class="card fragment der"><span class="num-c bg-{c}">{k + 1}</span><div>{caja2(10, i)}</div></article>' for k, (i, c) in enumerate(((6, 'acento'), (8, 'info'), (10, 'positivo')))) + '</div></div>', 'convex'))

out.append(lista(11))

ei = ''.join(f'<article class="card fragment der"><span class="num-c bg-{c}">{k + 1}</span><div>{caja2(12, i)}</div></article>' for k, (i, c) in enumerate(((4, 'acento'), (6, 'info'), (8, 'positivo'), (10, 'alerta'), (12, 'peligro'))))
out.append(sec(12, f'<header><h2>{html.escape(paras(12, 2)[0][0])}</h2></header><div class="etica"><div class="eje fragment zoom">{"<br>".join(html.escape(t) for t, _, _ in paras(12, 3))}</div><div class="items">{ei}</div></div>', 'slide'))

out.append(sec(13, cuatro(13, 23), 'convex'))

RJ = r"C:\Users\pedro\Documents\Tesis de Grado\redes_json"
FL = '<svg viewBox="0 0 90 30"><path d="M4 15 H80 M68 5 L82 15 L68 25"/></svg>'
FL2 = '<svg viewBox="0 0 90 30"><path d="M22 5 L8 15 L22 25 M8 15 H82 M68 5 L82 15 L68 25"/></svg>'

def topo(ids, aristas):
    grado = {i: 0 for i in ids}
    for a, b in aristas:
        grado[b] += 1
    orden_, quedan = [], set(ids)
    while quedan:
        listos = sorted(i for i in quedan if grado[i] == 0) or sorted(quedan)
        p = listos[0]
        orden_.append(p)
        quedan.discard(p)
        for a, b in aristas:
            if a == p:
                grado[b] -= 1
    return orden_

def red_html(archivo):
    d = json.load(open(f"{RJ}\\{archivo}", encoding="utf-8"))
    por = {n["id"]: n for n in d["nodos"]}
    mains = [n for n in d["nodos"] if n["nivel"] == "categoria_principal"]
    esc = lambda t: html.escape(t)
    if len(mains) == 1:
        subs = [n["id"] for n in d["nodos"] if n["nivel"] == "subcategoria"]
        rs = [r for r in d["relaciones"] if r["origen"] in subs and r["destino"] in subs]
        orden_ = topo(subs, [(r["origen"], r["destino"]) for r in rs])
        h = f'<div class="r-main fragment zoom">{esc(mains[0]["label"])}</div><div class="r-cols">'
        for k, s in enumerate(orden_):
            if k:
                r = next((r for r in rs if {r["origen"], r["destino"]} == {orden_[k - 1], s}), None)
                if r:
                    c = r["tipo"] == "contradice"
                    h += f'<div class="r-rel{" contra" if c else ""} flecha fragment" data-fragment-index="{k + 1}">{FL2 if c else FL}<span>{esc(r["tipo"])}</span></div>'
                else:
                    h += '<div></div>'
            citas = sorted((por[r["origen"]] for r in d["relaciones"] if r["destino"] == s and por[r["origen"]]["tipo"].startswith("cita")), key=lambda n: n["id"])
            chips = "".join(f'<div class="r-cita{" vivo" if c["tipo"] == "cita_in_vivo" else ""}">{esc(c["label"])}</div>' for c in citas)
            h += f'<div class="r-col fragment subir" data-fragment-index="{k + 1}"><div class="r-sub">{esc(por[s]["label"])}</div>{chips}</div>'
        return f'<div class="red-s">{h}</div>'
    ids = [m["id"] for m in mains]
    asoc = [r for r in d["relaciones"] if r["tipo"] != "es causa de"]
    hub = max(set(r["destino"] for r in asoc), key=lambda x: sum(r["destino"] == x for r in asoc))
    causa = [(r["origen"], r["destino"]) for r in d["relaciones"] if r["tipo"] == "es causa de" and hub not in (r["origen"], r["destino"])]
    fila = topo([i for i in ids if i != hub], causa)
    piezas = []
    for k, i in enumerate(fila):
        if k:
            piezas.append(f'<div class="m-fl flecha fragment" data-fragment-index="1">{FL}</div>')
        piezas.append(f'<div class="m-cat fragment zoom" data-fragment-index="1">{esc(por[i]["label"])}</div>')
    h = '<div class="m-fila">' + "".join(piezas) + '</div>'
    h += f'<div class="m-asoc fragment" data-fragment-index="2">{esc(asoc[0]["tipo"])} ↓</div><div class="m-hub fragment zoom" data-fragment-index="2">{esc(por[hub]["label"])}</div>'
    return f'<div class="red-m">{h}</div>'

for n, f in {14: "red_C1.json", 15: "red_C2.json", 16: "red_C3.json", 17: "red_C4.json", 18: "red_C5.json",
             19: "red_C6.json", 20: "red_integradora.json"}.items():
    t = html.escape(paras(n, 13)[0][0])
    out.append(sec(n, f'<header><h2 style="font-size:24px">{t}</h2></header>{red_html(f)}', 'slide'))

for n in range(21, 28):
    cols = ((4, 'acento'), (6, 'info'), (8, 'positivo'))
    bl = ''.join(f'<div class="card fragment subir"><strong class="{c}">{html.escape(paras(n, i)[0][0])}</strong><p>{" ".join(x for _, x, _ in paras(n, i)[1:])}</p></div>' for i, c in cols)
    out.append(sec(n, titulo(n, 2) + f'<div class="bloques">{bl}</div>', 'slide'))

out.append(lista(28))
s = ''.join(out)
open('diapositivas.html', 'w', encoding='utf-8').write(s)
print(len(out), len(s))

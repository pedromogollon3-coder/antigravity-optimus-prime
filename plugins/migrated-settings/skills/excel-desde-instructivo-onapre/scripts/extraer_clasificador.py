# -*- coding: utf-8 -*-
"""Extrae el Clasificador Presupuestario de Recursos y Egresos (PDF ONAPRE) a JSON [[código, denominación], ...].

Uso: python -I extraer_clasificador.py <clasificador.pdf> <pag_desde> <pag_hasta> <salida.json>
     (en el PDF 2025 de 553 páginas, el listado de códigos va de la página 23 a la 101)

Cómo une las denominaciones que ocupan varios renglones: dentro de una misma denominación los renglones están a ~12,6 puntos;
entre una partida y la siguiente, a 15 o más. Un renglón con menos de 14 puntos de separación es continuación; si no, es el
nombre del código que viene (algunas celdas tienen el código centrado o abajo). Si existe el índice de egresos del skill
"clasificador-presupuestario-vzla", se usa para corregir los nombres que se desalinean. Revise al final los nombres que
empiezan en minúscula o quedan vacíos (el PDF 2025 trae 4.01.07.88.00 sin denominación).
"""
import fitz, re, json, io, sys, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
PDF, P0, P1, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
d = fitz.open(PDF)
rx = re.compile(r'^\d\.\d\d\.\d\d\.\d\d\.\d\d$')
rows = []
for pn in range(P0 - 1, P1):
    words = d[pn].get_text('words')
    lines = {}
    for w in words:
        lines.setdefault(round((w[1] + w[3]) / 2 / 2.5), []).append(w)
    pend = []; prev_y = None; prev_kind = None
    for y in sorted(lines):
        ws = sorted(lines[y], key=lambda w: w[0]); txt = [w[4] for w in ws]
        yc = (ws[0][1] + ws[0][3]) / 2
        if not txt or (len(txt) == 1 and txt[0].isdigit() and ws[0][0] > 250): continue
        gap = (yc - prev_y) if prev_y is not None else 99
        if rx.fullmatch(txt[0]):
            inline = ' '.join(txt[1:]).strip()
            rows.append([txt[0], ' '.join(pend + ([inline] if inline else [])).strip()]); pend = []
            prev_y, prev_kind = yc, 'code'; continue
        if ws[0][0] <= 120: continue
        t = ' '.join(txt)
        if gap < 14:                                   # mismo bloque de texto: continuación
            if pend: pend[-1] += ' ' + t
            elif rows: rows[-1][1] = (rows[-1][1] + ' ' + t).strip()
        else:                                          # bloque nuevo: es el nombre del código que viene
            if rows and not rows[-1][1]: rows[-1][1] = t
            else: pend.append(t)
        prev_y, prev_kind = yc, 'name'
    if pend and rows: rows[-1][1] = (rows[-1][1] + ' ' + ' '.join(pend)).strip()
seen = set(); out = []
for c, n in rows:
    if c in seen: continue
    seen.add(c); out.append([c, re.sub(r'\s+', ' ', n).strip()])
ing = [x for x in out if x[0].startswith('3')]; egr = [x for x in out if x[0].startswith('4')]
print('recursos', len(ing), 'egresos', len(egr), 'sin nombre', sum(1 for x in out if not x[1]))
cands = glob.glob(r'C:/Users/pedro/AppData/Roaming/Claude/local-agent-mode-sessions/skills-plugin/*/*/skills/clasificador-presupuestario-vzla/references/indices')
idx = {}
dd = cands[0] if cands else None
for f in (glob.glob(dd + '/indice_4_*.txt') if dd else []):
    for l in open(f, encoding='utf-8'):
        m = re.match(r'^(4\.\d\d\.\d\d\.\d\d\.\d\d)\s+(.*)$', l.strip())
        if m: idx[m.group(1)] = m.group(2).strip()
E = dict(egr)
print('indice', len(idx), 'faltan en pdf', [c for c in idx if c not in E][:20], 'faltan en indice', [c for c in E if c not in idx][:20])
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
dif = [(c, E[c], idx[c]) for c in idx if c in E and norm(E[c]) != norm(idx[c])]
print('nombres distintos', len(dif))
for x in dif[:12]: print('  ', x)
for x in out[:5] + ing[100:105]: print(x)

# ---- combinar: egresos con el índice oficial del skill de clasificador cuando el PDF se desalinea
def elegir(c, pdfn, idxn):
    a, b = norm(pdfn), norm(idxn)
    if a == b: return pdfn
    if a.startswith(b) and len(a) > len(b): return idxn      # al PDF se le pegó el nombre siguiente
    if b.startswith(a): return idxn                           # el PDF quedó cortado
    if pdfn[:1].islower() and not idxn[:1].islower(): return idxn   # al PDF se le pegó el final del anterior
    return pdfn
final = []
for c, n in out:
    if c in idx: n = elegir(c, n, idx[c])
    final.append([c, n])
json.dump(final, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
F = dict(final)
print('--- egresos que siguen distintos del índice')
for c in idx:
    if norm(F[c]) != norm(idx[c]): print('  ', c, '| PDF:', F[c][:70], '| IDX:', idx[c][:70])
print('--- recursos sospechosos')
for c, n in final:
    if c.startswith('3') and (not n or n[0].islower() or len(n) > 140): print('  ', c, n[:120])

OVR = {'4.01.07.72.00': 'Becas al personal de alto nivel y de dirección',
       '4.01.07.73.00': 'Aporte patronal para gastos de guarderías y preescolar para hijos e hijas del personal de alto nivel y de dirección',
       '4.01.07.88.00': '(sin denominación en el Clasificador publicado)',
       '4.01.07.91.00': 'Ayudas especiales asignadas al personal de alto nivel y dirección',
       '4.01.07.92.00': 'Ayudas especiales asignadas para altos funcionarios y altas funcionarias del poder público y de elección popular',
       '4.01.07.94.00': 'Otras subvenciones a altos funcionarios y altas funcionarias del poder público y de elección popular'}
final = [[c, OVR.get(c, n)] for c, n in final]
json.dump(final, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('guardado', len(final))

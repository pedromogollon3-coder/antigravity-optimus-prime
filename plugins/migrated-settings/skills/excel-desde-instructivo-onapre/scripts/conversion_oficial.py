# -*- coding: utf-8 -*-
"""Tabla partida -> cuenta económica a partir del Clasificador Económico de los Egresos (ONAPRE 2026).

clasif_economico_2026.json = {'cuentas': [[código, denominación]], 'partidas': [[partida, cuenta, texto, '(nn%)', página]]}
tabla_conversion(codigos_formulario) -> (filas, avisos)
  filas: (prefijo, cuenta normal, cuenta si es gasto de capital o '', denominación, nota), ordenadas de lo general a lo específico
  La cuenta se ajusta a una línea de detalle del formulario (2127 / 0420): si el clasificador es más detallado, sube al nivel que tenga el formulario.
"""
import json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))


def _seg(c):
    return c.split('.')


def _sig(c):                       # índice del último segmento distinto de cero
    s = _seg(c)
    k = len(s) - 1
    while k > 0 and s[k].strip('0') == '':
        k -= 1
    return k


def _padre(c):
    s = _seg(c); k = _sig(c)
    if k == 0: return None
    s[k] = '0' * len(s[k]); return '.'.join(s)


def _desc(d, c):                   # d es descendiente de c
    k = _sig(c); return d != c and _seg(d)[:k + 1] == _seg(c)[:k + 1]


def _pct(p):
    m = re.search(r'\d+', p or ''); return int(m[0]) if m else 100


def prefijo(p):
    s = p.split('.')
    while len(s) > 1 and s[-1] == '00': s.pop()
    return '.'.join(s)


# cuando el clasificador da dos cuentas de capital con 100 %, la elegida (y por qué)
PREFERIDA_CAPITAL = {'4.03.18.00.00': ('2.1.2.0.1.1.08.00.0', 'IVA de proyectos: se toma la cuenta de contratación con terceros (obras y compras contratadas); si el proyecto es por administración directa use 2.1.2.0.1.1.07.03.0.')}
ESPECIALES = {'2.1.1.9.9.0.00.00.0': '2.1.1.0.9.9.00.00.0'}   # rectificaciones: el formulario usa otro código


def tabla_conversion(codigos_form, ruta=None):
    if not ruta:
        ruta = next(x for x in (os.path.join(AQUI, 'clasif_economico_2026.json'), os.path.join(AQUI, '..', 'assets', 'clasif_economico_2026.json')) if os.path.exists(x))
    J = json.load(open(ruta, encoding='utf-8'))
    nom = dict(J['cuentas'])
    form = set(codigos_form)
    hojas = {c for c in form if not any(_desc(o, c) for o in form)}
    avisos = []

    def ajustar(e):
        e = ESPECIALES.get(e, e); x = e
        while x and x not in form: x = _padre(x)
        if x in hojas: return x
        avisos.append(f'{e} ({nom.get(e, "")}) no tiene línea de detalle en el formulario' + (f'; la más cercana es el total {x}' if x else ''))
        return None

    # 1) asignaciones válidas: sin la sección de entes empresariales y sin las "Excepto:"
    cand = {}
    excepto = []                   # (cuenta, partida padre)
    for p, e, txt, pct, pg in J['partidas']:
        if e.startswith('2.1.1.0.2.'): continue
        if any(e == ce and _desc_p(p, pp) for ce, pp in excepto): continue
        if 'Excepto' in txt: excepto.append((e, p))
        cand.setdefault(p, []).append((e, _pct(pct), pct))
    filas = []
    for p, cs in cand.items():
        cap = [c for c in cs if c[0].startswith('2.1.2.')]
        nor = [c for c in cs if not c[0].startswith('2.1.2.')] or cap
        if nor is cap: cap = []
        b = max(nor, key=lambda c: c[1]); c_ = max(cap, key=lambda c: c[1]) if cap else None
        nota = []
        if p in PREFERIDA_CAPITAL:
            c_ = next(x for x in cap if x[0] == PREFERIDA_CAPITAL[p][0]); nota.append(PREFERIDA_CAPITAL[p][1])
        if p not in PREFERIDA_CAPITAL and (len(nor) > 1 or len(cap) > 1) or any(x[2] for x in cs if x[2] not in ('', '(100%)')):
            nota.append('El clasificador la reparte: ' + '; '.join(f'{x[0]} {x[2]}'.strip() for x in cs) + '. El libro no reparte por porcentaje: usa la columna B (o la C si el gasto es de capital); ajústela si lo necesita.')
        bf = ajustar(b[0]) or ESPECIALES.get(b[0], b[0])
        cf = (ajustar(c_[0]) or c_[0]) if c_ else None
        if cf == bf: cf = None
        filas.append((prefijo(p), bf, cf or '', nom.get(b[0], ''), ' '.join(nota)))
    filas.sort(key=lambda f: [int(x) for x in f[0].split('.')[1:]])
    return filas, avisos


def _desc_p(p, pp):                # partida p cuelga de la partida pp
    a, b = prefijo(pp), prefijo(p)
    return b != a and b.startswith(a + '.')


def cobertura(filas, partidas):
    """Partidas (lista de códigos de detalle) que no encuentran prefijo en la tabla."""
    pref = [f[0] for f in filas]
    return [p for p in partidas if not any(p == x or p.startswith(x + '.') for x in pref)]


def fila_final(filas, libres=40):
    return 6 + len(filas) + libres - 1


def formula_cuenta(c, flag, hoja, f0, f1):
    """Código económico de la partida en c: la columna C (gasto de capital) si flag es verdadero y la fila la trae; si no, la B."""
    P = f'{hoja}!$A${f0}:$A${f1}'
    m = f'1/(({P}<>"")*(LEFT({c},LEN({P}))={P}))'
    vb = f'LOOKUP(2,{m},{hoja}!$B${f0}:$B${f1})'
    vc = f'LOOKUP(2,{m},{hoja}!$C${f0}:$C${f1})'
    return f'=IF({c}="","",IFERROR(IF(AND({flag},LEN({vc}&"")>1),{vc},{vb}),"SIN CONVERSIÓN"))'


def escribir_hoja(ws, filas, forma, criterio_capital, hojas_form, put, cap, head, widths, F_TIT, F_NOTA, F_B, TXT, CEN, WRAP, libres=40):
    ws.sheet_view.showGridLines = False
    ws.merge_cells('A1:F1')
    put(ws, 'A1', f'CONVERSIÓN DE PARTIDAS AL CLASIFICADOR ECONÓMICO (para la Forma {forma})', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:F3')
    put(ws, 'A2', 'Tabla tomada del Clasificador Económico de los Egresos (ONAPRE, edición 2026). Cada partida toma la línea cuyo prefijo coincida más largo. '
        f'Columna C: cuenta que se usa cuando el gasto es de capital ({criterio_capital}); si está vacía se usa la B. '
        f'Cuando el clasificador es más detallado que la Forma {forma}, la cuenta ya está llevada a la línea de la forma. '
        'Las filas en rojo son cuentas que la forma no trae: si usa esa partida, escriba en B la línea de la forma donde la quiere reportar. Puede agregar filas al final.',
        font=F_NOTA, al=WRAP, border=False)
    ws.row_dimensions[2].height = 30; ws.row_dimensions[3].height = 30
    for j, t in enumerate(['PREFIJO DE PARTIDA', f'CUENTA ECONÓMICA ({forma})', 'CUENTA SI ES GASTO DE CAPITAL', 'DENOMINACIÓN DE LA CUENTA (clasificador)', 'NOTA', f'¿LÍNEA DE DETALLE DE LA {forma}?']):
        head(ws, 5, 1 + j, 5, 1 + j, t)
    ws.row_dimensions[5].height = 32
    widths(ws, {'A': 16, 'B': 22, 'C': 22, 'D': 60, 'E': 60, 'F': 14})
    from openpyxl.styles import Font
    rojo = Font(name=F_NOTA.name, size=F_NOTA.size, color='C00000', bold=True)
    f1 = fila_final(filas, libres)
    for k in range(f1 - 5):
        r = 6 + k
        x = filas[k] if k < len(filas) else (None, None, None, '', '')
        cap(ws, f'A{r}', x[0], fmt=TXT); cap(ws, f'B{r}', x[1], fmt=TXT); cap(ws, f'C{r}', x[2] or None, fmt=TXT)
        put(ws, f'D{r}', x[3] or None, font=F_NOTA)
        falta = x[1] and x[1] not in hojas_form
        put(ws, f'E{r}', (('No tiene línea en la Forma ' + forma + '. ') if falta else '') + (x[4] or '') or None, font=rojo if falta else F_NOTA)
        put(ws, f'F{r}', f'=IF(B{r}="","",IF(COUNTIF(LINEAS_{forma},B{r})>0,"SÍ","NO"))', font=F_NOTA, al=CEN)
    ws.freeze_panes = 'B6'; ws.auto_filter.ref = f'A5:F{f1}'
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = '5:5'; ws.print_area = f'A1:F{6 + len(filas) - 1}'
    return f1


def hojas_formulario(codigos):
    form = set(codigos)
    return {c for c in form if not any(_desc(o, c) for o in form)}

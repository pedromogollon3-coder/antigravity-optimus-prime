# -*- coding: utf-8 -*-
"""Utilidades compartidas por generar_matriz.py y generar_informe.py."""
import json, sys, collections

CAL = {'A': 'Adecuado', 'O': 'Adecuado con observaciones', 'R': 'Requiere ajuste',
       'C': 'Contrario a ley nacional', 'N': 'Materia propia municipal'}
DEF = {
 'A': 'Conforme con la ley nacional; no requiere cambios de fondo.',
 'O': 'Conforme en el fondo, con errores de forma: remisiones internas erradas, erratas, duplicados, denominaciones desactualizadas o exceso de recaudos.',
 'R': 'Remite a leyes derogadas, usa unidades de medida no admitidas o es impreciso o incompleto: debe modificarse antes de la sanción.',
 'C': 'Choca con la CRBV o con una ley nacional, o excede la competencia municipal o del órgano: debe suprimirse o reformularse.',
 'N': 'Materia técnica o local sin norma nacional específica de contraste.',
}
COL = {'A': 'C6EFCE', 'O': 'FFF2CC', 'R': 'FCD5B4', 'C': 'F4B6B6', 'N': 'E7E6E6'}
FCOL = {'A': '1E5631', 'O': '7F6000', 'R': '974706', 'C': '8B0000', 'N': '404040'}


def cargar(path):
    return json.load(open(path, encoding='utf8'))


def cargar_todo(args):
    arts = cargar(args.articulos)
    arts = arts['articulos'] if isinstance(arts, dict) else arts
    an = {int(k): v for k, v in cargar(args.analisis).items()}
    marco = cargar(args.marco) if args.marco else []
    if isinstance(marco, dict):          # se pasó marco_base.json completo
        marco = marco.get('leyes', [])
    inf = cargar(args.informe) if getattr(args, 'informe', None) else {}
    faltan = [a['num'] for a in arts if a['num'] not in an]
    if faltan:
        sys.exit(f'analisis.json no califica estos artículos: {faltan}')
    malos = [k for k, v in an.items() if v.get('cal') not in CAL]
    if malos:
        sys.exit(f'Calificación inválida (use A, O, R, C o N) en los artículos: {malos}')
    return arts, an, marco, inf


def cifras(arts, an):
    cnt = collections.Counter(an[a['num']]['cal'] for a in arts)
    total = len(arts)
    d = {'total': total}
    for k in CAL:
        d[k] = cnt.get(k, 0)
        d['p' + k] = round(cnt.get(k, 0) * 100 / total) if total else 0
    d['lista_C'] = ', '.join(str(a['num']) for a in arts if an[a['num']]['cal'] == 'C') or 'ninguno'
    d['lista_R'] = ', '.join(str(a['num']) for a in arts if an[a['num']]['cal'] == 'R') or 'ninguno'
    d['lista_resaltados'] = ', '.join(str(a['num']) for a in arts if a.get('resaltado')) or 'ninguno'
    return d


def sintesis(texto, n=260):
    return texto if len(texto) <= n else texto[:n].rsplit(' ', 1)[0] + '…'


def rangos(nums):
    if not nums:
        return ''
    out = []; s = p = nums[0]
    for x in nums[1:]:
        if x == p + 1:
            p = x; continue
        out.append(f'{s}' if s == p else f'{s}-{p}'); s = p = x
    out.append(f'{s}' if s == p else f'{s}-{p}')
    return ', '.join(out)

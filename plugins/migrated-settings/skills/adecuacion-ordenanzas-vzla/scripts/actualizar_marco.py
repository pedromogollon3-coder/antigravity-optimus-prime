# -*- coding: utf-8 -*-
"""Incorpora al marco de referencia del skill lo aprendido en un análisis.

La fuente única es scripts/marco_base.json. Este script:
  1. agrega las leyes nuevas del marco del caso (marco.json);
  2. actualiza las existentes cuando el caso trae un dato mejor verificado
     (AN o G.O. por encima de Conocida, y esta por encima de Verificar);
  3. agrega las sustituciones nuevas (leyes derogadas -> vigentes);
  4. registra el cambio en el historial;
  5. regenera las tablas de references/marco-normativo.md.
Si el caso trae una Gaceta distinta para una ley ya verificada, no la sobrescribe:
la reporta como CONFLICTO para que se revise a mano.

Uso:
  python actualizar_marco.py --caso marco.json --ordenanza "Nombre de la ordenanza" \
         [--sustituciones sustituciones.json] [--fecha 2026-11-17] [--simular]
  python actualizar_marco.py --regenerar      # solo reescribe las tablas del .md

marco.json: lista de {materia, instrumento, gaceta, fuente, observacion}
  fuente ∈ {AN, G.O., Conocida, Verificar}
sustituciones.json: lista de {cita, situacion, sustituta}
"""
import argparse, json, os, re, datetime, sys

DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(DIR, 'marco_base.json')
MD = os.path.join(DIR, '..', 'references', 'marco-normativo.md')
RANGO = {'AN': 3, 'G.O.': 3, 'Conocida': 1, 'Verificar': 0}
INI_L, FIN_L = '<!-- INICIO TABLA LEYES (generada por actualizar_marco.py) -->', '<!-- FIN TABLA LEYES -->'
INI_S, FIN_S = '<!-- INICIO TABLA SUSTITUCIONES (generada por actualizar_marco.py) -->', '<!-- FIN TABLA SUSTITUCIONES -->'
INI_H, FIN_H = '<!-- INICIO HISTORIAL (generado por actualizar_marco.py) -->', '<!-- FIN HISTORIAL -->'


def clave(s):
    s = s.lower().translate(str.maketrans('áéíóúüñ', 'aeiouun'))
    s = re.sub(r'\(.*?\)', '', s)                       # quita siglas entre paréntesis
    s = re.sub(r'\b(ley de )?reforma( parcial)? de (la )?', '', s)
    s = re.sub(r'\bdecreto[- ]ley( n[°o]? ?[\d.]+)?( con rango.*?ley)?( de| sobre)?\b', '', s)
    return re.sub(r'[^a-z0-9]', '', s)


def norm_fuente(f):
    f = (f or '').strip()
    fl = f.lower()
    if fl.startswith('verificar') or 'no figura' in fl: return 'Verificar'
    if fl in ('an', 'portal an') or fl.startswith('portal an') or 'asamblea' in fl: return 'AN'
    if fl.startswith('g.o') or 'gaceta' in fl or 'pdf' in fl: return 'G.O.'
    if fl.startswith('conocida'): return 'Conocida'
    return 'Verificar'


def gnum(g):
    m = re.search(r'(\d[\d.]{3,})', g or '')
    return m.group(1).replace('.', '') if m else ''


def esc(s):
    return (s or '').replace('|', '/').replace('\n', ' ')


def regenerar_md(base):
    md = open(MD, encoding='utf8').read()
    filas = ['| Materia | Instrumento | Gaceta Oficial | Fuente | Verificado |', '|---|---|---|---|---|']
    for l in sorted(base['leyes'], key=lambda x: (x.get('materia', ''), x['instrumento'])):
        filas.append(f"| {esc(l.get('materia'))} | {esc(l['instrumento'])} | {esc(l.get('gaceta'))} | "
                     f"{esc(l.get('fuente'))} | {esc(l.get('verificado'))} |")
    sus = ['| La ordenanza cita… | Situación | Debe citar… |', '|---|---|---|']
    for s in base['sustituciones']:
        sus.append(f"| {esc(s['cita'])} | {esc(s['situacion'])} | {esc(s['sustituta'])} |")
    his = ['| Fecha | Ordenanza analizada | Cambios |', '|---|---|---|']
    for h in base.get('historial', []):
        his.append(f"| {esc(h['fecha'])} | {esc(h['ordenanza'])} | {esc(h['cambios'])} |")
    for ini, fin, cuerpo in ((INI_L, FIN_L, filas), (INI_S, FIN_S, sus), (INI_H, FIN_H, his)):
        bloque = ini + '\n' + '\n'.join(cuerpo) + '\n' + fin
        if ini in md:
            md = re.sub(re.escape(ini) + r'.*?' + re.escape(fin), lambda m: bloque, md, flags=re.S)
        else:
            md = md.rstrip() + '\n\n' + bloque + '\n'
    md = re.sub(r'Última actualización: .*', f"Última actualización: {base.get('actualizado', '')}.", md)
    open(MD, 'w', encoding='utf8').write(md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--caso'); ap.add_argument('--sustituciones'); ap.add_argument('--ordenanza', default='')
    ap.add_argument('--fecha', default=datetime.date.today().isoformat())
    ap.add_argument('--simular', action='store_true', help='muestra los cambios sin guardarlos')
    ap.add_argument('--regenerar', action='store_true')
    a = ap.parse_args()
    base = json.load(open(BASE, encoding='utf8'))
    if a.regenerar:
        regenerar_md(base); print('Tablas regeneradas en', os.path.normpath(MD)); return
    if not a.caso and not a.sustituciones:
        sys.exit('Indica --caso y/o --sustituciones (o --regenerar).')

    idx = {clave(l['instrumento']): l for l in base['leyes']}
    nuevas, mejoradas, conflictos, sin_cambio = [], [], [], 0
    for l in (json.load(open(a.caso, encoding='utf8')) if a.caso else []):
        l = dict(l); l['fuente'] = norm_fuente(l.get('fuente'))
        k = clave(l['instrumento'])
        if not k: continue
        if k not in idx:
            l['verificado'] = a.fecha[:7] if RANGO[l['fuente']] >= 3 else ''
            base['leyes'].append(l); idx[k] = l; nuevas.append(l['instrumento']); continue
        old = idx[k]
        ro, rn = RANGO.get(norm_fuente(old.get('fuente')), 0), RANGO[l['fuente']]
        g_old, g_new = gnum(old.get('gaceta')), gnum(l.get('gaceta'))
        if ro >= 3 and rn >= 3 and g_old and g_new and g_old != g_new:
            conflictos.append(f"{old['instrumento']}: base {old.get('gaceta')} / caso {l.get('gaceta')}"); continue
        if rn > ro or (rn == ro and rn >= 3):
            cambio = []
            for f in ('gaceta', 'fuente'):
                if l.get(f) and l.get(f) != old.get(f): cambio.append(f'{f}: {old.get(f)} -> {l.get(f)}'); old[f] = l[f]
            if l.get('observacion') and l['observacion'] not in (old.get('observacion') or ''):
                old['observacion'] = ((old.get('observacion') or '') + ' ' + l['observacion']).strip()
            if rn >= 3: old['verificado'] = a.fecha[:7]
            if cambio: mejoradas.append(f"{old['instrumento']} ({'; '.join(cambio)})")
            else: sin_cambio += 1
        else:
            sin_cambio += 1

    nsus = []
    if a.sustituciones:
        ks = {clave(s['cita']) for s in base['sustituciones']}
        for s in json.load(open(a.sustituciones, encoding='utf8')):
            if clave(s['cita']) not in ks:
                base['sustituciones'].append(s); ks.add(clave(s['cita'])); nsus.append(s['cita'])

    print(f'Leyes nuevas ({len(nuevas)}):', *(['  + ' + x for x in nuevas] or ['  ninguna']), sep='\n')
    print(f'Leyes con datos mejorados ({len(mejoradas)}):', *(['  ~ ' + x for x in mejoradas] or ['  ninguna']), sep='\n')
    print(f'Sustituciones nuevas ({len(nsus)}):', *(['  + ' + x for x in nsus] or ['  ninguna']), sep='\n')
    print(f'Sin cambios: {sin_cambio}')
    if conflictos:
        print('CONFLICTOS (no se modificaron; revisar a mano en la Gaceta):', *['  ! ' + c for c in conflictos], sep='\n')
    if a.simular:
        print('(simulación: no se guardó nada)'); return
    if nuevas or mejoradas or nsus or conflictos:
        resumen = f'{len(nuevas)} leyes nuevas, {len(mejoradas)} mejoradas, {len(nsus)} sustituciones nuevas'
        if conflictos: resumen += f', {len(conflictos)} conflictos pendientes'
        base.setdefault('historial', []).append({'fecha': a.fecha, 'ordenanza': a.ordenanza or '(sin nombre)', 'cambios': resumen})
        base['actualizado'] = a.fecha
        json.dump(base, open(BASE, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        regenerar_md(base)
        print(f'Marco actualizado: {len(base["leyes"])} leyes, {len(base["sustituciones"])} sustituciones.')
    else:
        print('El marco de referencia ya contenía todo lo del caso; no se modificó.')


if __name__ == '__main__':
    main()

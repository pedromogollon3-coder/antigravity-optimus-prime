# -*- coding: utf-8 -*-
"""Clasificador Económico de los Egresos (PDF ONAPRE) -> JSON {cuentas, partidas}.

Uso: python -I extraer_clasificador_economico.py <clasificador.pdf> <salida.json>
Cada cuenta económica (9 segmentos) va seguida de sus partidas (4.PP.GG.EE.SS), a veces con "(nn%)".
Las partidas listadas tras una que dice "Excepto:" son excepciones: conversion_oficial.py las descarta.
"""
import fitz, re, json, sys
pdf, out = sys.argv[1:3]
RE = re.compile(r'^(\d\.\d\.\d\.\d\.\d\.\d\.\d\d\.\d\d\.\d)\s*(.*)$')
RP = re.compile(r'^(4\.\d\d\.\d\d\.\d\d\.\d\d)\s*(\(\s*\d+\s*%\s*\))?\s*(.*)$')
SKIP = ('CÓDIGO ECONÓMICO', 'DENOMINACIÓN CÓDIGO', 'PRESUPUESTARIA', 'DENOMINACIÓN PARTIDA', 'CLASIFICADOR ECONÓMICO DE')
items = []
for i, p in enumerate(fitz.open(pdf)):
    for l in p.get_text().split('\n'):
        t = l.strip()
        if not t or t.startswith(SKIP) or re.fullmatch(r'\d{1,2}', t): continue
        m = RE.match(t)
        if m: items.append(['E', m[1], m[2], '', i + 1]); continue
        m = RP.match(t)
        if m: items.append(['P', m[1], m[3], (m[2] or '').replace(' ', ''), i + 1]); continue
        if items: items[-1][2] = (items[-1][2] + ' ' + t).strip()
cuentas, partidas, cur = [], [], None
for k, c, n, pct, pg in items:
    n = re.sub(r'\s+', ' ', n)
    if k == 'E': cur = c; cuentas.append([c, n])
    else: partidas.append([c, cur, n, pct, pg])
json.dump({'cuentas': cuentas, 'partidas': partidas}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('cuentas', len(cuentas), 'asignaciones', len(partidas))

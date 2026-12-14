# -*- coding: utf-8 -*-
"""Extrae líneas 'código + denominación' de un rango de páginas del PDF (clasificadores, cuenta ahorro-inversión).

Uso:  python -I extraer_lineas_codigo.py <instructivo.pdf> <pag_desde> <pag_hasta> <salida.json> [--patron REGEX] [--especiales "TEXTO1|TEXTO2"]

--patron      expresión del código (por defecto, la del clasificador económico de 9 segmentos: 1.1.1.2.1.2.05.03.0).
              Para partidas use: '4\\.\\d\\d\\.\\d\\d\\.\\d\\d\\.\\d\\d'
--especiales  rótulos sin código que deben conservarse en su posición (p. ej. 'RESULTADO ECONOMICO|RESULTADO FINANCIERO|SUPERÁVIT FINANCIERO|DÉFICIT FINANCIERO|Ahorro/ Desahorro')
Quita duplicados por código (el PDF a veces repite bloques) y une denominaciones partidas en dos líneas.
La salida es una lista [[código, denominación], ...]; los especiales van con código "".
Revise el orden de los especiales: la extracción de texto no siempre respeta el orden visual.
"""
import sys, re, json
import fitz, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

pdf, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
pat = sys.argv[sys.argv.index('--patron') + 1] if '--patron' in sys.argv else r'\d\.\d\.\d\.\d\.\d\.\d\.\d\d\.\d\d\.\d'
esp = sys.argv[sys.argv.index('--especiales') + 1].split('|') if '--especiales' in sys.argv else []
rx = re.compile(pat)
d = fitz.open(pdf)
rows, seen = [], set()
for n in range(a, b + 1):
    lines = [l.strip() for l in d[n - 1].get_text().split('\n')]
    i = 0
    while i < len(lines):
        l = lines[i]
        if rx.fullmatch(l):
            name = lines[i + 1] if i + 1 < len(lines) else ''
            j = i + 2
            while j < len(lines) and lines[j] and not rx.fullmatch(lines[j]) and lines[j][0].islower():
                name += ' ' + lines[j]; j += 1
            if l not in seen:
                rows.append([l, name.strip()]); seen.add(l)
            i = j; continue
        for s in esp:
            if s and l.upper().startswith(s.upper()):
                rows.append(['', l])
        i += 1
json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'{len(rows)} líneas ({sum(1 for r in rows if not r[0])} sin código) -> {out}')

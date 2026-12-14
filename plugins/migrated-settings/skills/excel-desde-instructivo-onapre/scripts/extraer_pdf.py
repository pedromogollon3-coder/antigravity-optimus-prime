# -*- coding: utf-8 -*-
"""Extrae un instructivo ONAPRE en PDF para poder leerlo por partes.

Uso:  python -I extraer_pdf.py <instructivo.pdf> <carpeta_salida> [--dpi 130] [--umbral 900]

Produce en <carpeta_salida>:
  texto.txt        texto de todas las páginas, separado por '######## PAGINA n'
  formularios.txt  mapa 'FORMULARIO NNNN -> páginas donde se menciona' y el índice (marcadores) del PDF
  pNNN.png         imagen de cada página con poco texto (suelen ser los dibujos de los formularios)
  leer.py          ayuda: python -I leer.py 41 57  -> imprime esas páginas limpias
Si casi no hay texto (PDF escaneado), lo avisa: hay que pasar OCR (ocrmypdf) antes.
"""
import sys, os, re
import fitz

pdf, out = sys.argv[1], sys.argv[2]
dpi = int(sys.argv[sys.argv.index('--dpi') + 1]) if '--dpi' in sys.argv else 130
umbral = int(sys.argv[sys.argv.index('--umbral') + 1]) if '--umbral' in sys.argv else 900
os.makedirs(out, exist_ok=True)
d = fitz.open(pdf)
total = 0
mapa = {}
with open(os.path.join(out, 'texto.txt'), 'w', encoding='utf-8') as f:
    for i, p in enumerate(d):
        t = p.get_text(); total += len(t)
        f.write(f'\n\n######## PAGINA {i+1}\n{t}')
        for m in set(re.findall(r'FORM(?:ULARIO|A)\s*:?\s*(\d{3,4})', t)):
            mapa.setdefault(m, []).append(i + 1)
        if len(t.strip()) < umbral:
            p.get_pixmap(dpi=dpi).save(os.path.join(out, f'p{i+1:03d}.png'))
with open(os.path.join(out, 'formularios.txt'), 'w', encoding='utf-8') as f:
    f.write(f'Páginas: {d.page_count}\n\nMarcadores del PDF:\n')
    for lv, tit, pg in d.get_toc():
        f.write(f'{"  "*(lv-1)}{tit}  (pág. {pg})\n')
    f.write('\nFormularios mencionados (número -> páginas):\n')
    for k in sorted(mapa):
        f.write(f'{k}: {mapa[k]}\n')
with open(os.path.join(out, 'leer.py'), 'w', encoding='utf-8') as f:
    f.write('''import re,sys,io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t=open(__file__.replace('leer.py','texto.txt'),encoding='utf-8').read()
P=re.split(r'\\n\\n######## PAGINA (\\d+)\\n',t); P={int(P[i]):P[i+1] for i in range(1,len(P),2)}
a,b=int(sys.argv[1]),int(sys.argv[2])
for n in range(a,b+1):
    s=re.sub(r'[ \\t]+',' ',P[n]); s=re.sub(r'\\n\\s*\\n+','\\n',s)
    print('=====',n); print(s.replace('\\n',' | '))
''')
print(f'Páginas: {d.page_count} | caracteres de texto: {total} | imágenes de páginas con poco texto: '
      f'{len([x for x in os.listdir(out) if x.endswith(".png")])}')
if total < d.page_count * 200:
    print('ATENCIÓN: el PDF parece escaneado (muy poco texto). Pase OCR antes: ocrmypdf --language spa entrada.pdf salida.pdf')
print('Formularios:', ', '.join(sorted(mapa)))

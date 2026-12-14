# -*- coding: utf-8 -*-
"""Separa una ordenanza (.docx, .pdf o .txt) en títulos y artículos.

Uso:
  python extraer_articulos.py <proyecto> --salida articulos.json [--vigente <ordenanza_vigente>]

Produce articulos.json (ver references/formato-informe.md) e imprime un diagnóstico:
artículos faltantes o duplicados, resaltados, control de cambios y, con --vigente,
la similitud de cada artículo con la ordenanza vigente.
"""
import argparse, json, re, sys, zipfile, difflib, os

ART_RE = re.compile(r'(?im)^\s*Art[íi]culos?\s*\.?\s*(\d+)\s*[°º]?\s*[\.\-:–]+\s*')
TIT_RE = re.compile(r'(?im)^\s*(T[ÍI]TULO|T[íi]tulo)\s+([IVXLC]+)\b\.?\s*[-–:]?\s*(.*)$')


def leer_docx(path):
    """Devuelve (texto, {arts con resaltado}, {arts con control de cambios}).

    El resaltado se asigna al artículo en curso según la posición del párrafo en el documento,
    no buscando el texto resaltado (fragmentos cortos como "Registro Mercantil" se repiten en
    muchos artículos y darían falsos positivos)."""
    z = zipfile.ZipFile(path)
    x = z.read('word/document.xml').decode('utf8')
    parrafos, resaltados, cambios = [], set(), set()
    actual, visto_uno = None, False
    for p in re.findall(r'<w:p[ >].*?</w:p>', x, re.S):
        txt = ''.join(re.findall(r'<w:t[^>]*>([^<]*)', p))
        txt = (txt.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
                  .replace('&quot;', '"').replace('&apos;', "'"))
        parrafos.append(txt)
        m = ART_RE.match(txt)
        if m:
            n = int(m.group(1))
            if n == 1: visto_uno = True
            if visto_uno: actual = n
        if actual is None:
            continue
        runs = re.findall(r'<w:r[ >].*?</w:r>', p, re.S)
        hl = ''.join(''.join(re.findall(r'<w:t[^>]*>([^<]*)', r)) for r in runs
                     if ('w:highlight' in r) or ('<w:shd ' in r and 'w:fill="FFFF00"' in r))
        if hl.strip():
            resaltados.add(actual)
        if '<w:ins ' in p or '<w:del ' in p:
            cambios.add(actual)
    return '\n'.join(parrafos), resaltados, cambios


def leer_pdf(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit('Falta pypdf: pip install pypdf')
    r = PdfReader(path)
    t = '\n'.join((pg.extract_text() or '') for pg in r.pages)
    if len(t.strip()) < 200:
        sys.exit('El PDF no tiene texto extraíble (¿es un escaneo?). Aplica OCR antes de continuar.')
    return t


def leer(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.docx':
        return leer_docx(path)
    if ext == '.pdf':
        return leer_pdf(path), set(), set()
    return open(path, encoding='utf8', errors='replace').read(), set(), set()


def normaliza(s):
    return re.sub(r'\s+', ' ', s).strip()


def separar(texto):
    texto = re.sub(r'-\s*\n\s*', '', texto)          # guiones de corte de línea
    texto = re.sub(r'Art[íi]culo\s+(\d)\s+(\d)', r'Artículo \1\2', texto)  # "Artículo 4 8" del PDF
    # títulos: posición -> nombre
    titulos = []
    for m in TIT_RE.finditer(texto):
        nombre = f"TÍTULO {m.group(2).upper()}"
        resto = m.group(3).strip()
        if not resto:  # el nombre del título suele venir en la línea siguiente
            sig = texto[m.end():m.end() + 200].strip().split('\n')
            resto = ' '.join(x.strip() for x in sig[:2] if x.strip())
        titulos.append((m.start(), f"{nombre} – {resto[:120].strip().capitalize()}"))
    marcas = list(ART_RE.finditer(texto))
    preambulo = normaliza(texto[:marcas[0].start()]) if marcas else normaliza(texto)
    arts, vistos = [], {}
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        cuerpo = texto[m.end():fin]
        # cortar el encabezado del título siguiente pegado al final del artículo
        cuerpo = re.split(r'(?im)^\s*(?:T[ÍI]TULO|T[íi]tulo)\s+[IVXLC]+\b', cuerpo)[0]
        num = int(m.group(1))
        tit = ''
        for pos, nom in titulos:
            if pos < m.start():
                tit = nom
        arts.append({'num': num, 'titulo': tit, 'texto': normaliza(cuerpo), 'pos': m.start()})
    # descartar artículos citados antes del art. 1 (p. ej. el sumario de la Gaceta)
    primeros = [k for k, a in enumerate(arts) if a['num'] == 1]
    if primeros:
        arts = arts[primeros[0]:]
    for a in arts:
        a.pop('pos')
    return preambulo, arts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('proyecto')
    ap.add_argument('--salida', required=True)
    ap.add_argument('--vigente')
    a = ap.parse_args()

    texto, resaltados, cambios = leer(a.proyecto)
    preambulo, arts = separar(texto)
    nums = [x['num'] for x in arts]
    faltan = [n for n in range(1, max(nums) + 1) if n not in nums] if nums else []
    dups = sorted({n for n in nums if nums.count(n) > 1})

    for x in arts:
        x['resaltado'] = x['num'] in resaltados
        x['cambios'] = x['num'] in cambios
        x['similitud_vigente'] = None

    if a.vigente:
        tv, _, _ = leer(a.vigente)
        _, av = separar(tv)
        V = {x['num']: x['texto'] for x in av}
        k = lambda s: re.sub(r'[^a-z0-9áéíóúñ]', '', s.lower())
        for x in arts:
            if x['num'] in V:
                x['similitud_vigente'] = round(difflib.SequenceMatcher(
                    None, k(x['texto']), k(V[x['num']]), autojunk=False).ratio(), 3)
    diag = {'faltantes': faltan, 'duplicados': dups,
            'resaltados': [x['num'] for x in arts if x['resaltado']],
            'con_cambios': [x['num'] for x in arts if x['cambios']]}
    out = {'fuente': os.path.basename(a.proyecto), 'preambulo': preambulo,
           'articulos': arts, 'diagnostico': diag}
    json.dump(out, open(a.salida, 'w', encoding='utf8'), ensure_ascii=False, indent=1)

    print(f'Artículos: {len(arts)} (del {nums[0] if nums else "-"} al {nums[-1] if nums else "-"})')
    print(f'Títulos distintos: {len({x["titulo"] for x in arts})}')
    print('Faltantes:', faltan or 'ninguno')
    print('Duplicados:', dups or 'ninguno')
    print('Con resaltado:', diag['resaltados'] or 'ninguno')
    print('Con control de cambios:', diag['con_cambios'] or 'ninguno')
    if a.vigente:
        sims = [x['similitud_vigente'] for x in arts if x['similitud_vigente'] is not None]
        iguales = sum(1 for s in sims if s >= 0.985)
        print(f'Comparación con la vigente: {iguales} de {len(arts)} artículos prácticamente idénticos '
              f'(similitud >= 98,5 %).')
        distintos = [(x['num'], x['similitud_vigente']) for x in arts
                     if x['similitud_vigente'] is not None and x['similitud_vigente'] < 0.985]
        if distintos:
            print('Artículos que cambian:', distintos[:60])
        if iguales >= 0.95 * len(arts):
            print('ATENCIÓN: el proyecto es casi idéntico a la vigente. Confirma con el usuario qué texto analizar.')
    print('Guardado en', a.salida)


if __name__ == '__main__':
    main()

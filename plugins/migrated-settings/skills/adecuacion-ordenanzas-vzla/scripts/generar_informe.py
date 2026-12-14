# -*- coding: utf-8 -*-
"""Genera el informe técnico-jurídico de adecuación en Word (.docx).

Uso:
  python generar_informe.py --articulos articulos.json --analisis analisis.json \
         --marco marco.json --informe informe.json --salida Informe.docx [--matriz "Matriz.xlsx"]
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import CAL, DEF, COL, cargar_todo, cifras, rangos
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ap = argparse.ArgumentParser()
ap.add_argument('--articulos', required=True); ap.add_argument('--analisis', required=True)
ap.add_argument('--marco'); ap.add_argument('--informe', required=True); ap.add_argument('--salida', required=True)
ap.add_argument('--matriz', default='', help='nombre del archivo Excel anexo, para citarlo en el informe')
args = ap.parse_args()
arts, an, marco, inf = cargar_todo(args)
M = inf.get('metadatos', {})
cf = cifras(arts, an)
fmt = lambda s: s.format(**cf)
NAVY = RGBColor(0x1F, 0x38, 0x64)

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
for lvl, size in ((1, 14), (2, 12)):
    h = doc.styles[f'Heading {lvl}']; h.font.name = 'Calibri'; h.font.size = Pt(size)
    h.font.color.rgb = NAVY; h.font.bold = True; h.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
sec.left_margin = sec.right_margin = Cm(2.5); sec.top_margin = sec.bottom_margin = Cm(2.2)


def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcol); tcPr.append(sh)


def para(text, bold=False, italic=False, size=None, align=None, after=6, color=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p


def rich(parts, style=None, after=6):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    for t, b in parts:
        p.add_run(t).bold = b
    p.paragraph_format.space_after = Pt(after)


def table(headers, rows, widths, font=9):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(font); r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, '1F3864')
    trPr = t.rows[0]._tr.get_or_add_trPr(); e = OxmlElement('w:tblHeader'); e.set(qn('w:val'), 'true'); trPr.append(e)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            fill = None
            if isinstance(v, tuple): v, fill = v
            cells[i].text = ''; cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(font)
            if fill: shade(cells[i], fill)
    for row in t.rows:
        for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    para('', after=4)


# ---------- Carátula
for line in [M.get('republica', 'REPÚBLICA BOLIVARIANA DE VENEZUELA'), M.get('estado', ''), M.get('organo', ''), M.get('dependencia', '')]:
    if line: para(line, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para('', after=40)
para('INFORME TÉCNICO-JURÍDICO DE ADECUACIÓN NORMATIVA', bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, color=NAVY)
para(M.get('titulo_ordenanza', ''), size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
para('Contraste artículo por artículo con la normativa nacional vigente', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=60)
para(M.get('lugar_fecha', ''), align=WD_ALIGN_PARAGRAPH.CENTER)
para('Documento de trabajo para la discusión en comisión. No es vinculante.', italic=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ---------- I. Objeto
ntit = len({a.get('titulo', '') for a in arts})
doc.add_heading('I. Objeto y alcance', 1)
para(f'Este informe examina la adecuación del {M.get("titulo_ordenanza", "proyecto de ordenanza")} '
     f'({cf["total"]} artículos, {ntit} títulos) a la Constitución y a las leyes nacionales vigentes, '
     f'para apoyar su discusión en el seno de {M.get("dependencia", "la comisión").lower() or "la comisión"}.')
para('El análisis es jurídico-normativo. No se pronuncia sobre la conveniencia técnica o política de las '
     'soluciones del proyecto, salvo cuando estas chocan con una norma superior.')
if M.get('texto_examinado'): para(M['texto_examinado'])
if M.get('objeto_extra'): para(M['objeto_extra'])

# ---------- II. Metodología
doc.add_heading('II. Metodología', 1)
para('Cada artículo se contrastó con cinco criterios:', after=3)
for lead, t in [('Jerarquía normativa: ', 'la ordenanza tiene rango de ley local, pero se subordina a la Constitución y a las leyes nacionales (art. 7 CRBV).'),
                ('Competencia: ', 'si la materia es municipal (arts. 178-179 CRBV; art. 56 LOPPM) o está reservada al Poder Nacional (art. 156 CRBV), y si el órgano al que se atribuye cada potestad es el competente.'),
                ('Reserva legal: ', 'en especial en materia sancionatoria (art. 49.6 CRBV) y tributaria (art. 317 CRBV y art. 3 COT).'),
                ('Vigencia de las normas citadas: ', 'si las leyes a las que remite el proyecto siguen vigentes.'),
                ('Técnica legislativa: ', 'remisiones internas, duplicidades, erratas y coherencia interna.')]:
    rich([(lead, True), (t, False)], style='List Bullet', after=2)
para('Cada artículo recibió una de estas cinco calificaciones:', after=3)
table(['Calificación', 'Significado', 'Arts.'], [((CAL[k], COL[k]), DEF[k], cf[k]) for k in 'AONRC'], [4, 10.5, 1.5])
para('La vigencia de las leyes del marco normativo se verificó, cuando fue posible, en el portal de leyes de la '
     'Asamblea Nacional. Las marcadas "verificar" deben cotejarse con la Gaceta Oficial antes de citarse en un acto formal.',
     italic=True, size=10)

# ---------- III. Marco
doc.add_heading('III. Marco normativo nacional aplicable', 1)
if marco:
    table(['Materia', 'Instrumento', 'Gaceta Oficial'],
          [(m.get('materia', ''), m.get('instrumento', ''), m.get('gaceta', '')) for m in marco], [3.2, 9, 3.8], font=8.5)

# ---------- IV. Observaciones generales
if inf.get('observaciones_generales'):
    doc.add_heading('IV. Observaciones generales', 1)
    para('Estos problemas atraviesan todo el proyecto. Resolverlos corrige de una vez un número importante de artículos.')
    for i, o in enumerate(inf['observaciones_generales'], 1):
        rich([(f'{i}. {o["titulo"]} ', True), (fmt(o['texto']), False)])

# ---------- V. Análisis por título
doc.add_heading('V. Análisis comparativo artículo por artículo', 1)
anexo = f' ("{os.path.basename(args.matriz)}")' if args.matriz else ''
para('Para cada título se presentan los artículos que requieren alguna acción, ordenados por gravedad. Los '
     'artículos adecuados o de materia propia municipal se listan al final del título. La matriz completa, con '
     f'el texto íntegro de cada artículo, está en el anexo en Excel{anexo}.')
ORDER = {'C': 0, 'R': 1, 'O': 2}
bloques = []
for a in arts:
    t = a.get('titulo', '') or 'Disposiciones sin título'
    if not bloques or bloques[-1][0] != t: bloques.append((t, []))
    bloques[-1][1].append(a)
hay_res = False
for t, lista in bloques:
    doc.add_heading(t, 2)
    act = sorted([a for a in lista if an[a['num']]['cal'] in ORDER], key=lambda a: (ORDER[an[a['num']]['cal']], a['num']))
    ok = [a['num'] for a in lista if an[a['num']]['cal'] not in ORDER]
    if act:
        grupos = {}
        for a in act:
            e = an[a['num']]; grupos.setdefault((e['cal'], e.get('norma', ''), e.get('obs', ''), e.get('prop', '')), []).append(a)
        rows, vistos = [], set()
        for a in act:
            e = an[a['num']]; key = (e['cal'], e.get('norma', ''), e.get('obs', ''), e.get('prop', ''))
            if key in vistos: continue
            vistos.add(key); g = grupos[key]
            hay_res |= any(x.get('resaltado') for x in g)
            lab = ('Art. ' if len(g) == 1 else 'Arts. ') + ', '.join(f"{x['num']}{' ★' if x.get('resaltado') else ''}" for x in g)
            rows.append((lab, (CAL[key[0]], COL[key[0]]), key[1], key[2] + (f'\n► Propuesta: {key[3]}' if key[3] else '')))
        table(['Art.', 'Calificación', 'Norma de contraste', 'Observación y propuesta'], rows, [1.6, 2.3, 3.8, 8.3], font=8.5)
    if ok:
        para(f'Sin observaciones de fondo (adecuados o materia propia municipal): arts. {rangos(ok)}.', italic=True, size=9.5, after=8)
if hay_res:
    para('★ Artículo resaltado en el archivo de trabajo de la comisión.', italic=True, size=9)

# ---------- VI-VIII
if inf.get('lagunas'):
    doc.add_heading('VI. Lagunas del proyecto', 1)
    para('Además de lo que el proyecto dice, interesa lo que omite. Estas materias tienen base en la ley nacional y conviene regularlas:')
    for l in inf['lagunas']:
        rich([(l['titulo'] + ' ', True), (fmt(l['texto']), False)])
ORD = ['PRIMERA', 'SEGUNDA', 'TERCERA', 'CUARTA', 'QUINTA', 'SEXTA', 'SÉPTIMA', 'OCTAVA', 'NOVENA', 'DÉCIMA']
if inf.get('conclusiones'):
    doc.add_heading('VII. Conclusiones', 1)
    for i, c in enumerate(inf['conclusiones']):
        rich([(f'{ORD[i] if i < len(ORD) else i + 1}: ', True), (fmt(c), False)])
if inf.get('recomendaciones'):
    doc.add_heading('VIII. Recomendaciones', 1)
    para('En orden de prioridad:', after=3)
    for r in inf['recomendaciones']:
        p = doc.add_paragraph(style='List Number'); p.add_run(fmt(r)); p.paragraph_format.space_after = Pt(3)

doc.add_heading('Anexo', 1)
para(f'Anexo A – Matriz de adecuación{anexo}. Contiene todos los artículos con su texto íntegro, la norma de contraste, '
     'la calificación, la observación y la redacción sugerida, con filtros y un resumen que se recalcula automáticamente.')
para('Este informe no sustituye la verificación de las Gacetas Oficiales en la fuente primaria. Las citas marcadas '
     '"verificar" deben cotejarse antes de incorporarse a un acto formal.', italic=True, size=9.5)

nombre = M.get('nombre_corto', 'Ordenanza')
for s_ in doc.sections:
    p = s_.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f'Informe de adecuación normativa – {nombre} – pág. ')
    r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), 'PAGE')
    rr = OxmlElement('w:r'); tt = OxmlElement('w:t'); tt.text = '1'; rr.append(tt); fld.append(rr); p._p.append(fld)

doc.save(args.salida)
print(f'Informe guardado: {args.salida}')

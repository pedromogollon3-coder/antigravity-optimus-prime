# -*- coding: utf-8 -*-
"""Genera la matriz de adecuación en Excel.

Uso:
  python generar_matriz.py --articulos articulos.json --analisis analisis.json \
         --marco marco.json [--informe informe.json] --salida Matriz.xlsx
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import CAL, DEF, COL, FCOL, cargar_todo, sintesis
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ap = argparse.ArgumentParser()
ap.add_argument('--articulos', required=True); ap.add_argument('--analisis', required=True)
ap.add_argument('--marco'); ap.add_argument('--informe'); ap.add_argument('--salida', required=True)
args = ap.parse_args()
arts, an, marco, inf = cargar_todo(args)
meta = inf.get('metadatos', {})
nombre = meta.get('titulo_ordenanza', 'Proyecto de ordenanza')

thin = Side(style='thin', color='BFBFBF'); B = Border(left=thin, right=thin, top=thin, bottom=thin)
HFILL = PatternFill('solid', fgColor='1F3864'); HFONT = Font(bold=True, color='FFFFFF', size=10)
WRAP = Alignment(wrap_text=True, vertical='top')
hay_vig = any(a.get('similitud_vigente') is not None for a in arts)

wb = Workbook()
ws = wb.active; ws.title = 'Matriz'
hdr = ['Art.', 'Título', 'Contenido (síntesis)', 'Resaltado en el Word', 'Norma nacional de contraste',
       'Calificación', 'Observación jurídica', 'Redacción sugerida', 'Texto completo del artículo']
widths = [6, 26, 48, 11, 38, 16, 60, 50, 70]
if hay_vig:
    hdr.insert(4, 'Similitud con la vigente'); widths.insert(4, 11)
ncol = len(hdr); last_col = get_column_letter(ncol)
ccal = hdr.index('Calificación') + 1
ws['A1'] = f'MATRIZ DE ADECUACIÓN A LA NORMATIVA NACIONAL – {nombre}'
ws['A1'].font = Font(bold=True, size=12, color='1F3864')
ws['A2'] = ('Calificación: ' + ' / '.join(CAL.values()) +
            '. Las Gacetas marcadas "verificar" deben cotejarse con la fuente primaria.')
ws['A2'].font = Font(italic=True, size=9, color='595959'); ws['A2'].alignment = Alignment(wrap_text=True)
ws.merge_cells(f'A1:{last_col}1'); ws.merge_cells(f'A2:{last_col}2'); ws.row_dimensions[2].height = 28
for i, h in enumerate(hdr, 1):
    c = ws.cell(row=4, column=i, value=h); c.fill = HFILL; c.font = HFONT; c.border = B
    c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
ws.row_dimensions[4].height = 30
r = 5
for a in arts:
    e = an[a['num']]; cal = e['cal']
    row = [a['num'], a.get('titulo', ''), sintesis(a['texto']), 'Sí' if a.get('resaltado') else '',
           e.get('norma', ''), CAL[cal], e.get('obs', ''), e.get('prop', ''), a['texto'][:32000]]
    if hay_vig:
        s = a.get('similitud_vigente')
        row.insert(4, s if s is not None else 'Nuevo')
    for i, v in enumerate(row, 1):
        c = ws.cell(row=r, column=i, value=v); c.alignment = WRAP; c.border = B; c.font = Font(size=9)
    if hay_vig and isinstance(row[4], float):
        ws.cell(row=r, column=5).number_format = '0%'
    cc = ws.cell(row=r, column=ccal)
    cc.fill = PatternFill('solid', fgColor=COL[cal]); cc.font = Font(size=9, bold=True, color=FCOL[cal])
    cc.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center')
    ws.cell(row=r, column=1).alignment = Alignment(vertical='top', horizontal='center')
    if a.get('resaltado'):
        ws.cell(row=r, column=4).fill = PatternFill('solid', fgColor='FFFF00')
    longest = max(len(row[2]) / 48, len(e.get('obs', '')) / 60, len(e.get('prop', '')) / 50,
                  len(e.get('norma', '')) / 38)
    ws.row_dimensions[r].height = min(409, max(45, 12.5 * (longest + 1)))
    r += 1
last_row = r - 1
ws.freeze_panes = 'C5'; ws.auto_filter.ref = f'A4:{last_col}{last_row}'
L = get_column_letter(ccal)
dv = DataValidation(type='list', formula1='"' + ','.join(CAL.values()) + '"', allow_blank=False)
ws.add_data_validation(dv); dv.add(f'{L}5:{L}{last_row}')
ws.sheet_view.zoomScale = 90; ws.print_title_rows = '4:4'
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True

# Resumen con fórmulas vivas
rs = wb.create_sheet('Resumen')
rs['A1'] = 'RESUMEN DE CALIFICACIONES'; rs['A1'].font = Font(bold=True, size=12, color='1F3864')
rs['A2'] = 'Se recalcula si la comisión cambia una calificación en la hoja "Matriz".'
rs['A2'].font = Font(italic=True, size=9, color='595959')
for j, h in enumerate(['Calificación', 'N° de artículos', '% del total'], 1):
    c = rs.cell(row=4, column=j, value=h); c.fill = HFILL; c.font = HFONT; c.border = B
rng = f'Matriz!${L}$5:${L}${last_row}'
for i, (k, v) in enumerate(CAL.items(), 5):
    rs.cell(row=i, column=1, value=v).fill = PatternFill('solid', fgColor=COL[k])
    rs.cell(row=i, column=2, value=f'=COUNTIF({rng},A{i})')
    rs.cell(row=i, column=3, value=f'=IF($B$10=0,0,B{i}/$B$10)').number_format = '0.0%'
    for j in range(1, 4): rs.cell(row=i, column=j).border = B
rs.cell(row=10, column=1, value='Total').font = Font(bold=True)
rs.cell(row=10, column=2, value='=SUM(B5:B9)').font = Font(bold=True)
rs.cell(row=10, column=3, value='=SUM(C5:C9)').number_format = '0.0%'
rs.column_dimensions['A'].width = 30; rs.column_dimensions['B'].width = 16; rs.column_dimensions['C'].width = 12
for j, h in enumerate(['Título', 'Arts.', 'Requiere ajuste', 'Contrario a ley', 'Prioridad (R+C)'], 5):
    c = rs.cell(row=4, column=j, value=h); c.fill = HFILL; c.font = HFONT; c.border = B
    c.alignment = Alignment(wrap_text=True)
titulos = []
for a in arts:
    if a.get('titulo', '') not in titulos: titulos.append(a.get('titulo', ''))
trng = f'Matriz!$B$5:$B${last_row}'
for i, t in enumerate(titulos, 5):
    rs.cell(row=i, column=5, value=t or '(sin título)')
    crit = 'E%d' % i if t else '""'
    rs.cell(row=i, column=6, value=f'=COUNTIF({trng},{crit})')
    rs.cell(row=i, column=7, value=f'=COUNTIFS({trng},{crit},{rng},"Requiere ajuste")')
    rs.cell(row=i, column=8, value=f'=COUNTIFS({trng},{crit},{rng},"Contrario a ley nacional")')
    rs.cell(row=i, column=9, value=f'=G{i}+H{i}')
    for j in range(5, 10):
        rs.cell(row=i, column=j).border = B; rs.cell(row=i, column=j).alignment = WRAP
rs.column_dimensions['E'].width = 60
for col in 'FGHI': rs.column_dimensions[col].width = 13

# Marco normativo
mn = wb.create_sheet('Marco normativo')
mn['A1'] = 'MARCO NORMATIVO NACIONAL DE CONTRASTE'; mn['A1'].font = Font(bold=True, size=12, color='1F3864')
for j, h in enumerate(['Materia', 'Instrumento', 'Gaceta Oficial', 'Fuente de verificación', 'Observación'], 1):
    c = mn.cell(row=3, column=j, value=h); c.fill = HFILL; c.font = HFONT; c.border = B
for i, m in enumerate(marco, 4):
    for j, k in enumerate(['materia', 'instrumento', 'gaceta', 'fuente', 'observacion'], 1):
        c = mn.cell(row=i, column=j, value=m.get(k, '')); c.alignment = WRAP; c.border = B; c.font = Font(size=9)
for col, w in zip('ABCDE', [26, 58, 26, 22, 55]): mn.column_dimensions[col].width = w
mn.freeze_panes = 'A4'

# Leyenda
lg = wb.create_sheet('Leyenda')
lg['A1'] = 'ESCALA DE CALIFICACIÓN'; lg['A1'].font = Font(bold=True, size=12, color='1F3864')
for i, (k, v) in enumerate(CAL.items(), 3):
    c = lg.cell(row=i, column=1, value=v); c.fill = PatternFill('solid', fgColor=COL[k]); c.font = Font(bold=True, color=FCOL[k])
    lg.cell(row=i, column=2, value=DEF[k]).alignment = WRAP
lg.column_dimensions['A'].width = 28; lg.column_dimensions['B'].width = 100
if meta.get('texto_examinado'):
    lg['A10'] = 'Texto examinado: ' + meta['texto_examinado']
    lg['A10'].alignment = WRAP; lg.merge_cells('A10:B12'); lg.row_dimensions[10].height = 45

wb.save(args.salida)
print(f'Matriz guardada: {args.salida} ({len(arts)} artículos)')

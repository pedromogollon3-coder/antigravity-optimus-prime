# -*- coding: utf-8 -*-
"""Libro de formulacion del Instructivo 21 (ONAPRE, edicion 2027) armado solo con el PDF oficial.
Captura unica: celdas azules; todo lo demas son formulas. Uso:
  python -I build_i21.py <cuenta2127.json> <catalogo_partidas.json> <salida_ejemplo.xlsx> <salida_blanco.xlsx>"""
import sys, json, re
from copy import copy
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
import os
sys.path.insert(0, os.path.expanduser('~/.claude/skills/excel-desde-instructivo-onapre/scripts'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conversion_oficial as CO

J2127, JCLA, OUT_EJ, OUT_BL = sys.argv[1:5]
CUENTA = json.load(open(J2127, encoding='utf-8'))
CLAS = json.load(open(JCLA, encoding='utf-8'))      # clasificador oficial 2025 (recursos y egresos)
EGR = [x for x in CLAS if x[0].startswith('4') and x[0] != '4.00.00.00.00']
RAM = [x for x in CLAS if x[0].startswith('3') and x[0] != '3.00.00.00.00']
CATNOM = dict(EGR)

# ------------------------------------------------------------------ estilos
AZUL = PatternFill('solid', fgColor='BDD7EE')
CAB = PatternFill('solid', fgColor='1F4E78')
BANDA = PatternFill('solid', fgColor='D9E1F2')
GRIS = PatternFill('solid', fgColor='F2F2F2')
NEGRO = PatternFill('solid', fgColor='595959')
VERDE = PatternFill('solid', fgColor='E2EFDA')
F_CAB = Font(bold=True, color='FFFFFF', size=9)
F_TIT = Font(bold=True, size=12, color='1F4E78')
F_B = Font(bold=True, size=9)
F_N = Font(size=9)
F_CAP = Font(size=9, color='1F3864')
F_NOTA = Font(italic=True, size=8, color='595959')
th = Side(style='thin', color='A6A6A6')
BOX = Border(left=th, right=th, top=th, bottom=th)
WRAP = Alignment(wrap_text=True, vertical='center')
TOP = Alignment(wrap_text=True, vertical='top')
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
NUM = '#,##0.00;[Red]-#,##0.00;"-"'
NUMT = '#,##0.00;-#,##0.00;"-"'
PCT = '0.00%;[Red]-0.00%;"-"'
INT = '#,##0;[Red]-#,##0;"-"'
TXT = '@'

DS = "'DISTRIBUCION'"
CT = "'CATALOGO'"
RM = "'RAMOS'"
I3 = "'2103'"
I2 = "'2102'"
NDIST = 400          # filas de captura en DISTRIBUCION
NCAT = len(EGR) + 40  # catalogo: clasificador completo + filas para agregar
NRAM = len(RAM) + 20
NFORM = 300           # filas de los formularios 2119-2121 (partidas con monto)
N03 = 150            # filas del indice de categorias
D0, D1 = 6, 6 + NDIST - 1
C0, C1 = 6, 6 + NCAT - 1
K0, K1 = 7, 7 + N03 - 1
FUENTES = ['Ingresos propios', 'Situado municipal', 'Situado estadal a municipal', 'FCI', 'Otras fuentes']
FCOL = dict(zip(FUENTES, 'HIJKL'))      # columnas de fuentes en DISTRIBUCION


def put(ws, ref, val, font=F_N, fill=None, fmt=None, al=None, border=True):
    if fill is CAB and fmt == NUM:
        fmt = NUMT
    c = ws[ref]
    c.value = val
    c.font = font
    if fill: c.fill = fill
    if fmt: c.number_format = fmt
    if al: c.alignment = al
    if border: c.border = BOX
    return c


def cap(ws, ref, val=None, fmt=NUM, al=None):
    return put(ws, ref, val, font=F_CAP, fill=AZUL, fmt=fmt, al=al)


def head(ws, r1, c1, r2, c2, text):
    if (r1, c1) != (r2, c2):
        ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            x = ws.cell(r, c); x.fill = CAB; x.font = F_CAB; x.alignment = CEN; x.border = BOX
    ws.cell(r1, c1).value = text


def widths(ws, d):
    for k, v in d.items():
        ws.column_dimensions[k].width = v


def encabezado(ws, titulo, ncols, landscape=True, bolivares=True):
    last = L(ncols)
    put(ws, 'A1', '="[1] ENTIDAD FEDERAL: "&ENTIDAD', font=F_B, border=False)
    put(ws, 'A2', '="     CÓDIGO PRESUPUESTARIO Y NOMBRE DEL MUNICIPIO: "&CODMUN&" - "&MUNICIPIO', font=F_B, border=False)
    put(ws, 'A3', '="[2] PERÍODO PRESUPUESTARIO: "&PERIODO', font=F_B, border=False)
    ws.merge_cells(f'A4:{last}4')
    put(ws, 'A4', titulo, font=F_TIT, al=CEN, border=False)
    ws.row_dimensions[4].height = 30
    if bolivares:
        ws.merge_cells(f'A5:{last}5')
        put(ws, 'A5', '(EN BOLÍVARES)', font=F_N, al=CEN, border=False)
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = 'landscape' if landscape else 'portrait'
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def pie(ws, row, forma, nota=None):
    put(ws, f'A{row}', f'FORMULARIO: {forma}', font=F_B, border=False)
    if nota:
        put(ws, f'A{row+1}', nota, font=F_NOTA, border=False)


def sumifs_d(col, *conds):
    s_ = f"SUMIFS('DISTRIBUCION'!${col}${D0}:${col}${D1}"
    for c, k in conds:
        s_ += f",'DISTRIBUCION'!${c}${D0}:${c}${D1},{k}"
    return s_ + ')'


def raiz(code):
    segs = code.split('.')
    while len(segs) > 2 and segs[-1] == '00':
        segs.pop()
    return '.'.join(segs)


# ------------------------------------------------------------------ datos de ejemplo
EJ_2100 = dict(entidad='MIRANDA', codmun='1520', municipio='GUAICAIPURO', periodo=2027,
               base='Gaceta Oficial Nº (indicar número y fecha de creación del municipio) - Ciudad capital: LOS TEQUES',
               domicilio='Calle (indicar), Los Teques, estado Miranda', telefono='(0212) 000.00.00', web='www.alcaldia.gob.ve',
               postal='1201', alcalde='(Nombre y apellido del Alcalde o Alcaldesa)')

SECTORES = {'01': 'DIRECCIÓN SUPERIOR DEL ESTADO', '08': 'EDUCACIÓN',
            '11': 'VIVIENDA, DESARROLLO URBANO Y SERVICIOS CONEXOS', '13': 'DESARROLLO SOCIAL Y PARTICIPACIÓN',
            '15': 'GASTOS NO CLASIFICADOS SECTORIALMENTE'}
# (sector, programa, subprograma, proyecto, actividad/obra, denominacion, unidad ejecutora)
CATEG = [
    ('01', '', '', '', '', SECTORES['01'], ''),
    ('01', '01', '', '', '', 'LEGISLACIÓN Y CONTROL MUNICIPAL', 'CONCEJO MUNICIPAL'),
    ('01', '01', '00', '00', '51', 'Sanción de ordenanzas y control político', 'CONCEJO MUNICIPAL'),
    ('01', '02', '', '', '', 'CONTROL FISCAL MUNICIPAL', 'CONTRALORÍA MUNICIPAL'),
    ('01', '02', '00', '00', '51', 'Control y fiscalización de la gestión municipal', 'CONTRALORÍA MUNICIPAL'),
    ('01', '03', '', '', '', 'DIRECCIÓN Y COORDINACIÓN DEL EJECUTIVO MUNICIPAL', 'DESPACHO DEL ALCALDE'),
    ('01', '03', '00', '00', '51', 'Dirección superior del ejecutivo municipal', 'DESPACHO DEL ALCALDE'),
    ('01', '03', '00', '00', '52', 'Administración, hacienda y finanzas', 'DIRECCIÓN DE ADMINISTRACIÓN Y FINANZAS'),
    ('08', '', '', '', '', SECTORES['08'], ''),
    ('08', '01', '', '', '', 'EDUCACIÓN MUNICIPAL', 'DIRECCIÓN DE EDUCACIÓN'),
    ('08', '01', '00', '00', '51', 'Atención educativa en planteles municipales', 'DIRECCIÓN DE EDUCACIÓN'),
    ('11', '', '', '', '', SECTORES['11'], ''),
    ('11', '01', '', '', '', 'OBRAS PÚBLICAS MUNICIPALES', 'DIRECCIÓN DE INGENIERÍA MUNICIPAL'),
    ('11', '01', '00', '00', '51', 'Dirección y supervisión de obras', 'DIRECCIÓN DE INGENIERÍA MUNICIPAL'),
    ('11', '01', '00', '01', '', 'REHABILITACIÓN DE LA VIALIDAD URBANA', 'DIRECCIÓN DE INGENIERÍA MUNICIPAL'),
    ('11', '01', '00', '01', '01', 'Asfaltado de la avenida principal', 'DIRECCIÓN DE INGENIERÍA MUNICIPAL'),
    ('11', '01', '00', '01', '02', 'Construcción de aceras y brocales', 'DIRECCIÓN DE INGENIERÍA MUNICIPAL'),
    ('11', '02', '', '', '', 'SERVICIOS PÚBLICOS MUNICIPALES', 'DIRECCIÓN DE SERVICIOS PÚBLICOS'),
    ('11', '02', '00', '00', '51', 'Aseo urbano y domiciliario', 'DIRECCIÓN DE SERVICIOS PÚBLICOS'),
    ('13', '', '', '', '', SECTORES['13'], ''),
    ('13', '01', '', '', '', 'PROTECCIÓN Y DESARROLLO SOCIAL', 'DIRECCIÓN DE DESARROLLO SOCIAL'),
    ('13', '01', '00', '00', '51', 'Atención social a personas y familias', 'DIRECCIÓN DE DESARROLLO SOCIAL'),
    ('15', '', '', '', '', SECTORES['15'], ''),
    ('15', '01', '', '', '', 'JUBILACIONES Y PENSIONES', 'DIRECCIÓN DE RECURSOS HUMANOS'),
    ('15', '01', '00', '00', '51', 'Pago a jubilados y pensionados', 'DIRECCIÓN DE RECURSOS HUMANOS'),
    ('15', '02', '', '', '', 'APORTES A ENTES DESCENTRALIZADOS', 'DIRECCIÓN DE ADMINISTRACIÓN Y FINANZAS'),
    ('15', '02', '00', '00', '51', 'Transferencias a entes adscritos', 'DIRECCIÓN DE ADMINISTRACIÓN Y FINANZAS'),
    ('15', '03', '', '', '', 'OBLIGACIONES DE EJERCICIOS ANTERIORES', 'DIRECCIÓN DE ADMINISTRACIÓN Y FINANZAS'),
    ('15', '03', '00', '00', '51', 'Pago de compromisos pendientes', 'DIRECCIÓN DE ADMINISTRACIÓN Y FINANZAS'),
]
IMDEP = 'INSTITUTO MUNICIPAL DE DEPORTES (IMDEP)'
FUNDA = 'FUNDACIÓN MUNICIPAL PARA LA CULTURA (FUNDACULTURA)'
M = 1_000_000
# (S, P, Sub, Proy, Act, partida, {fuente: monto}, receptor, observaciones)
P, SM, SE, FC, OF = FUENTES
DIST = [
    ('01', '01', '00', '00', '51', '4.01.01.29.00', {SM: 18 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.01.01.36.00', {SM: 6 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.01.01.01.00', {P: 4 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.01.03.09.00', {P: 0.6 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.01.05.01.00', {P: 1.5 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.01.06.01.00', {P: 0.7 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.02.10.05.00', {P: 0.8 * M}, '', ''),
    ('01', '01', '00', '00', '51', '4.03.18.01.00', {P: 0.128 * M}, '', ''),
    ('01', '02', '00', '00', '51', '4.01.01.35.00', {SM: 3 * M}, '', ''),
    ('01', '02', '00', '00', '51', '4.01.01.01.00', {P: 5 * M}, '', ''),
    ('01', '02', '00', '00', '51', '4.01.02.01.00', {P: 1 * M}, '', ''),
    ('01', '02', '00', '00', '51', '4.01.05.01.00', {P: 1.2 * M}, '', ''),
    ('01', '02', '00', '00', '51', '4.02.10.05.00', {P: 0.5 * M}, '', ''),
    ('01', '02', '00', '00', '51', '4.03.18.01.00', {P: 0.08 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.01.35.00', {SM: 5 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.01.36.00', {SM: 12 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.01.01.00', {P: 20 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.02.01.00', {P: 4 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.03.08.00', {P: 2 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.05.01.00', {P: 7 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.05.03.00', {P: 3 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.06.01.00', {P: 2.5 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.01.06.03.00', {P: 1.5 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.02.01.01.00', {P: 3 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.02.05.03.00', {P: 1.5 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.02.06.06.00', {P: 2 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.03.04.01.00', {P: 2.5 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.03.11.07.00', {P: 1.5 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.03.18.01.00', {P: 1 * M}, '', ''),
    ('01', '03', '00', '00', '51', '4.04.09.02.00', {P: 6 * M}, '', 'Dotación de equipos de computación'),
    ('01', '03', '00', '00', '51', '4.04.04.01.00', {SM: 15 * M}, '', 'Adquisición de vehículos para la gestión'),
    ('01', '03', '00', '00', '52', '4.01.01.01.00', {P: 15 * M}, '', ''),
    ('01', '03', '00', '00', '52', '4.01.01.10.00', {P: 4 * M}, '', ''),
    ('01', '03', '00', '00', '52', '4.01.01.18.01', {P: 3 * M}, '', ''),
    ('01', '03', '00', '00', '52', '4.01.02.03.00', {P: 0.8 * M}, '', ''),
    ('01', '03', '00', '00', '52', '4.01.05.01.00', {P: 4 * M}, '', ''),
    ('01', '03', '00', '00', '52', '4.03.18.01.00', {P: 0.4 * M}, '', ''),
    ('08', '01', '00', '00', '51', '4.01.01.01.00', {SM: 25 * M}, '', ''),
    ('08', '01', '00', '00', '51', '4.01.01.10.00', {SM: 6 * M}, '', ''),
    ('08', '01', '00', '00', '51', '4.01.03.08.00', {SM: 3 * M}, '', ''),
    ('08', '01', '00', '00', '51', '4.01.05.01.00', {SM: 6 * M}, '', ''),
    ('08', '01', '00', '00', '51', '4.02.01.01.00', {SE: 20 * M}, '', ''),
    ('08', '01', '00', '00', '51', '4.04.02.02.00', {SE: 30 * M}, '', 'Rehabilitación de planteles municipales'),
    ('11', '01', '00', '00', '51', '4.01.01.01.00', {P: 10 * M}, '', ''),
    ('11', '01', '00', '00', '51', '4.01.01.10.00', {SM: 12 * M}, '', ''),
    ('11', '01', '00', '00', '51', '4.01.05.01.00', {P: 4 * M}, '', ''),
    ('11', '01', '00', '00', '51', '4.02.06.06.00', {P: 5 * M}, '', ''),
    ('11', '01', '00', '01', '01', '4.04.02.02.00', {FC: 140 * M, SM: 70 * M}, '', 'Obra financiada con FCI'),
    ('11', '01', '00', '01', '01', '4.03.18.01.00', {FC: 22.4 * M, SM: 11.2 * M}, '', 'IVA de la obra'),
    ('11', '01', '00', '01', '02', '4.04.02.02.00', {SM: 90 * M, P: 30 * M}, '', 'Obra por administración directa'),
    ('11', '01', '00', '01', '02', '4.03.18.01.00', {SM: 14.4 * M, P: 4.8 * M}, '', 'IVA de la obra'),
    ('11', '02', '00', '00', '51', '4.01.01.10.00', {SM: 18 * M}, '', ''),
    ('11', '02', '00', '00', '51', '4.01.01.18.01', {P: 6 * M}, '', ''),
    ('11', '02', '00', '00', '51', '4.01.05.01.00', {SM: 5 * M}, '', ''),
    ('11', '02', '00', '00', '51', '4.02.06.06.00', {P: 8 * M}, '', ''),
    ('11', '02', '00', '00', '51', '4.04.04.01.00', {OF: 40 * M}, '', 'Compactadores de desechos sólidos'),
    ('13', '01', '00', '00', '51', '4.01.01.01.00', {P: 6 * M}, '', ''),
    ('13', '01', '00', '00', '51', '4.07.01.02.01', {P: 10 * M}, '', ''),
    ('15', '01', '00', '00', '51', '4.07.01.01.01', {SM: 12 * M}, '', ''),
    ('15', '01', '00', '00', '51', '4.07.01.01.02', {SM: 30 * M}, '', ''),
    ('15', '01', '00', '00', '51', '4.07.01.01.09', {SM: 3 * M}, '', ''),
    ('15', '01', '00', '00', '51', '4.07.01.01.13', {SM: 7.5 * M}, '', ''),
    ('15', '02', '00', '00', '51', '4.07.01.03.02', {P: 15 * M}, IMDEP, ''),
    ('15', '02', '00', '00', '51', '4.07.01.03.02', {P: 9 * M}, FUNDA, ''),
    ('15', '02', '00', '00', '51', '4.07.03.03.02', {SM: 45 * M}, IMDEP, 'Construcción de cancha deportiva por el ente'),
    ('15', '03', '00', '00', '51', '4.11.11.04.00', {OF: 10 * M}, '', ''),
]
EXTRA_NOM = {
    '4.01.01.29.00': 'Dietas', '4.01.01.35.00': 'Sueldo básico de los altos funcionarios y altas funcionarias del poder público y de elección popular',
    '4.01.01.37.00': 'Dietas de los altos funcionarios y altas funcionarias del poder público y de elección popular',
    '4.01.02.00.00': 'COMPENSACIONES PREVISTAS EN LAS ESCALAS DE SUELDOS Y SALARIOS',
    '4.01.02.01.00': 'Compensaciones previstas en las escalas de sueldos al personal empleado fijo a tiempo completo',
    '4.01.02.03.00': 'Compensaciones previstas en las escalas de salarios al personal obrero fijo a tiempo completo',
    '4.01.05.03.00': 'Bono vacacional a empleados', '4.04.02.01.00': 'Conservación, ampliaciones y mejoras mayores de obras en bienes del dominio público',
    '4.04.04.00.00': 'EQUIPOS DE TRANSPORTE, TRACCIÓN Y ELEVACIÓN', '4.04.04.01.00': 'Vehículos automotores terrestres',
    '4.07.01.01.00': 'TRANSFERENCIAS CORRIENTES INTERNAS AL SECTOR PRIVADO', '4.07.01.03.00': 'TRANSFERENCIAS CORRIENTES INTERNAS AL SECTOR PÚBLICO',
    '4.07.01.03.02': 'Transferencias corrientes a entes descentralizados sin fines empresariales',
    '4.07.03.00.00': 'TRANSFERENCIAS Y DONACIONES DE CAPITAL INTERNAS', '4.07.03.03.00': 'TRANSFERENCIAS DE CAPITAL INTERNAS AL SECTOR PÚBLICO',
    '4.07.03.03.02': 'Transferencias de capital a entes descentralizados sin fines empresariales',
    '4.07.01.01.13': 'Aguinaldos al personal empleado, obrero y militar jubilado', '4.11.11.00.00': 'OBLIGACIONES DE EJERCICIOS ANTERIORES',
}


def nombre_partida(code):
    n = EXTRA_NOM.get(code) or CATNOM.get(code)
    if not n:
        raise KeyError(code)
    return re.sub(r'\s+', ' ', n).strip()


def catalogo_ejemplo():
    usados = sorted({d[5] for d in DIST})
    todos = set(usados)
    for c in usados:
        segs = c.split('.')
        for k in (1, 2, 3):           # partida, generica, especifica
            pref = segs[:k + 1] + ['00'] * (4 - k)
            todos.add('.'.join(pref))
    return [(c, nombre_partida(c)) for c in sorted(todos)]


# ingresos: (codigo, denominacion, fuente, codigo economico 2127, peso dentro de la fuente, verificar)
ING = [
    ('3.01.00.00.00', 'INGRESOS ORDINARIOS', '', '', 0, ''),
    ('3.01.02.00.00', 'IMPUESTOS INDIRECTOS', '', '', 0, ''),
    ('3.01.02.05.00', 'Inmuebles urbanos', P, '1.1.1.2.1.2.05.01.0', 0.18, ''),
    ('3.01.02.07.00', 'Patente de industria y comercio', P, '1.1.1.2.1.2.05.03.0', 0.55, ''),
    ('3.01.02.08.00', 'Patente de vehículo', P, '1.1.1.2.1.2.05.04.0', 0.06, ''),
    ('3.01.02.10.00', 'Espectáculos públicos', P, '1.1.1.2.1.2.05.06.0', 0.02, ''),
    ('3.01.02.11.00', 'Apuestas lícitas', P, '1.1.1.2.1.2.05.07.0', 0.04, ''),
    ('3.01.02.12.00', 'Deudas morosas', P, '1.1.1.2.1.2.05.08.0', 0.02, ''),
    ('3.01.03.00.00', 'INGRESOS POR TASAS', '', '', 0, ''),
    ('3.01.03.48.00', 'Permisos municipales', P, '1.1.1.2.2.1.10.00.0', 0.05, ''),
    ('3.01.03.54.00', 'Aseo domiciliario', P, '1.1.1.2.2.1.16.00.0', 0.04, ''),
    ('3.01.03.99.00', 'Otros tipos de tasas', P, '1.1.1.2.2.1.99.00.0', 0.02, ''),
    ('3.01.11.00.00', 'DIVERSOS INGRESOS', '', '', 0, ''),
    ('3.01.11.08.00', 'Multas y recargos', P, '1.1.1.2.7.2.00.00.0', None, ''),
    ('3.05.00.00.00', 'TRANSFERENCIAS Y DONACIONES', '', '', 0, ''),
    ('3.05.03.00.00', 'SITUADO', '', '', 0, ''),
    ('3.05.03.01.00', 'Situado constitucional', '', '', 0, ''),
    ('3.05.03.01.02', 'Situado municipal', SM, '1.1.1.2.6.2.02.01.2', None, ''),
    ('3.05.03.02.00', 'Situado estadal a municipal', SE, '1.1.1.2.6.2.02.02.0', None, ''),
    ('3.05.08.00.00', 'FONDO DE COMPENSACIÓN INTERTERRITORIAL', '', '', 0, ''),
    ('3.05.08.02.00', 'Fondo de Compensación Interterritorial Municipal', FC, '1.1.3.0.2.2.02.07.2', None, ''),
    ('3.11.00.00.00', 'DISMINUCIÓN DE OTROS ACTIVOS FINANCIEROS', '', '', 0, ''),
    ('3.11.01.00.00', 'Disminución de disponibilidades', '', '', 0, ''),
    ('3.11.01.02.00', 'Disminución de bancos', '', '', 0, ''),
    ('3.11.01.02.01', 'Disminución de bancos públicos (saldo de caja al 31/12 del año anterior)', OF, '1.2.1.0.9.1.02.00.0', None, ''),
]

# conversion partida -> clasificador economico (de lo general a lo especifico; gana la coincidencia mas larga)
CONV, CONV_AVISOS = CO.tabla_conversion([x[0] for x in CUENTA if x[0]])
CONV_HOJAS = CO.hojas_formulario([x[0] for x in CUENTA if x[0]])
CV1 = CO.fila_final(CONV)

PARTIDAS = [('4.01', 'GASTOS DE PERSONAL'), ('4.02', 'MATERIALES, SUMINISTROS Y MERCANCÍAS'),
            ('4.03', 'SERVICIOS NO PERSONALES'), ('4.04', 'ACTIVOS REALES'), ('4.05', 'ACTIVOS FINANCIEROS'),
            ('4.06', 'GASTOS DE DEFENSA Y SEGURIDAD DEL ESTADO'), ('4.07', 'TRANSFERENCIAS Y DONACIONES'),
            ('4.08', 'OTROS GASTOS'), ('4.09', 'ASIGNACIONES NO DISTRIBUIDAS'), ('4.10', 'SERVICIO DE LA DEUDA PÚBLICA'),
            ('4.11', 'DISMINUCIÓN DE PASIVOS'), ('4.12', 'DISMINUCIÓN DEL PATRIMONIO'),
            ('4.98', 'RECTIFICACIONES AL PRESUPUESTO')]


def totales_ejemplo():
    tf = {f: 0.0 for f in FUENTES}
    for d in DIST:
        for f, v in d[6].items():
            tf[f] += v
    return tf


def montos_ingresos(tf):
    out = {}
    for f in FUENTES:
        rows = [r for r in ING if r[2] == f]
        acc = 0.0
        for r in rows:
            if r[4]:
                v = round(tf[f] * r[4], -3); out[r[0]] = v; acc += v
        rest = [r for r in rows if not r[4]]
        assert len(rest) == 1, f
        out[rest[0][0]] = round(tf[f] - acc, 2)
    return out


def suma_partidas(prefijos):
    return sum(sum(d[6].values()) for d in DIST for p in prefijos if d[5].startswith(p))


# ================================================================== construccion
def build(ex):
    wb = openpyxl.Workbook()
    gu = wb.active; gu.title = 'GUIA'
    hojas = ['2100', '2101', '2102', '2103', 'CATALOGO', 'RAMOS', 'DISTRIBUCION', '2104', '2105', '2106', '2107', '2108',
             '2109', '2110', '2111', '2112', '2115', '2119', '2120', '2121', '2124', '2126', 'CONVERSION', '2127']
    sh = {h: wb.create_sheet(h) for h in hojas}
    chk = []
    tf = totales_ejemplo()
    ming = montos_ingresos(tf)

    # -------------------------------------------------------------- 2100
    ws = sh['2100']
    ws.sheet_view.showGridLines = False
    widths(ws, {'A': 34, 'B': 38, 'C': 30, 'D': 20, 'E': 18})
    ws.merge_cells('A1:E1'); put(ws, 'A1', 'INFORMACIÓN GENERAL DEL MUNICIPIO', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:E2'); put(ws, 'A2', 'Escriba sólo en las celdas azules. Estos datos encabezan todos los formularios.', font=F_NOTA, al=CEN, border=False)
    e = EJ_2100 if ex else {k: None for k in EJ_2100}
    filas = [(4, '[1] ENTIDAD FEDERAL:', 'entidad'), (5, 'CÓDIGO PRESUPUESTARIO DEL MUNICIPIO:', 'codmun'),
             (6, 'NOMBRE DEL MUNICIPIO:', 'municipio'), (7, '[2] PERÍODO PRESUPUESTARIO (año):', 'periodo'),
             (8, '[3] BASE LEGAL (Gaceta de creación y ciudad capital):', 'base')]
    for r, lab, k in filas:
        put(ws, f'A{r}', lab, font=F_B); ws.merge_cells(f'B{r}:E{r}')
        cap(ws, f'B{r}', e[k], fmt='0' if k == 'periodo' else TXT, al=WRAP)
        for c in 'CDE': ws[f'{c}{r}'].fill = AZUL; ws[f'{c}{r}'].border = BOX
    wb.defined_names['ENTIDAD'] = DefinedName('ENTIDAD', attr_text="'2100'!$B$4")
    wb.defined_names['CODMUN'] = DefinedName('CODMUN', attr_text="'2100'!$B$5")
    wb.defined_names['MUNICIPIO'] = DefinedName('MUNICIPIO', attr_text="'2100'!$B$6")
    wb.defined_names['PERIODO'] = DefinedName('PERIODO', attr_text="'2100'!$B$7")
    r = 10
    head(ws, r, 1, r, 5, '[4] ALCALDÍA'); r += 1
    for lab, k in [('DOMICILIO LEGAL DE LA ALCALDÍA:', 'domicilio'), ('TELÉFONO (S):', 'telefono'), ('PÁGINA WEB:', 'web'),
                   ('CÓDIGO POSTAL:', 'postal'), ('[5] NOMBRES Y APELLIDOS DEL ALCALDE (SA):', 'alcalde')]:
        put(ws, f'A{r}', lab, font=F_B); ws.merge_cells(f'B{r}:E{r}'); cap(ws, f'B{r}', e[k], fmt=TXT)
        for c in 'CDE': ws[f'{c}{r}'].fill = AZUL; ws[f'{c}{r}'].border = BOX
        r += 1
    r += 1
    head(ws, r, 1, r, 5, '[6] PERSONAL DIRECTIVO DE LA ALCALDÍA Y ÓRGANOS AUXILIARES'); r += 1
    for j, t in enumerate(['DIRECCIÓN ADMINISTRATIVA', 'NOMBRES Y APELLIDOS', 'CORREO ELECTRÓNICO', 'TELÉFONO (S)']):
        head(ws, r, 1 + j, r, 1 + j, t)
    r += 1
    for d in ['Planificación y/o Presupuesto', 'Administración y/o Finanzas', 'Recursos Humanos y/o Personal',
              'Síndico (a) Procurador (a)', 'Cronista del Municipio']:
        put(ws, f'A{r}', d, font=F_B)
        for c in 'BCD': cap(ws, f'{c}{r}', None, fmt=TXT)
        r += 1
    r += 1
    for titulo, campos in [('[7] CONTRALORÍA MUNICIPAL', ['NOMBRES Y APELLIDOS DEL CONTRALOR (A):', 'DOMICILIO LEGAL:', 'TELÉFONO (S):', 'PÁGINA WEB:', 'CORREO ELECTRÓNICO:']),
                           ('[8] CONCEJO MUNICIPAL O CABILDO', ['NOMBRES Y APELLIDOS DEL PRESIDENTE (A):', 'NOMBRES Y APELLIDOS DEL SECRETARIO (A):', 'DOMICILIO LEGAL:', 'TELÉFONO (S):', 'PÁGINA WEB:', 'CORREO ELECTRÓNICO:'])]:
        head(ws, r, 1, r, 5, titulo); r += 1
        for lab in campos:
            put(ws, f'A{r}', lab, font=F_B); ws.merge_cells(f'B{r}:E{r}'); cap(ws, f'B{r}', None, fmt=TXT)
            for c in 'CDE': ws[f'{c}{r}'].fill = AZUL; ws[f'{c}{r}'].border = BOX
            r += 1
        r += 1
    head(ws, r, 1, r, 5, '[9] CONSEJO LOCAL DE PLANIFICACIÓN PÚBLICA - NOMBRES Y APELLIDOS DE LOS CONSEJEROS (AS)'); r += 1
    for k in range(8):
        ws.merge_cells(f'A{r}:E{r}'); cap(ws, f'A{r}', None, fmt=TXT)
        for c in 'BCDE': ws[f'{c}{r}'].fill = AZUL; ws[f'{c}{r}'].border = BOX
        r += 1
    pie(ws, r + 1, '2100')
    ws.page_setup.orientation = 'portrait'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    # -------------------------------------------------------------- 2101
    ws = sh['2101']
    encabezado(ws, 'POLÍTICA PRESUPUESTARIA Y FINANCIERA DEL MUNICIPIO', 8, landscape=False, bolivares=False)
    widths(ws, {c: 14 for c in 'ABCDEFGH'})
    put(ws, 'A6', '[3] DESCRIPCIÓN:', font=F_B, border=False)
    textos = {
        'Política de Financiamiento:': 'Los ingresos estimados provienen de los ingresos propios (impuestos y tasas municipales), del Situado '
        'Municipal y Estadal a Municipal, del Fondo de Compensación Interterritorial y del saldo de caja del año anterior.',
        'Política de Gastos:': 'Se prioriza la inversión en vialidad, planteles educativos y servicios públicos, manteniendo el gasto de '
        'funcionamiento en lo indispensable y cumpliendo el mínimo de inversión del artículo 231 de la LOPPM.',
        'Política de Cobertura de los Servicios a Prestar por el Municipio:': 'Los recursos se vinculan con los proyectos y metas del '
        'Plan Municipal de Desarrollo para mejorar la vialidad, el aseo urbano, la educación y la atención social.'}
    r = 7
    for t, v in textos.items():
        ws.merge_cells(f'A{r}:H{r}'); put(ws, f'A{r}', '- ' + t, font=F_B, fill=BANDA)
        r += 1
        ws.merge_cells(f'A{r}:H{r+5}')
        cap(ws, f'A{r}', v if ex else None, fmt=TXT, al=TOP)
        for rr in range(r, r + 6):
            for c in range(1, 9):
                ws.cell(rr, c).fill = AZUL; ws.cell(rr, c).border = BOX
        r += 7
    ws.merge_cells(f'A{r}:H{r}')
    put(ws, f'A{r}', 'Cifras clave (cálculo automático, para apoyar la redacción):', font=F_NOTA, border=False)
    r += 1
    ws.merge_cells(f'A{r}:H{r+2}')
    put(ws, f'A{r}', f'="Ingresos estimados: Bs. "&FIXED({I2}!$C$8,2)&". Gastos de inversión: Bs. "&FIXED(\'2109\'!$H$8,2)&'
        f'" ("&FIXED(IF({I2}!$C$8=0,0,\'2109\'!$H$8/{I2}!$C$8*100),2)&" % de los ingresos; mínimo legal 50 %)."', al=TOP)
    pie(ws, r + 4, '2101')

    # -------------------------------------------------------------- 2102 (captura de ingresos)
    ws = sh['2102']
    encabezado(ws, 'PRESUPUESTO DE INGRESOS', 9)
    head(ws, 6, 1, 7, 1, 'CÓDIGO (ramo, sub-ramo genérico, específico y sub-específico)')
    head(ws, 6, 2, 7, 2, 'DENOMINACIÓN [4]'); head(ws, 6, 3, 7, 3, 'MONTO [5]')
    head(ws, 6, 4, 6, 9, 'CAPTURA (escriba aquí; la columna C muestra el monto con sus totales)')
    for j, t in enumerate(['MONTO A REGISTRAR (sólo filas de detalle)', 'FUENTE DE FINANCIAMIENTO', 'CÓDIGO ECONÓMICO (Forma 2127)', 'TIPO', 'RAÍZ', 'DETALLE (opcional, se agrega a la denominación)']):
        head(ws, 7, 4 + j, 7, 4 + j, t)
    ws.row_dimensions[7].height = 40
    widths(ws, {'A': 16, 'B': 52, 'C': 18, 'D': 18, 'E': 24, 'F': 22, 'G': 6, 'H': 12, 'I': 34})
    put(ws, 'B8', '[6] T O T A L', font=F_CAB, fill=CAB); put(ws, 'A8', '', fill=CAB)
    put(ws, 'C8', '=SUMIFS($D$9:$D$108,$G$9:$G$108,"D")', font=F_CAB, fill=CAB, fmt=NUM)
    dvf = DataValidation(type='list', formula1='"' + ','.join(FUENTES) + '"', allow_blank=True); ws.add_data_validation(dvf)
    for k in range(100):
        r = 9 + k
        row = ING[k] if (ex and k < len(ING)) or (not ex and k < len(ING)) else None
        code = row[0] if row else None
        cap(ws, f'A{r}', code, fmt=TXT)
        put(ws, f'B{r}', f'=IF(A{r}="","",IFERROR(VLOOKUP(A{r},{RM}!$A$6:$B${5+NRAM},2,FALSE),"¡NO ESTÁ EN EL CLASIFICADOR!")&IF(I{r}<>""," ("&I{r}&")",""))', al=Alignment(vertical="center", shrink_to_fit=True))
        detalle = bool(row and row[2])
        cap(ws, f'D{r}', (ming.get(code) if ex else None) if detalle else None)
        cap(ws, f'E{r}', row[2] if detalle else None, fmt=TXT); dvf.add(f'E{r}')
        cap(ws, f'F{r}', row[3] if detalle else None, fmt=TXT)
        put(ws, f'H{r}', f'=IF(A{r}="","",IF(RIGHT(A{r},9)=".00.00.00",LEFT(A{r},4),IF(RIGHT(A{r},6)=".00.00",LEFT(A{r},7),IF(RIGHT(A{r},3)=".00",LEFT(A{r},10),A{r}))))', font=F_NOTA)
        put(ws, f'G{r}', f'=IF(A{r}="","",IF(COUNTIF($A$9:$A$108,H{r}&".*")-IF(A{r}=H{r},0,1)>0,"T","D"))', font=F_NOTA, al=CEN)
        put(ws, f'C{r}', f'=IF(A{r}="","",IF(G{r}="T",SUMIFS($D$9:$D$108,$G$9:$G$108,"D",$A$9:$A$108,H{r}&".*"),D{r}))', fmt=NUM)
        cap(ws, f'I{r}', None, fmt=TXT)
    ws.conditional_formatting.add('A9:C108', FormulaRule(formula=['$G9="T"'], fill=BANDA, font=Font(bold=True, size=9)))
    pie(ws, 110, '2102', 'Nota: este formulario requiere que se vea reflejado el monto otorgado por Ley del Fondo de Compensación Interterritorial (FCI). '
        'Imprima sólo las columnas A a C.')
    ws.print_area = 'A1:C108'
    ws.freeze_panes = 'A9'
    chk.append(('2102: no hay montos escritos en filas de total (las filas de total se calculan solas)',
                f'=SUMPRODUCT(({I2}!$G$9:$G$108="T")*({I2}!$D$9:$D$108<>0))', 'n'))
    chk.append(('2102: todos los códigos de ingreso existen en el Clasificador Presupuestario 2025 (hoja RAMOS)',
                f'=SUMPRODUCT(({I2}!$A$9:$A$108<>"")*(COUNTIF({RM}!$A$6:$A${5+NRAM},{I2}!$A$9:$A$108)=0))', 'n'))
    chk.append(('2102: todas las filas de detalle tienen fuente de financiamiento',
                f'=SUMPRODUCT(({I2}!$G$9:$G$108="D")*({I2}!$E$9:$E$108=""))', 'n'))

    # -------------------------------------------------------------- 2103 (indice de categorias)
    ws = sh['2103']
    encabezado(ws, 'ÍNDICE DE CATEGORÍAS PROGRAMÁTICAS', 7, bolivares=False)
    for j, t in enumerate(['SECTOR [3]', 'PROGRAMA [4]', 'SUB PROGRAMA [5]', 'PROYECTO [6]', 'ACTIVIDAD U OBRA [7]', 'DENOMINACIÓN [8]', 'UNIDAD EJECUTORA [9]']):
        head(ws, 6, 1 + j, 6, 1 + j, t)
    for j, t in enumerate(['NIVEL', 'CLAVE', 'Nº SECTOR', 'Nº 2104', 'Nº 2120', 'Nº 2121']):
        head(ws, 6, 9 + j, 6, 9 + j, t)
    widths(ws, {'A': 9, 'B': 10, 'C': 10, 'D': 10, 'E': 10, 'F': 50, 'G': 38, 'I': 7, 'J': 16, 'K': 8, 'L': 8, 'M': 8, 'N': 8})
    ws.row_dimensions[6].height = 30
    for k in range(N03):
        r = K0 + k
        row = CATEG[k] if (ex and k < len(CATEG)) else None
        vals = list(row) if row else [None] * 7
        for j in range(7):
            cap(ws, f'{L(1+j)}{r}', vals[j] or None, fmt=TXT, al=WRAP if j >= 5 else CEN)
        put(ws, f'I{r}', f'=IF(A{r}="","",IF(B{r}="","S",IF(E{r}<>"","A",IF(AND(D{r}<>"",D{r}<>"00"),"Y","P"))))', font=F_NOTA, al=CEN)
        put(ws, f'J{r}', f'=IF(A{r}="","",A{r}&"|"&B{r}&"|"&C{r}&"|"&D{r}&"|"&E{r})', font=F_NOTA)
        prev = r - 1
        put(ws, f'K{r}', f'=IF(I{r}="S",MAX(K${K0-1}:K{prev})+1,"")', font=F_NOTA, al=CEN)
        put(ws, f'L{r}', f'=IF(OR(I{r}="S",I{r}="P"),MAX(L${K0-1}:L{prev})+1,"")', font=F_NOTA, al=CEN)
        put(ws, f'M{r}', f"=IF(AND(I{r}=\"P\",A{r}='2120'!$C$7),MAX(M${K0-1}:M{prev})+1,\"\")", font=F_NOTA, al=CEN)
        put(ws, f'N{r}', f"=IF(AND(I{r}=\"A\",A{r}='2121'!$C$7,B{r}='2121'!$C$8,D{r}='2121'!$C$9),MAX(N${K0-1}:N{prev})+1,\"\")", font=F_NOTA, al=CEN)
    ws.conditional_formatting.add(f'A{K0}:G{K1}', FormulaRule(formula=[f'OR($I{K0}="S",$I{K0}="P")'], font=Font(bold=True, size=9)))
    put(ws, f'A{K1+2}', 'Una fila por categoría: el sector solo (deje programa en blanco), cada programa (deje actividad en blanco), cada proyecto '
        'y cada actividad (51 en adelante) u obra (01 a 49 dentro del proyecto). Las columnas I a N son de cálculo.', font=F_NOTA, border=False)
    pie(ws, K1 + 4, '2103')
    ws.print_area = f'A1:G{K1}'
    ws.freeze_panes = 'A7'

    # -------------------------------------------------------------- CATALOGO (clasificador oficial completo de egresos)
    ws = sh['CATALOGO']
    ws.sheet_view.showGridLines = False
    ws.merge_cells('A1:I1'); put(ws, 'A1', 'CATÁLOGO DE PARTIDAS DE EGRESOS - CLASIFICADOR PRESUPUESTARIO ONAPRE 2025', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:I3')
    put(ws, 'A2', 'Contiene todas las partidas del Clasificador Presupuestario de Recursos y Egresos 2025. No hace falta escribir aquí: '
        'basta con usar el código en DISTRIBUCION. Al final hay filas azules por si se necesita una partida nueva. '
        'Los formularios 2119, 2120 y 2121 muestran solamente las partidas que tienen monto (columnas G a I).', font=F_NOTA, al=WRAP, border=False)
    for j, t in enumerate(['CÓDIGO', 'DENOMINACIÓN', 'TIPO', 'CRITERIO', 'RAÍZ', 'MONTO EN DISTRIBUCION', 'Nº 2119', 'Nº 2120', 'Nº 2121']):
        head(ws, 5, 1 + j, 5, 1 + j, t)
    widths(ws, {'A': 16, 'B': 80, 'C': 6, 'D': 16, 'E': 14, 'F': 17, 'G': 8, 'H': 8, 'I': 8})
    for k in range(NCAT):
        r = C0 + k
        if k < len(EGR):
            put(ws, f'A{r}', EGR[k][0], fmt=TXT); put(ws, f'B{r}', EGR[k][1])
        else:
            cap(ws, f'A{r}', None, fmt=TXT); cap(ws, f'B{r}', None, fmt=TXT)
        put(ws, f'E{r}', f'=IF(A{r}="","",IF(RIGHT(A{r},9)=".00.00.00",LEFT(A{r},4),IF(RIGHT(A{r},6)=".00.00",LEFT(A{r},7),IF(RIGHT(A{r},3)=".00",LEFT(A{r},10),A{r}))))', font=F_NOTA)
        put(ws, f'C{r}', f'=IF(A{r}="","",IF(COUNTIF($A${C0}:$A${C1},E{r}&".*")-IF(A{r}=E{r},0,1)>0,"T","D"))', font=F_NOTA, al=CEN)
        put(ws, f'D{r}', f'=IF(A{r}="","",IF(C{r}="T",E{r}&".*",A{r}))', font=F_NOTA)
        put(ws, f'F{r}', f'=IF(A{r}="",0,{sumifs_d("M", ("F", f"D{r}"))})', fmt=NUM)
        put(ws, f'G{r}', f'=IF(F{r}<>0,MAX(G$5:G{r-1})+1,"")', font=F_NOTA, al=CEN)
        put(ws, f'H{r}', f"=IF(AND(F{r}<>0,{sumifs_d('M', ('F', f'D{r}'), ('A', chr(39)+'2120'+chr(39)+'!$C$7'))}<>0),MAX(H$5:H{r-1})+1,\"\")", font=F_NOTA, al=CEN)
        put(ws, f'I{r}', f"=IF(AND(F{r}<>0,{sumifs_d('M', ('F', f'D{r}'), ('A', chr(39)+'2121'+chr(39)+'!$C$7'), ('B', chr(39)+'2121'+chr(39)+'!$C$8'), ('D', chr(39)+'2121'+chr(39)+'!$C$9'))}<>0),MAX(I$5:I{r-1})+1,\"\")", font=F_NOTA, al=CEN)
    ws.conditional_formatting.add(f'A{C0}:B{C1}', FormulaRule(formula=[f'$C{C0}="T"'], font=Font(bold=True, size=9)))
    ws.conditional_formatting.add(f'A{C0}:F{C1}', FormulaRule(formula=[f'$F{C0}<>0'], fill=VERDE))
    ws.freeze_panes = 'C6'
    ws.auto_filter.ref = f'A5:I{C1}'

    # -------------------------------------------------------------- RAMOS (clasificador oficial de recursos)
    ws = sh['RAMOS']
    ws.sheet_view.showGridLines = False
    ws.merge_cells('A1:C1'); put(ws, 'A1', 'RAMOS DE INGRESO - CLASIFICADOR PRESUPUESTARIO ONAPRE 2025', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:C3')
    put(ws, 'A2', 'Todos los ramos de recursos del clasificador. En la Forma 2102 basta con escribir el código: la denominación sale de aquí. '
        'Al final hay filas azules por si se necesita un ramo nuevo.', font=F_NOTA, al=WRAP, border=False)
    for j, t in enumerate(['CÓDIGO', 'DENOMINACIÓN', 'USADO EN 2102']): head(ws, 5, 1 + j, 5, 1 + j, t)
    widths(ws, {'A': 16, 'B': 90, 'C': 10})
    for k in range(NRAM):
        r = 6 + k
        if k < len(RAM):
            put(ws, f'A{r}', RAM[k][0], fmt=TXT); put(ws, f'B{r}', RAM[k][1])
        else:
            cap(ws, f'A{r}', None, fmt=TXT); cap(ws, f'B{r}', None, fmt=TXT)
        put(ws, f'C{r}', f'=IF(A{r}="","",IF(COUNTIF({I2}!$A$9:$A$108,A{r})>0,"SÍ",""))', font=F_NOTA, al=CEN)
    ws.conditional_formatting.add(f'A6:C{5+NRAM}', FormulaRule(formula=['$C6="SÍ"'], fill=VERDE))
    ws.freeze_panes = 'A6'; ws.auto_filter.ref = f'A5:C{5+NRAM}'

    # -------------------------------------------------------------- DISTRIBUCION (captura del gasto)
    ws = sh['DISTRIBUCION']
    ws.sheet_view.showGridLines = False
    ws.merge_cells('A1:P1'); put(ws, 'A1', 'DISTRIBUCIÓN DEL GASTO: UNA FILA POR CATEGORÍA, PARTIDA Y FUENTE (CAPTURA ÚNICA DEL GASTO)', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:P3')
    put(ws, 'A2', 'Cada fila es un crédito: categoría (sector, programa, sub-programa, proyecto, actividad u obra, tal como están en 2103), '
        'partida (del CATÁLOGO) y monto por fuente. Receptor: nombre del ente u organismo cuando la partida es una transferencia (alimenta 2110, 2124 y 2126). '
        'Inversión: deje en blanco para el criterio automático (4.04, proyectos, 4.05.01 y 4.07.03) o escriba S / N para forzarlo.', font=F_NOTA, al=WRAP, border=False)
    ws.row_dimensions[2].height = 22; ws.row_dimensions[3].height = 22
    hdr = ['SECTOR', 'PROGRAMA', 'SUB-PROG.', 'PROYECTO', 'ACTIV. U OBRA', 'PARTIDA', 'DENOMINACIÓN (del catálogo)'] + \
          [f.upper() for f in FUENTES] + ['TOTAL', 'RECEPTOR (ente u organismo)', 'INVERSIÓN (S/N)', 'OBSERVACIONES (2109)',
                                          'CLAVE', '¿INVERSIÓN?', 'Nº 2109', '¿TRANSF.?', 'Nº 2110', 'CÓDIGO ECONÓMICO', 'TIPO DE GASTO']
    for j, t in enumerate(hdr):
        head(ws, 5, 1 + j, 5, 1 + j, t)
    ws.row_dimensions[5].height = 40
    widths(ws, {'A': 7, 'B': 8, 'C': 7, 'D': 8, 'E': 7, 'F': 14, 'G': 40, 'H': 15, 'I': 15, 'J': 15, 'K': 15, 'L': 15, 'M': 16,
                'N': 34, 'O': 9, 'P': 30, 'Q': 14, 'R': 8, 'S': 7, 'T': 7, 'U': 7, 'V': 18, 'W': 11})
    CV = "'CONVERSION'"
    for k in range(NDIST):
        r = D0 + k
        d = DIST[k] if (ex and k < len(DIST)) else None
        for j in range(5):
            cap(ws, f'{L(1+j)}{r}', d[j] if d else None, fmt=TXT, al=CEN)
        cap(ws, f'F{r}', d[5] if d else None, fmt=TXT)
        put(ws, f'G{r}', f'=IF(F{r}="","",IFERROR(VLOOKUP(F{r},{CT}!$A${C0}:$B${C1},2,FALSE),"¡NO ESTÁ EN EL CATÁLOGO!"))', al=Alignment(wrap_text=False))
        for f in FUENTES:
            cap(ws, f'{FCOL[f]}{r}', (d[6].get(f) if d else None))
        put(ws, f'M{r}', f'=SUM(H{r}:L{r})', fmt=NUM, font=F_B)
        cap(ws, f'N{r}', (d[7] or None) if d else None, fmt=TXT)
        cap(ws, f'O{r}', None, fmt=TXT, al=CEN)
        cap(ws, f'P{r}', (d[8] or None) if d else None, fmt=TXT)
        put(ws, f'Q{r}', f'=IF(F{r}="","",A{r}&"|"&B{r}&"|"&C{r}&"|"&D{r}&"|"&E{r})', font=F_NOTA)
        put(ws, f'R{r}', f'=IF(F{r}="",0,IF(O{r}="N",0,IF(O{r}="S",1,IF(OR(LEFT(F{r},4)="4.04",AND(D{r}<>"",D{r}<>"00"),LEFT(F{r},7)="4.07.03",LEFT(F{r},7)="4.05.01"),1,0))))', font=F_NOTA, al=CEN)
        put(ws, f'S{r}', f'=IF(AND(R{r}=1,M{r}<>0),MAX(S$5:S{r-1})+1,"")', font=F_NOTA, al=CEN)
        put(ws, f'T{r}', f'=IF(AND(LEFT(F{r},4)="4.07",N{r}<>""),1,0)', font=F_NOTA, al=CEN)
        put(ws, f'U{r}', f'=IF(AND(T{r}=1,M{r}<>0),MAX(U$5:U{r-1})+1,"")', font=F_NOTA, al=CEN)
        put(ws, f'V{r}', CO.formula_cuenta(f'F{r}', f'R{r}=1', CV, 6, CV1), font=F_NOTA)
        put(ws, f'W{r}', f'=IF(F{r}="","",IF(OR(LEFT(F{r},7)="4.07.03",LEFT(F{r},7)="4.07.04"),"CAPITAL","CORRIENTE"))', font=F_NOTA)
    rt = D1 + 1
    put(ws, f'G{rt}', 'TOTALES', font=F_CAB, fill=CAB)
    for c in 'HIJKLM':
        put(ws, f'{c}{rt}', f'=SUM({c}{D0}:{c}{D1})', font=F_CAB, fill=CAB, fmt=NUM)
    ws.freeze_panes = 'H6'
    DTOT = f'{DS}!$M${rt}'
    dv_sn = DataValidation(type='list', formula1='"S,N"', allow_blank=True); ws.add_data_validation(dv_sn); dv_sn.add(f'O{D0}:O{D1}')
    chk.append(('DISTRIBUCIÓN: filas con partida que no existe en el clasificador (CATÁLOGO)',
                f'=SUMPRODUCT(({DS}!$F${D0}:$F${D1}<>"")*(COUNTIF({CT}!$A${C0}:$A${C1},{DS}!$F${D0}:$F${D1})=0))', 'n'))
    chk.append(('DISTRIBUCIÓN: filas cuya categoría (sector/programa/proyecto/actividad) no está en el índice 2103',
                f'=SUMPRODUCT(({DS}!$F${D0}:$F${D1}<>"")*(COUNTIF({I3}!$J${K0}:$J${K1},{DS}!$Q${D0}:$Q${D1})=0))', 'n'))
    chk.append(('DISTRIBUCIÓN: filas cuya partida no tiene código económico en la hoja CONVERSION',
                f'=COUNTIF({DS}!$V${D0}:$V${D1},"SIN CONVERSIÓN")', 'n'))

    def SD(col, *conds):
        """SUMIFS sobre DISTRIBUCION. conds: pares (columna, criterio-formula)."""
        s = f'SUMIFS({DS}!${col}${D0}:${col}${D1}'
        for c, k in conds:
            s += f',{DS}!${c}${D0}:${c}${D1},{k}'
        return s + ')'

    # -------------------------------------------------------------- equilibrio por fuente
    for f in FUENTES:
        pass
    chk.insert(0, ('Equilibrio: total de ingresos (2102) = total de gastos (DISTRIBUCIÓN)', f'={I2}!$C$8-{DTOT}', 'd'))
    chk.insert(1, ('Equilibrio por fuente: cada fuente de ingresos (2102) financia exactamente los gastos de esa fuente',
                   '=' + '+'.join(f'ABS(SUMIFS({I2}!$D$9:$D$108,{I2}!$E$9:$E$108,"{f}",{I2}!$G$9:$G$108,"D")-{DS}!${FCOL[f]}${rt})' for f in FUENTES), 'd'))

    # -------------------------------------------------------------- 2104
    ws = sh['2104']
    encabezado(ws, 'RESUMEN DE LOS CRÉDITOS PRESUPUESTARIOS A NIVEL DE SECTORES Y PROGRAMAS Y FUENTES DE FINANCIAMIENTO', 10)
    head(ws, 6, 1, 8, 1, 'SECTOR [3]'); head(ws, 6, 2, 8, 2, 'PROGRAMA [4]'); head(ws, 6, 3, 8, 3, 'D E N O M I N A C I Ó N [5]')
    head(ws, 6, 4, 6, 9, 'ASIGNACIÓN PRESUPUESTARIA')
    head(ws, 7, 4, 8, 4, 'INGRESOS PROPIOS [6]'); head(ws, 7, 5, 7, 6, 'APORTE LEGAL - SITUADO [7]')
    head(ws, 8, 5, 8, 5, 'MUNICIPAL'); head(ws, 8, 6, 8, 6, 'ESTADAL A MUNICIPAL')
    head(ws, 7, 7, 8, 7, 'FCI [8]'); head(ws, 7, 8, 8, 8, 'OTRAS FUENTES DE FINANCIAMIENTO [9]'); head(ws, 7, 9, 8, 9, 'TOTAL [10]')
    widths(ws, {'A': 9, 'B': 10, 'C': 50, 'D': 16, 'E': 16, 'F': 16, 'G': 16, 'H': 16, 'I': 17, 'J': 5})
    ws.row_dimensions[8].height = 30
    NR = 60
    for k in range(NR):
        r = 9 + k
        m = f'MATCH({k+1},{I3}!$L${K0}:$L${K1},0)'
        put(ws, f'J{r}', f'=IFERROR({m},"")', font=F_NOTA)
        put(ws, f'A{r}', f'=IF(J{r}="","",INDEX({I3}!$A${K0}:$A${K1},J{r})&"")', al=CEN, fmt=TXT)
        put(ws, f'B{r}', f'=IF(J{r}="","",INDEX({I3}!$B${K0}:$B${K1},J{r})&"")', al=CEN, fmt=TXT)
        put(ws, f'C{r}', f'=IF(J{r}="","",INDEX({I3}!$F${K0}:$F${K1},J{r})&"")', al=Alignment(wrap_text=True, indent=0))
        for c, f in zip('DEFGH', FUENTES):
            put(ws, f'{c}{r}', f'=IF(J{r}="","",IF(B{r}="",{SD(FCOL[f], ("A", f"A{r}"))},{SD(FCOL[f], ("A", f"A{r}"), ("B", f"B{r}"))}))', fmt=NUM)
        put(ws, f'I{r}', f'=IF(J{r}="","",SUM(D{r}:H{r}))', fmt=NUM, font=F_B)
    ws.conditional_formatting.add(f'A9:I{8+NR}', FormulaRule(formula=['AND($A9<>"",$B9="")'], fill=BANDA, font=Font(bold=True, size=9)))
    rt4 = 9 + NR
    put(ws, f'C{rt4}', '[11] TOTALES', font=F_CAB, fill=CAB); put(ws, f'A{rt4}', '', fill=CAB); put(ws, f'B{rt4}', '', fill=CAB)
    for c in 'DEFGHI':
        put(ws, f'{c}{rt4}', f'=SUMIFS({c}9:{c}{rt4-1},$B9:$B{rt4-1},"")', font=F_CAB, fill=CAB, fmt=NUM)
    ws.column_dimensions['J'].hidden = True
    pie(ws, rt4 + 2, '2104')
    chk.append(('2104: total de sectores = total de gastos', f"='2104'!$I${rt4}-{DTOT}", 'd'))
    chk.append(('2119: la cantidad de partidas con monto cabe en el formulario', f"=MAX(0,MAX({CT}!$G${C0}:$G${C1})-{NFORM})", 'n'))

    # -------------------------------------------------------------- 2105
    ws = sh['2105']
    encabezado(ws, 'RESUMEN DE LOS CRÉDITOS PRESUPUESTARIOS A NIVEL DE PARTIDAS Y FUENTES DE FINANCIAMIENTO', 8)
    head(ws, 6, 1, 8, 1, 'PARTIDA [3]'); head(ws, 6, 2, 8, 2, 'DENOMINACIÓN [4]'); head(ws, 6, 3, 6, 8, 'ASIGNACIÓN PRESUPUESTARIA')
    head(ws, 7, 3, 8, 3, 'INGRESOS PROPIOS [5]'); head(ws, 7, 4, 7, 5, 'APORTE LEGAL - SITUADO [6]')
    head(ws, 8, 4, 8, 4, 'MUNICIPAL'); head(ws, 8, 5, 8, 5, 'ESTADAL A MUNICIPAL')
    head(ws, 7, 6, 8, 6, 'FCI [7]'); head(ws, 7, 7, 8, 7, 'OTRAS FUENTES DE FINANCIAMIENTO [8]'); head(ws, 7, 8, 8, 8, 'TOTAL [9]')
    widths(ws, {'A': 9, 'B': 46, 'C': 16, 'D': 16, 'E': 16, 'F': 16, 'G': 16, 'H': 17})
    ws.row_dimensions[8].height = 30
    for k, (p, nm) in enumerate(PARTIDAS):
        r = 9 + k
        put(ws, f'A{r}', p, fmt=TXT, al=CEN); put(ws, f'B{r}', nm)
        for c, f in zip('CDEFG', FUENTES):
            put(ws, f'{c}{r}', '=' + SD(FCOL[f], ('F', f'"{p}.*"')), fmt=NUM)
        put(ws, f'H{r}', f'=SUM(C{r}:G{r})', fmt=NUM, font=F_B)
    rt5 = 9 + len(PARTIDAS)
    put(ws, f'B{rt5}', '[10] TOTALES', font=F_CAB, fill=CAB); put(ws, f'A{rt5}', '', fill=CAB)
    for c in 'CDEFGH':
        put(ws, f'{c}{rt5}', f'=SUM({c}9:{c}{rt5-1})', font=F_CAB, fill=CAB, fmt=NUM)
    pie(ws, rt5 + 2, '2105')
    chk.append(('2105: total por partidas = total de gastos (todas las partidas usadas están entre 4.01 y 4.98)', f"='2105'!$H${rt5}-{DTOT}", 'd'))

    # -------------------------------------------------------------- 2106
    ws = sh['2106']
    NS = 15
    encabezado(ws, 'RESUMEN DE LOS CRÉDITOS PRESUPUESTARIOS POR PARTIDAS A NIVEL DE SECTORES', 3 + NS)
    head(ws, 6, 1, 7, 1, 'PARTIDA [3]'); head(ws, 6, 2, 7, 2, 'DENOMINACIÓN [4]')
    head(ws, 6, 3, 6, 2 + NS, 'S E C T O R E S [5]'); head(ws, 6, 3 + NS, 7, 3 + NS, 'TOTAL [6]')
    widths(ws, {'A': 8, 'B': 40})
    for j in range(NS):
        col = L(3 + j); ws.column_dimensions[col].width = 13
        m = f'MATCH({j+1},{I3}!$K${K0}:$K${K1},0)'
        put(ws, f'{col}7', f'=IFERROR(INDEX({I3}!$A${K0}:$A${K1},{m}),"")', font=F_CAB, fill=CAB, al=CEN, fmt=TXT)
    ws.column_dimensions[L(3 + NS)].width = 16
    for k, (p, nm) in enumerate(PARTIDAS):
        r = 8 + k
        put(ws, f'A{r}', p, fmt=TXT, al=CEN); put(ws, f'B{r}', nm)
        for j in range(NS):
            col = L(3 + j)
            put(ws, f'{col}{r}', f'=IF({col}$7="","",{SD("M", ("F", f"\"{p}.*\""), ("A", f"{col}$7"))})', fmt=NUM)
        put(ws, f'{L(3+NS)}{r}', f'=SUM(C{r}:{L(2+NS)}{r})', fmt=NUM, font=F_B)
    rt6 = 8 + len(PARTIDAS)
    put(ws, f'B{rt6}', '[7] TOTALES', font=F_CAB, fill=CAB); put(ws, f'A{rt6}', '', fill=CAB)
    for j in range(NS + 1):
        col = L(3 + j)
        put(ws, f'{col}{rt6}', f'=SUM({col}8:{col}{rt6-1})', font=F_CAB, fill=CAB, fmt=NUM)
    pie(ws, rt6 + 2, '2106', 'Los sectores salen del índice 2103 (hasta 15).')
    chk.append(('2106: total por sectores = total de gastos', f"='2106'!${L(3+NS)}${rt6}-{DTOT}", 'd'))

    # -------------------------------------------------------------- 2107
    ws = sh['2107']
    encabezado(ws, 'RECURSOS HUMANOS / TALENTO HUMANO POR TIPO DE CARGO Y GÉNERO (*)', 28)
    head(ws, 6, 1, 9, 1, 'TIPO DE CARGO [3]')
    bloques = [('AÑO REAL', 2, ['[4]', '[5]', '[6]', '[7]', '[8]', '[9]', '[10]']),
               ('AÑO ÚLTIMO ESTIMADO', 11, ['[11]', '[12]', '[13]', '[14]', '[15]', '[16]', '[17]']),
               ('AÑO PRESUPUESTADO', 20, ['[18]', '[19]', '[20]', '[21]', '[22]', '[23]', '[24]'])]
    for t, c0, nums in bloques:
        head(ws, 6, c0, 6, c0 + 8, t); head(ws, 7, c0, 7, c0 + 3, 'Nº DE CARGOS'); head(ws, 7, c0 + 4, 7, c0 + 8, 'MONTO ANUAL')
        for j, tt in enumerate(['F', 'M', 'V', 'TOTAL', 'SUELDOS Y SALARIOS', 'COMPENSACIONES', 'PRIMAS', 'DIETAS', 'TOTAL']):
            head(ws, 8, c0 + j, 8, c0 + j, tt)
        lab = [nums[0], '', '', nums[1], nums[2], nums[3], nums[4], nums[5], nums[6]]
        for j, tt in enumerate(lab):
            head(ws, 9, c0 + j, 9, c0 + j, tt)
    ws.row_dimensions[8].height = 30
    widths(ws, {'A': 44})
    for c in range(2, 29):
        ws.column_dimensions[L(c)].width = 5 if (c - 2) % 9 < 4 else 13
    RUB = [('PERSONAL FIJO A TIEMPO COMPLETO', 'TC', ['ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (**)', 'ALTO NIVEL Y DE DIRECCIÓN',
             'DIRECTIVO', 'PROFESIONAL Y TÉCNICO', 'ADMINISTRATIVO', 'BOMBERIL', 'DOCENTE', 'MÉDICO', 'OBRERO', 'POLICIAL']),
           ('PERSONAL FIJO A TIEMPO PARCIAL', 'TP', ['DIRECTIVO', 'PROFESIONAL Y TÉCNICO', 'DOCENTE', 'MÉDICO', 'POLICIAL', 'BOMBERIL', 'ADMINISTRATIVO', 'OBRERO']),
           ('PERSONAL CONTRATADO', 'CO', ['DIRECTIVO', 'PROFESIONAL Y TÉCNICO', 'DOCENTE', 'MÉDICO', 'ADMINISTRATIVO', 'OBRERO']),
           ('OTROS', 'OT', ['ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (concejales)', 'MIEMBROS DE LAS JUNTAS PARROQUIAL Y/O COMUNAL'])]

    def bloqueado(rub, tipo, campo):    # campo: V, COMP, PRIM, DIET, SUEL
        if rub == 'TC' and campo == 'DIET' and tipo not in ('ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (**)', 'ALTO NIVEL Y DE DIRECCIÓN'):
            return True
        if rub == 'TP' and campo == 'DIET':
            return True
        if rub == 'CO' and campo in ('V', 'COMP', 'DIET'):
            return True
        if rub == 'OT' and tipo.startswith('MIEMBROS') and campo in ('SUEL', 'COMP', 'PRIM'):
            return True
        return False
    # montos presupuestados de ejemplo, conciliados con las partidas
    s_tc_emp = suma_partidas(['4.01.01.01']); comp_emp = suma_partidas(['4.01.02.01'])
    primas = suma_partidas(['4.01.03'])
    ejemplo = {}
    if ex:
        w_emp = {'DIRECTIVO': 0.10, 'PROFESIONAL Y TÉCNICO': 0.30, 'ADMINISTRATIVO': 0.35, 'DOCENTE': 0.25}
        def rep(total, pesos):
            out = {}; acc = 0; ks = list(pesos)
            for k_ in ks[:-1]:
                out[k_] = round(total * pesos[k_], -3); acc += out[k_]
            out[ks[-1]] = total - acc
            return out
        se = rep(s_tc_emp, w_emp); ce = rep(comp_emp, w_emp); pr = rep(primas, {'PROFESIONAL Y TÉCNICO': 0.6, 'DOCENTE': 0.4})
        for k_, v in se.items(): ejemplo[('TC', k_, 'SUEL')] = v
        for k_, v in ce.items(): ejemplo[('TC', k_, 'COMP')] = v
        for k_, v in pr.items(): ejemplo[('TC', k_, 'PRIM')] = v
        ejemplo[('TC', 'ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (**)', 'SUEL')] = suma_partidas(['4.01.01.35'])
        ejemplo[('TC', 'ALTO NIVEL Y DE DIRECCIÓN', 'SUEL')] = suma_partidas(['4.01.01.36'])
        ejemplo[('TC', 'OBRERO', 'SUEL')] = suma_partidas(['4.01.01.10'])
        ejemplo[('TC', 'OBRERO', 'COMP')] = suma_partidas(['4.01.02.03'])
        co = suma_partidas(['4.01.01.18', '4.01.01.12'])
        ejemplo[('CO', 'ADMINISTRATIVO', 'SUEL')] = round(co * 0.5, -3); ejemplo[('CO', 'OBRERO', 'SUEL')] = co - round(co * 0.5, -3)
        ejemplo[('OT', 'ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (concejales)', 'DIET')] = suma_partidas(['4.01.01.29', '4.01.01.37'])
    CNT = {('TC', 'ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (**)'): (1, 1, 0), ('TC', 'ALTO NIVEL Y DE DIRECCIÓN'): (6, 5, 1),
           ('TC', 'DIRECTIVO'): (4, 3, 1), ('TC', 'PROFESIONAL Y TÉCNICO'): (28, 17, 3), ('TC', 'ADMINISTRATIVO'): (40, 15, 2),
           ('TC', 'DOCENTE'): (35, 8, 2), ('TC', 'OBRERO'): (12, 48, 4), ('CO', 'ADMINISTRATIVO'): (6, 3, 0), ('CO', 'OBRERO'): (2, 10, 0),
           ('OT', 'ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (concejales)'): (4, 5, 0)}
    r = 10; subt = []; rows_rub = {}
    CAMPOS = ['F', 'M', 'V', 'T', 'SUEL', 'COMP', 'PRIM', 'DIET', 'TM']
    for titulo, rub, tipos in RUB:
        rh = r; subt.append(rh); r += 1; rows_rub[rub] = []
        put(ws, f'A{rh}', titulo, font=F_B, fill=BANDA)
        for tipo in tipos:
            rows_rub[rub].append(r)
            put(ws, f'A{r}', tipo, al=Alignment(indent=1, wrap_text=True))
            for bi, (_, c0, _) in enumerate(bloques):
                fac = [0.55, 0.8, 1][bi]
                for j, campo in enumerate(CAMPOS):
                    col = L(c0 + j)
                    if campo == 'T':
                        put(ws, f'{col}{r}', f'=SUM({L(c0)}{r}:{L(c0+2)}{r})', fmt=INT, font=F_B); continue
                    if campo == 'TM':
                        put(ws, f'{col}{r}', f'=SUM({L(c0+4)}{r}:{L(c0+7)}{r})', fmt=NUM, font=F_B); continue
                    if bloqueado(rub, tipo, campo):
                        put(ws, f'{col}{r}', None, fill=NEGRO); continue
                    v = None
                    if ex:
                        if campo in ('F', 'M', 'V'):
                            cnt = CNT.get((rub, tipo)); v = cnt[['F', 'M', 'V'].index(campo)] if cnt else None
                            if v and bi == 0: v = max(0, v - 1)
                        else:
                            base = ejemplo.get((rub, tipo, campo)); v = round(base * fac, -3) if base and bi < 2 else base
                    cap(ws, f'{col}{r}', v or None, fmt=INT if campo in ('F', 'M', 'V') else NUM)
            r += 1
        for c in range(2, 29):
            col = L(c)
            ks = rows_rub[rub]
            put(ws, f'{col}{rh}', f'=SUM({col}{ks[0]}:{col}{ks[-1]})', font=F_B, fill=BANDA, fmt=INT if (c - 2) % 9 < 4 else NUM)
    rt7 = r
    put(ws, f'A{rt7}', '[25] TOTALES', font=F_CAB, fill=CAB)
    for c in range(2, 29):
        col = L(c)
        put(ws, f'{col}{rt7}', '=' + '+'.join(f'{col}{x}' for x in subt), font=F_CAB, fill=CAB, fmt=INT if (c - 2) % 9 < 4 else NUMT)
    r = rt7 + 2
    put(ws, f'A{r}', 'FORMULARIO: 2107', font=F_B, border=False)
    put(ws, f'A{r+1}', '(*) Se utilizará la denominación Recursos Humanos o Talento Humano según la estructura organizativa aprobada. (**) Aplica para Alcalde (sa), Procurador (a) y Síndico (a). '
        'Celdas grises: no aplican para ese tipo de personal.', font=F_NOTA, border=False)
    r += 3
    head(ws, r, 1, r, 1, 'CONCILIACIÓN DEL AÑO PRESUPUESTADO CON LAS PARTIDAS (Otras consideraciones del instructivo)')
    head(ws, r, 2, r, 10, 'PARTIDAS'); head(ws, r, 11, r, 13, 'SEGÚN 2107'); head(ws, r, 14, r, 16, 'SEGÚN PARTIDAS'); head(ws, r, 17, r, 19, 'DIFERENCIA')
    r += 1
    CPB = 20  # columna inicial del bloque presupuestado
    cs = {'SUEL': L(CPB + 4), 'COMP': L(CPB + 5), 'PRIM': L(CPB + 6), 'DIET': L(CPB + 7)}
    conc = [('Sueldos y salarios del personal fijo a tiempo completo', ['4.01.01.01', '4.01.01.10', '4.01.01.35', '4.01.01.36'], 'TC', 'SUEL'),
            ('Compensaciones del personal fijo a tiempo completo', ['4.01.02.01', '4.01.02.03', '4.01.02.06', '4.01.02.07'], 'TC', 'COMP'),
            ('Sueldos y salarios del personal fijo a tiempo parcial', ['4.01.01.02', '4.01.01.11'], 'TP', 'SUEL'),
            ('Compensaciones del personal fijo a tiempo parcial', ['4.01.02.02', '4.01.02.04'], 'TP', 'COMP'),
            ('Sueldos y salarios del personal contratado', ['4.01.01.12', '4.01.01.18'], 'CO', 'SUEL'),
            ('Primas de todo el personal', ['4.01.03'], None, 'PRIM'),
            ('Dietas (concejales y miembros de juntas parroquiales)', ['4.01.01.29', '4.01.01.37'], 'OT', 'DIET')]
    cfirst = r
    for t, pref, rub, campo in conc:
        put(ws, f'A{r}', t, al=WRAP)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=10)
        put(ws, f'B{r}', ', '.join(pref), font=F_NOTA)
        ws.merge_cells(start_row=r, start_column=11, end_row=r, end_column=13)
        ws.merge_cells(start_row=r, start_column=14, end_row=r, end_column=16)
        ws.merge_cells(start_row=r, start_column=17, end_row=r, end_column=19)
        seg = f'{cs[campo]}{rt7}' if rub is None else f'{cs[campo]}{subt[["TC","TP","CO","OT"].index(rub)]}'
        put(ws, f'K{r}', f'={seg}', fmt=NUM)
        put(ws, f'N{r}', '=' + '+'.join(SD('M', ('F', f'"{p}*"')) for p in pref), fmt=NUM)
        put(ws, f'Q{r}', f'=K{r}-N{r}', fmt=NUM, font=F_B)
        r += 1
    chk.append(('2107: montos del año presupuestado = partidas de sueldos, compensaciones, primas y dietas',
                f"=SUMPRODUCT(ABS('2107'!$Q${cfirst}:$Q${r-1}))", 'd'))

    # -------------------------------------------------------------- 2108
    ws = sh['2108']
    encabezado(ws, 'PERSONAL JUBILADO Y PENSIONADO POR GÉNERO', 20)
    head(ws, 6, 1, 9, 1, '(3) DENOMINACIÓN')
    b8 = [('AÑO REAL', 2, ['F', 'M', 'TOTAL', 'MONTO JUBILACIÓN Y/O PENSIÓN', 'INCIDENCIAS', 'TOTAL'], ['(4)', '', '(5)', '(6)', '(7)', '(8)']),
          ('ÚLTIMO AÑO ESTIMADO', 8, ['F', 'M', 'TOTAL', 'MONTO JUBILACIÓN Y/O PENSIÓN', 'INCIDENCIAS', 'TOTAL'], ['(9)', '', '(10)', '(11)', '(12)', '(13)']),
          ('AÑO PRESUPUESTADO', 14, ['F', 'M', 'Nº DE PERSONAS POR JUBILAR', 'TOTAL', 'MONTO JUBILACIÓN Y/O PENSIÓN', 'INCIDENCIAS', 'TOTAL'],
           ['(14)', '', '(15)', '(16)', '(17)', '(18)', '(19)'])]
    for t, c0, hh, nn in b8:
        head(ws, 6, c0, 6, c0 + len(hh) - 1, t)
        head(ws, 7, c0, 7, c0 + 1, 'GÉNERO')
        for j, x in enumerate(hh):
            if j >= 2: head(ws, 7, c0 + j, 8, c0 + j, x)
            else: head(ws, 8, c0 + j, 8, c0 + j, x)
            head(ws, 9, c0 + j, 9, c0 + j, nn[j])
    widths(ws, {'A': 44})
    for c in range(2, 21):
        ws.column_dimensions[L(c)].width = 13 if c in (5, 6, 7, 11, 12, 13, 18, 19, 20) else 6
    ws.row_dimensions[7].height = 40
    TIP8 = ['ALTOS FUNCIONARIOS Y FUNCIONARIAS DE ELECCIÓN POPULAR (**)', 'ALTO NIVEL Y DE DIRECCIÓN', 'DOCENTE', 'MÉDICO', 'POLICIAL', 'BOMBERIL', 'EMPLEADO', 'OBRERO']
    jm = suma_partidas(['4.07.01.01.02', '4.07.01.06.01', '4.07.01.06.02'])
    ji = suma_partidas(['4.07.01.01.13', '4.07.01.01.14', '4.07.01.01.15', '4.07.01.01.16']) + \
        suma_partidas([f'4.07.01.06.{x}' for x in ('06', '07', '11', '12', '16', '17', '98', '99')])
    pm = suma_partidas(['4.07.01.01.01', '4.07.01.05.01', '4.07.01.05.02'])
    pi = suma_partidas(['4.07.01.01.09', '4.07.01.01.10', '4.07.01.01.11', '4.07.01.01.12']) + \
        suma_partidas([f'4.07.01.05.{x}' for x in ('06', '07', '11', '12', '16', '17', '98', '99')])
    EJ8 = {('JUB', 'EMPLEADO'): (22, 14, 2, 0.6), ('JUB', 'OBRERO'): (8, 20, 1, 0.4), ('PEN', 'EMPLEADO'): (9, 5, 0, 0.5), ('PEN', 'OBRERO'): (4, 7, 0, 0.5)}
    r = 10; sub8 = []; rows8 = {}
    for gk, gname, mt, it in (('JUB', 'JUBILADO:', jm, ji), ('PEN', 'PENSIONADO:', pm, pi)):
        rh = r; sub8.append(rh); r += 1; rows8[gk] = []
        put(ws, f'A{rh}', gname, font=F_B, fill=BANDA)
        for tipo in TIP8:
            rows8[gk].append(r)
            put(ws, f'A{r}', tipo, al=Alignment(indent=1, wrap_text=True))
            e8 = EJ8.get((gk, tipo)) if ex else None
            for bi, (_, c0, hh, _) in enumerate(b8):
                fac = [0.55, 0.8, 1][bi]
                pres = bi == 2
                cols = list(range(c0, c0 + len(hh)))
                cap(ws, f'{L(cols[0])}{r}', (e8[0] if e8 else None), fmt=INT)
                cap(ws, f'{L(cols[1])}{r}', (e8[1] if e8 else None), fmt=INT)
                k2 = 2
                if pres:
                    if gk == 'PEN':
                        put(ws, f'{L(cols[2])}{r}', None, fill=NEGRO)
                    else:
                        cap(ws, f'{L(cols[2])}{r}', (e8[2] if e8 else None) or None, fmt=INT)
                    put(ws, f'{L(cols[3])}{r}', f'=SUM({L(cols[0])}{r}:{L(cols[2])}{r})', fmt=INT, font=F_B)
                    k2 = 4
                else:
                    put(ws, f'{L(cols[2])}{r}', f'=SUM({L(cols[0])}{r}:{L(cols[1])}{r})', fmt=INT, font=F_B)
                    k2 = 3
                mv = round(mt * e8[3] * fac, -3) if e8 else None
                iv = round(it * e8[3] * fac, -3) if e8 else None
                if e8 and pres:
                    mv = mt * e8[3]; iv = it * e8[3]
                cap(ws, f'{L(cols[k2])}{r}', mv or None); cap(ws, f'{L(cols[k2+1])}{r}', iv or None)
                put(ws, f'{L(cols[k2+2])}{r}', f'={L(cols[k2])}{r}+{L(cols[k2+1])}{r}', fmt=NUM, font=F_B)
            r += 1
        for c in range(2, 21):
            col = L(c); ks = rows8[gk]
            put(ws, f'{col}{rh}', f'=SUM({col}{ks[0]}:{col}{ks[-1]})', font=F_B, fill=BANDA,
                fmt=NUM if c in (5, 6, 7, 11, 12, 13, 18, 19, 20) else INT)
    rt8 = r
    put(ws, f'A{rt8}', '(20) TOTALES', font=F_CAB, fill=CAB)
    for c in range(2, 21):
        col = L(c)
        put(ws, f'{col}{rt8}', f'={col}{sub8[0]}+{col}{sub8[1]}', font=F_CAB, fill=CAB,
            fmt=NUMT if c in (5, 6, 7, 11, 12, 13, 18, 19, 20) else INT)
    put(ws, f'A{rt8+2}', 'FORMULARIO: 2108', font=F_B, border=False)
    put(ws, f'A{rt8+3}', 'NOTA: (**) Aplica para Alcalde (sa), Síndico (a), Concejales (as). La columna Nº de personas por jubilar no aplica a los pensionados.', font=F_NOTA, border=False)
    r = rt8 + 5
    head(ws, r, 1, r, 1, 'CONCILIACIÓN DEL AÑO PRESUPUESTADO CON LAS PARTIDAS'); head(ws, r, 2, r, 8, 'PARTIDAS')
    head(ws, r, 9, r, 11, 'SEGÚN 2108'); head(ws, r, 12, r, 14, 'SEGÚN PARTIDAS'); head(ws, r, 15, r, 17, 'DIFERENCIA')
    r += 1; c8 = r
    conc8 = [('Jubilaciones (monto)', ['4.07.01.01.02', '4.07.01.06.01', '4.07.01.06.02'], f'R{sub8[0]}'),
             ('Incidencias de jubilados', ['4.07.01.01.13', '4.07.01.01.14', '4.07.01.01.15', '4.07.01.01.16'] + [f'4.07.01.06.{x}' for x in ('06', '07', '11', '12', '16', '17', '98', '99')], f'S{sub8[0]}'),
             ('Pensiones (monto)', ['4.07.01.01.01', '4.07.01.05.01', '4.07.01.05.02'], f'R{sub8[1]}'),
             ('Incidencias de pensionados', ['4.07.01.01.09', '4.07.01.01.10', '4.07.01.01.11', '4.07.01.01.12'] + [f'4.07.01.05.{x}' for x in ('06', '07', '11', '12', '16', '17', '98', '99')], f'S{sub8[1]}')]
    for t, pref, seg in conc8:
        put(ws, f'A{r}', t)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8); put(ws, f'B{r}', ', '.join(pref), font=F_NOTA, al=WRAP)
        for a, b in ((9, 11), (12, 14), (15, 17)):
            ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b)
        put(ws, f'I{r}', f'={seg}', fmt=NUM)
        put(ws, f'L{r}', '=' + '+'.join(SD('M', ('F', f'"{p}*"')) for p in pref), fmt=NUM)
        put(ws, f'O{r}', f'=I{r}-L{r}', fmt=NUM, font=F_B)
        ws.row_dimensions[r].height = 24
        r += 1
    chk.append(('2108: jubilaciones, pensiones e incidencias del año presupuestado = partidas 4.07.01.01, 4.07.01.05 y 4.07.01.06',
                f"=SUMPRODUCT(ABS('2108'!$O${c8}:$O${r-1}))", 'd'))

    # -------------------------------------------------------------- 2109
    ws = sh['2109']
    encabezado(ws, 'GASTOS DE INVERSIÓN ESTIMADOS POR EL MUNICIPIO', 9)
    for j, t in enumerate(['SECTOR (3)', 'PROGRAMA (4)', 'PARTIDA (5)', 'GENÉRICA (6)', 'ESPECÍFICA (7)', 'SUB-ESP. (8)']):
        head(ws, 6, 1 + j, 7, 1 + j, t)
    head(ws, 6, 7, 7, 7, 'D E N O M I N A C I Ó N (9)'); head(ws, 6, 8, 7, 8, 'ASIGNACIÓN PRESUPUESTARIA (10)'); head(ws, 6, 9, 7, 9, 'OBSERVACIONES (11)')
    widths(ws, {'A': 8, 'B': 9, 'C': 8, 'D': 8, 'E': 9, 'F': 8, 'G': 80, 'H': 18, 'I': 34, 'J': 5})
    put(ws, 'G8', '(12) TOTALES', font=F_CAB, fill=CAB)
    for c in 'ABCDEFI': put(ws, f'{c}8', '', fill=CAB)
    NI = 150
    put(ws, 'H8', f'=SUM(H9:H{8+NI})', font=F_CAB, fill=CAB, fmt=NUM)
    for k in range(NI):
        r = 9 + k
        put(ws, f'J{r}', f'=IFERROR(MATCH({k+1},{DS}!$S${D0}:$S${D1},0),"")', font=F_NOTA)
        ix = lambda col: f'INDEX({DS}!${col}${D0}:${col}${D1},$J{r})' + ('' if col == 'M' else '&""')
        put(ws, f'A{r}', f'=IF($J{r}="","",{ix("A")})', al=CEN, fmt=TXT)
        put(ws, f'B{r}', f'=IF($J{r}="","",{ix("B")})', al=CEN, fmt=TXT)
        put(ws, f'C{r}', f'=IF($J{r}="","",LEFT({ix("F")},4))', al=CEN, fmt=TXT)
        put(ws, f'D{r}', f'=IF($J{r}="","",MID({ix("F")},6,2))', al=CEN, fmt=TXT)
        put(ws, f'E{r}', f'=IF($J{r}="","",MID({ix("F")},9,2))', al=CEN, fmt=TXT)
        put(ws, f'F{r}', f'=IF($J{r}="","",MID({ix("F")},12,2))', al=CEN, fmt=TXT)
        obra = f'IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH({ix("Q")},{I3}!$J${K0}:$J${K1},0)),"")'
        put(ws, f'G{r}', f'=IF($J{r}="","",{ix("G")}&IF({ix("N")}<>""," - "&{ix("N")},IF(AND({ix("D")}<>"",{ix("D")}<>"00")," - "&{obra},"")))', al=Alignment(wrap_text=False, shrink_to_fit=True))
        put(ws, f'H{r}', f'=IF($J{r}="","",{ix("M")})', fmt=NUM)
        put(ws, f'I{r}', f'=IF($J{r}="","",{ix("P")}&"")', al=Alignment(wrap_text=True))
    ws.column_dimensions['J'].hidden = True
    ws.freeze_panes = 'A9'
    r = 9 + NI + 1
    put(ws, f'G{r}', 'Total de ingresos previstos (2102)', font=F_B); put(ws, f'H{r}', f'={I2}!$C$8', fmt=NUM)
    put(ws, f'G{r+1}', 'Mínimo legal de inversión (50 % de los ingresos, art. 231 LOPPM)', font=F_B); put(ws, f'H{r+1}', f'=H{r}*0.5', fmt=NUM)
    put(ws, f'G{r+2}', '% de inversión sobre los ingresos', font=F_B); put(ws, f'H{r+2}', f'=IF(H{r}=0,0,H8/H{r})', fmt=PCT)
    pie(ws, r + 4, '2109', 'Las filas salen solas de DISTRIBUCION: partidas 4.04, créditos de proyectos (incluido su IVA), 4.05.01 y 4.07.03, más las marcadas con S.')
    chk.append(('2109: la inversión llega al 50 % de los ingresos previstos (art. 231 LOPPM). Muestra lo que falta',
                f"=MAX(0,'2109'!$H${r+1}-'2109'!$H$8)", 'd'))

    # -------------------------------------------------------------- 2110
    ws = sh['2110']
    encabezado(ws, 'TRANSFERENCIAS Y DONACIONES OTORGADAS A ORGANISMOS DEL SECTOR PÚBLICO Y PRIVADO', 9)
    for j, t in enumerate(['SECTOR [3]', 'PARTIDA [4]', 'GENÉRICA [5]', 'ESPECÍFICA [6]', 'SUB-ESPECÍFICA [7]', 'DENOMINACIÓN [8]']):
        head(ws, 6, 1 + j, 7, 1 + j, t)
    head(ws, 6, 7, 6, 8, 'TIPO DE GASTO [9]'); head(ws, 7, 7, 7, 7, 'CORRIENTE'); head(ws, 7, 8, 7, 8, 'CAPITAL'); head(ws, 6, 9, 7, 9, 'TOTAL [10]')
    widths(ws, {'A': 8, 'B': 8, 'C': 9, 'D': 10, 'E': 10, 'F': 62, 'G': 17, 'H': 17, 'I': 17, 'J': 5})
    NT = 100
    for k in range(NT):
        r = 8 + k
        put(ws, f'J{r}', f'=IFERROR(MATCH({k+1},{DS}!$U${D0}:$U${D1},0),"")', font=F_NOTA)
        ix = lambda col: f'INDEX({DS}!${col}${D0}:${col}${D1},$J{r})' + ('' if col == 'M' else '&""')
        put(ws, f'A{r}', f'=IF($J{r}="","",{ix("A")})', al=CEN, fmt=TXT)
        put(ws, f'B{r}', f'=IF($J{r}="","",LEFT({ix("F")},4))', al=CEN, fmt=TXT)
        put(ws, f'C{r}', f'=IF($J{r}="","",MID({ix("F")},6,2))', al=CEN, fmt=TXT)
        put(ws, f'D{r}', f'=IF($J{r}="","",MID({ix("F")},9,2))', al=CEN, fmt=TXT)
        put(ws, f'E{r}', f'=IF($J{r}="","",MID({ix("F")},12,2))', al=CEN, fmt=TXT)
        put(ws, f'F{r}', f'=IF($J{r}="","",{ix("G")}&" - "&{ix("N")})', al=Alignment(wrap_text=False, shrink_to_fit=True))
        put(ws, f'G{r}', f'=IF($J{r}="","",IF({ix("W")}="CORRIENTE",{ix("M")},0))', fmt=NUM)
        put(ws, f'H{r}', f'=IF($J{r}="","",IF({ix("W")}="CAPITAL",{ix("M")},0))', fmt=NUM)
        put(ws, f'I{r}', f'=IF($J{r}="","",G{r}+H{r})', fmt=NUM, font=F_B)
    rt10 = 8 + NT
    put(ws, f'F{rt10}', '[11] TOTALES', font=F_CAB, fill=CAB)
    for c in 'ABCDE': put(ws, f'{c}{rt10}', '', fill=CAB)
    for c in 'GHI': put(ws, f'{c}{rt10}', f'=SUM({c}8:{c}{rt10-1})', font=F_CAB, fill=CAB, fmt=NUM)
    ws.column_dimensions['J'].hidden = True
    pie(ws, rt10 + 2, '2110', 'Salen solas de DISTRIBUCION: filas de la partida 4.07 con un receptor escrito.')

    # -------------------------------------------------------------- 2111
    ws = sh['2111']
    encabezado(ws, 'DESCRIPCIÓN DEL PROGRAMA Y SUB-PROGRAMA', 7, bolivares=False)
    for j, t in enumerate(['[3] SECTOR', '[4] PROGRAMA', '[5] SUB-PROGRAMA', 'DENOMINACIÓN', '[6] UNIDAD (ES) EJECUTORA (S)', '[7] D E S C R I P C I Ó N']):
        head(ws, 6, 1 + j, 6, 1 + j, t)
    widths(ws, {'A': 9, 'B': 10, 'C': 12, 'D': 40, 'E': 34, 'F': 80})
    progs = [c for c in CATEG if c[1] and not c[4] and (not c[3] or c[3] == '00')]
    DESC = {'01|01': 'Comprende la función legislativa del Concejo Municipal: sanción de ordenanzas, acuerdos y el control político de la gestión.',
            '01|02': 'Control, vigilancia y fiscalización de los ingresos, gastos y bienes municipales.',
            '01|03': 'Dirección superior del gobierno municipal y administración de la hacienda pública municipal.',
            '08|01': 'Atención educativa en los planteles municipales, alimentación escolar y mantenimiento de la infraestructura.',
            '11|01': 'Planificación, ejecución y supervisión de las obras públicas municipales, en especial la vialidad urbana.',
            '11|02': 'Prestación del servicio de aseo urbano y domiciliario y recolección de desechos sólidos.',
            '13|01': 'Atención a personas y familias en situación de vulnerabilidad mediante ayudas y programas sociales.',
            '15|01': 'Pago de jubilaciones y pensiones del personal municipal y sus incidencias.',
            '15|02': 'Aportes corrientes y de capital a los entes descentralizados adscritos a la Alcaldía.',
            '15|03': 'Pago de compromisos válidamente adquiridos en ejercicios anteriores.'}
    for k in range(40):
        r = 7 + k
        pr = progs[k] if k < len(progs) else None
        cap(ws, f'A{r}', pr[0] if (pr and ex) else None, fmt=TXT, al=CEN)
        cap(ws, f'B{r}', pr[1] if (pr and ex) else None, fmt=TXT, al=CEN)
        cap(ws, f'C{r}', '00' if (pr and ex) else None, fmt=TXT, al=CEN)
        key = f'A{r}&"|"&B{r}&"|||"'
        put(ws, f'D{r}', f'=IF(B{r}="","",IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH({key},{I3}!$J${K0}:$J${K1},0)),"¡No está en 2103!"))', al=WRAP)
        put(ws, f'E{r}', f'=IF(B{r}="","",IFERROR(INDEX({I3}!$G${K0}:$G${K1},MATCH({key},{I3}!$J${K0}:$J${K1},0))&"",""))', al=WRAP)
        cap(ws, f'F{r}', DESC.get(f'{pr[0]}|{pr[1]}') if (pr and ex) else None, fmt=TXT, al=TOP)
        ws.row_dimensions[r].height = 36
    pie(ws, 48, '2111', 'La denominación y la unidad ejecutora salen del índice 2103.')

    # -------------------------------------------------------------- 2112
    ws = sh['2112']
    encabezado(ws, 'METAS DEL PROGRAMA, SUB-PROGRAMA Y/O PROYECTO', 10)
    for j, t in enumerate(['[3] SECTOR', '[4] PROGRAMA', '[5] SUB-PROG.', '[6] PROYECTO', 'DENOMINACIÓN DEL PROGRAMA', '[7] DENOMINACIÓN DE LA META',
                           '[8] UNIDAD DE MEDIDA', '[9] CANTIDADES PROGRAMADAS', '[10] COSTO FINANCIERO']):
        head(ws, 6, 1 + j, 6, 1 + j, t)
    widths(ws, {'A': 8, 'B': 9, 'C': 8, 'D': 9, 'E': 34, 'F': 46, 'G': 16, 'H': 14, 'I': 17})
    ws.row_dimensions[6].height = 30
    METAS = {'01|01': [('Ordenanzas y acuerdos sancionados', 'Instrumento', 24)],
             '01|02': [('Actuaciones fiscales realizadas', 'Actuación', 18)],
             '01|03': [('Gestión de la administración municipal', 'Informe', 12), ('Contribuyentes atendidos', 'Contribuyente', 15000)],
             '08|01': [('Estudiantes atendidos en planteles municipales', 'Estudiante', 4200), ('Planteles rehabilitados', 'Plantel', 6)],
             '11|01': [('Vialidad asfaltada', 'Kilómetro', 12), ('Aceras y brocales construidos', 'Metro lineal', 8000)],
             '11|02': [('Desechos sólidos recolectados', 'Tonelada', 36000)],
             '13|01': [('Personas beneficiadas con ayudas', 'Persona', 2500)],
             '15|01': [('Jubilados y pensionados atendidos', 'Persona', 92)],
             '15|02': [('Entes descentralizados financiados', 'Ente', 2)],
             '15|03': [('Compromisos pendientes pagados', 'Compromiso', 10)]}
    r = 7; metas_rows = []
    for c in progs:
        key = f'{c[0]}|{c[1]}'
        tot = sum(sum(d[6].values()) for d in DIST if d[0] == c[0] and d[1] == c[1])
        ms = METAS.get(key, [])
        for i, (mn, um, q) in enumerate(ms):
            costo = round(tot * (0.6 if len(ms) > 1 else 1), -3) if i == 0 else tot - round(tot * 0.6, -3)
            metas_rows.append((c[0], c[1], '00', '00', mn, um, q, costo))
    for k in range(80):
        r = 7 + k
        m_ = metas_rows[k] if (ex and k < len(metas_rows)) else None
        for j in range(4):
            cap(ws, f'{L(1+j)}{r}', m_[j] if m_ else None, fmt=TXT, al=CEN)
        put(ws, f'E{r}', f'=IF(B{r}="","",IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(A{r}&"|"&B{r}&"|||",{I3}!$J${K0}:$J${K1},0)),"¡No está en 2103!"))', al=WRAP)
        cap(ws, f'F{r}', m_[4] if m_ else None, fmt=TXT, al=WRAP); cap(ws, f'G{r}', m_[5] if m_ else None, fmt=TXT)
        cap(ws, f'H{r}', m_[6] if m_ else None, fmt=INT); cap(ws, f'I{r}', m_[7] if m_ else None)
    pie(ws, 88, '2112', 'El costo financiero de las metas de cada programa debe sumar el total del programa (ver verificación en la GUÍA).')
    # verificacion por programa: se calcula en 2103 (programas cuyo costo de metas no coincide con su gasto)
    ws3 = sh['2103']
    head(ws3, 6, 15, 6, 15, 'METAS ≠ GASTO')
    ws3.column_dimensions['O'].width = 9
    for k in range(N03):
        r = K0 + k
        put(ws3, f'O{r}', f"=IF(I{r}<>\"P\",\"\",IF(ABS(SUMIFS('2112'!$I$7:$I$86,'2112'!$A$7:$A$86,A{r},'2112'!$B$7:$B$86,B{r})-{SD('M', ('A', f'A{r}'), ('B', f'B{r}'))})>0.5,1,0))", font=F_NOTA, al=CEN)
    chk.append(('2112: programas cuyo costo financiero de metas no suma el gasto del programa', f"=SUM({I3}!$O${K0}:$O${K1})", 'n'))

    # -------------------------------------------------------------- 2115
    ws = sh['2115']
    encabezado(ws, 'CRÉDITOS PRESUPUESTARIOS DEL SECTOR POR PROGRAMA A NIVEL DE PARTIDAS Y FUENTES DE FINANCIAMIENTO', 8)
    put(ws, 'A6', '[3] SECTOR:', font=F_B); cap(ws, 'C6', '11' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'D6', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(C6&"||||",{I3}!$J${K0}:$J${K1},0)),"")', font=F_B, border=False)
    put(ws, 'A7', '[4] PROGRAMA:', font=F_B); cap(ws, 'C7', '01' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'D7', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(C6&"|"&C7&"|||",{I3}!$J${K0}:$J${K1},0)),"")', font=F_B, border=False)
    put(ws, 'F6', '← escriba el sector y el programa que quiere imprimir', font=F_NOTA, border=False)
    head(ws, 9, 1, 11, 1, 'PARTIDA [5]'); head(ws, 9, 2, 11, 2, 'DENOMINACIÓN [6]'); head(ws, 9, 3, 9, 8, 'ASIGNACIÓN PRESUPUESTARIA')
    head(ws, 10, 3, 11, 3, 'INGRESOS PROPIOS [7]'); head(ws, 10, 4, 10, 5, 'APORTE LEGAL - SITUADO (8)')
    head(ws, 11, 4, 11, 4, 'MUNICIPAL'); head(ws, 11, 5, 11, 5, 'ESTADAL A MUNICIPAL')
    head(ws, 10, 6, 11, 6, 'FCI [9]'); head(ws, 10, 7, 11, 7, 'OTRAS FUENTES DE FINANCIAMIENTO [10]'); head(ws, 10, 8, 11, 8, 'TOTAL [11]')
    widths(ws, {'A': 10, 'B': 46, 'C': 16, 'D': 16, 'E': 16, 'F': 16, 'G': 16, 'H': 17})
    for k, (p, nm) in enumerate(PARTIDAS):
        r = 12 + k
        put(ws, f'A{r}', p, fmt=TXT, al=CEN); put(ws, f'B{r}', nm)
        for c, f in zip('CDEFG', FUENTES):
            put(ws, f'{c}{r}', '=' + SD(FCOL[f], ('F', f'"{p}.*"'), ('A', '$C$6'), ('B', '$C$7')), fmt=NUM)
        put(ws, f'H{r}', f'=SUM(C{r}:G{r})', fmt=NUM, font=F_B)
    rt15 = 12 + len(PARTIDAS)
    put(ws, f'B{rt15}', '[12] T O T A L', font=F_CAB, fill=CAB); put(ws, f'A{rt15}', '', fill=CAB)
    for c in 'CDEFGH':
        put(ws, f'{c}{rt15}', f'=SUM({c}12:{c}{rt15-1})', font=F_CAB, fill=CAB, fmt=NUM)
    pie(ws, rt15 + 2, '2115')

    # -------------------------------------------------------------- formularios 2119-2121 (filas del catalogo)
    def usadas(filtro):
        """Cantidad de líneas del catálogo (con sus totales) que tendrán monto en el ejemplo, para el área de impresión."""
        if not ex: return 60
        cods = {d[5] for d in DIST if filtro(d)}
        n = 0
        for c, _ in EGR:
            rc = raiz(c)
            if any(x == c or x.startswith(rc + '.') for x in cods): n += 1
        return n

    def filas_catalogo(ws, r0, ncols_val, colfun, colnum, n_impr=60):
        """Filas = partidas del CATÁLOGO con monto (en orden), según la numeración de la columna colnum del catálogo."""
        hc = L(6 + ncols_val + 1)                     # columna auxiliar oculta con la fila del catálogo
        for k in range(NFORM):
            r = r0 + k
            put(ws, f'{hc}{r}', f'=IFERROR(MATCH({k+1},{CT}!${colnum}${C0}:${colnum}${C1},0),"")', font=F_NOTA)
            cod = f'INDEX({CT}!$A${C0}:$A${C1},${hc}{r})'
            put(ws, f'A{r}', f'=IF(${hc}{r}="","",LEFT({cod},4))', al=CEN, fmt=TXT, border=False)
            put(ws, f'B{r}', f'=IF(${hc}{r}="","",MID({cod},6,2))', al=CEN, fmt=TXT, border=False)
            put(ws, f'C{r}', f'=IF(${hc}{r}="","",MID({cod},9,2))', al=CEN, fmt=TXT, border=False)
            put(ws, f'D{r}', f'=IF(${hc}{r}="","",MID({cod},12,2))', al=CEN, fmt=TXT, border=False)
            put(ws, f'E{r}', f'=IF(${hc}{r}="","",INDEX({CT}!$B${C0}:$B${C1},${hc}{r}))', al=Alignment(wrap_text=False), border=False)
            crit = f'INDEX({CT}!$D${C0}:$D${C1},${hc}{r})'
            for j in range(ncols_val):
                col = L(6 + j)
                put(ws, f'{col}{r}', colfun(j, crit, r, col), fmt=NUM, border=False)
        ws.column_dimensions[hc].hidden = True
        ws.conditional_formatting.add(f'A{r0}:{L(5+ncols_val)}{r0+NFORM-1}', FormulaRule(formula=[f'${hc}{r0}<>""'], border=BOX))
        ws.print_area = f'A1:{L(5+ncols_val)}{r0 + n_impr + 1}'
        ws.conditional_formatting.add(f'A{r0}:{L(5+ncols_val)}{r0+NFORM-1}',
                                      FormulaRule(formula=[f'IF(${hc}{r0}="",FALSE,INDEX({CT}!$C${C0}:$C${C1},${hc}{r0})="T")'],
                                                  font=Font(bold=True, size=9), fill=GRIS))

    # 2119
    ws = sh['2119']
    NS = 15
    encabezado(ws, 'PRESUPUESTO DE GASTOS DEL MUNICIPIO POR SECTORES A NIVEL DE PARTIDAS Y SUB-PARTIDAS', 6 + NS)
    head(ws, 6, 1, 6, 4, 'C Ó D I G O S'); head(ws, 7, 1, 8, 1, 'PART. [3]'); head(ws, 7, 2, 7, 4, 'SUB-PARTIDAS')
    head(ws, 8, 2, 8, 2, 'GEN. [4]'); head(ws, 8, 3, 8, 3, 'ESP. [5]'); head(ws, 8, 4, 8, 4, 'SUB-ESP. [6]')
    head(ws, 6, 5, 8, 5, 'DENOMINACIÓN [7]'); head(ws, 6, 6, 7, 5 + NS, 'S E C T O R E S [8 al 11]'); head(ws, 6, 6 + NS, 8, 6 + NS, 'TOTAL ESTIMADO [12]')
    for j in range(NS):
        col = L(6 + j)
        m = f'MATCH({j+1},{I3}!$K${K0}:$K${K1},0)'
        put(ws, f'{col}8', f'=IFERROR(INDEX({I3}!$A${K0}:$A${K1},{m}),"")', font=F_CAB, fill=CAB, al=CEN, fmt=TXT)
        ws.column_dimensions[col].width = 14
    widths(ws, {'A': 6, 'B': 6, 'C': 6, 'D': 7, 'E': 46}); ws.column_dimensions[L(6 + NS)].width = 17
    put(ws, 'E9', '(13) TOTALES', font=F_CAB, fill=CAB)
    for c in 'ABCD': put(ws, f'{c}9', '', fill=CAB)
    for j in range(NS + 1):
        col = L(6 + j)
        f_ = f'=IF({col}$8="","",{SD("M", ("F", "\"4.*\""), ("A", f"{col}$8"))})' if j < NS else f'={SD("M", ("F", "\"4.*\""))}'
        put(ws, f'{col}9', f_, font=F_CAB, fill=CAB, fmt=NUM)

    def f2119(j, crit, r, col):
        if j < NS:
            return f'=IF(OR($E{r}="",{col}$8=""),"",{SD("M", ("F", crit), ("A", f"{col}$8"))})'
        return f'=IF($E{r}="","",{SD("M", ("F", crit))})'
    filas_catalogo(ws, 10, NS + 1, f2119, 'G', usadas(lambda d: True))
    ws.freeze_panes = 'F10'
    pie(ws, 10 + NFORM + 1, '2119', 'Aparecen solas las partidas con monto (y sus totales), tomadas del clasificador completo; los sectores salen del índice 2103.')

    # 2120
    ws = sh['2120']
    NP = 12
    encabezado(ws, 'CRÉDITOS PRESUPUESTARIOS DEL SECTOR POR PROGRAMAS Y/O CATEGORÍAS EQUIVALENTES A NIVEL DE PARTIDAS Y SUB-PARTIDAS', 6 + NP)
    put(ws, 'A7', '[3] SECTOR:', font=F_B); cap(ws, 'C7', '01' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'E7', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(C7&"||||",{I3}!$J${K0}:$J${K1},0)),"")', font=F_B, border=False)
    put(ws, 'G7', '← escriba el sector que quiere imprimir', font=F_NOTA, border=False)
    head(ws, 9, 1, 9, 4, 'C Ó D I G O S'); head(ws, 10, 1, 11, 1, 'PART. [4]'); head(ws, 10, 2, 10, 4, 'SUB-PARTIDAS')
    head(ws, 11, 2, 11, 2, 'GEN. [5]'); head(ws, 11, 3, 11, 3, 'ESP. [6]'); head(ws, 11, 4, 11, 4, 'SUB-ESP. [7]')
    head(ws, 9, 5, 11, 5, 'DENOMINACIÓN [8]'); head(ws, 9, 6, 9, 5 + NP, 'P R O G R A M A S [9 al 12]'); head(ws, 9, 6 + NP, 11, 6 + NP, 'TOTAL SECTOR [13]')
    for j in range(NP):
        col = L(6 + j)
        m = f'MATCH({j+1},{I3}!$M${K0}:$M${K1},0)'
        put(ws, f'{col}10', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},{m}),"")', font=F_CAB, fill=CAB, al=CEN)
        put(ws, f'{col}11', f'=IFERROR(INDEX({I3}!$B${K0}:$B${K1},{m}),"")', font=F_CAB, fill=CAB, al=CEN, fmt=TXT)
        ws.column_dimensions[col].width = 15
    ws.row_dimensions[10].height = 50
    widths(ws, {'A': 6, 'B': 6, 'C': 6, 'D': 7, 'E': 46}); ws.column_dimensions[L(6 + NP)].width = 17
    put(ws, 'E12', '(14) TOTALES', font=F_CAB, fill=CAB)
    for c in 'ABCD': put(ws, f'{c}12', '', fill=CAB)
    for j in range(NP + 1):
        col = L(6 + j)
        f_ = f'=IF({col}$11="","",{SD("M", ("F", "\"4.*\""), ("A", "$C$7"), ("B", f"{col}$11"))})' if j < NP else f'={SD("M", ("F", "\"4.*\""), ("A", "$C$7"))}'
        put(ws, f'{col}12', f_, font=F_CAB, fill=CAB, fmt=NUM)

    def f2120(j, crit, r, col):
        if j < NP:
            return f'=IF(OR($E{r}="",{col}$11=""),"",{SD("M", ("F", crit), ("A", "$C$7"), ("B", f"{col}$11"))})'
        return f'=IF($E{r}="","",{SD("M", ("F", crit), ("A", "$C$7"))})'
    filas_catalogo(ws, 13, NP + 1, f2120, 'H', usadas(lambda d: d[0] == '01'))
    ws.freeze_panes = 'F13'
    pie(ws, 13 + NFORM + 1, '2120', 'Aparecen solas las partidas con monto en el sector elegido.')

    # 2121
    ws = sh['2121']
    NA = 10
    encabezado(ws, 'CRÉDITOS PRESUPUESTARIOS DEL PROGRAMA POR ACTIVIDADES A NIVEL DE PARTIDAS Y SUB-PARTIDAS', 6 + NA)
    put(ws, 'A7', '[3] SECTOR:', font=F_B); cap(ws, 'C7', '01' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'E7', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(C7&"||||",{I3}!$J${K0}:$J${K1},0)),"")', font=F_B, border=False)
    put(ws, 'A8', '[4] PROGRAMA:', font=F_B); cap(ws, 'C8', '03' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'E8', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(C7&"|"&C8&"|||",{I3}!$J${K0}:$J${K1},0)),"")', font=F_B, border=False)
    put(ws, 'A9', 'PROYECTO (00 = actividades):', font=F_B); cap(ws, 'C9', '00' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'E9', f'=IF(OR(C9="",C9="00"),"Columnas = actividades (51 en adelante)","Columnas = obras del proyecto: "&IFERROR(INDEX({I3}!$F${K0}:$F${K1},MATCH(C7&"|"&C8&"|00|"&C9&"|",{I3}!$J${K0}:$J${K1},0)),""))', font=F_NOTA, border=False)
    head(ws, 11, 1, 11, 4, 'C Ó D I G O'); head(ws, 12, 1, 13, 1, 'PART. [5]'); head(ws, 12, 2, 12, 4, 'SUB-PARTIDA')
    head(ws, 13, 2, 13, 2, 'GEN. [6]'); head(ws, 13, 3, 13, 3, 'ESP. [7]'); head(ws, 13, 4, 13, 4, 'SUB-ESP. [8]')
    head(ws, 11, 5, 13, 5, 'DENOMINACIÓN [9]'); head(ws, 11, 6, 11, 5 + NA, 'ACTIVIDADES U OBRAS [10 al 13]')
    head(ws, 11, 6 + NA, 13, 6 + NA, '=IF(OR($C$9="",$C$9="00"),"TOTAL PROGRAMA [14]","TOTAL DEL PROYECTO [14]")')
    for j in range(NA):
        col = L(6 + j)
        m = f'MATCH({j+1},{I3}!$N${K0}:$N${K1},0)'
        put(ws, f'{col}12', f'=IFERROR(INDEX({I3}!$F${K0}:$F${K1},{m}),"")', font=F_CAB, fill=CAB, al=CEN)
        put(ws, f'{col}13', f'=IFERROR(INDEX({I3}!$E${K0}:$E${K1},{m}),"")', font=F_CAB, fill=CAB, al=CEN, fmt=TXT)
        ws.column_dimensions[col].width = 15
    ws.row_dimensions[12].height = 50
    widths(ws, {'A': 6, 'B': 6, 'C': 6, 'D': 7, 'E': 46}); ws.column_dimensions[L(6 + NA)].width = 17
    put(ws, 'E14', '[15] T O T A L E S', font=F_CAB, fill=CAB)
    for c in 'ABCD': put(ws, f'{c}14', '', fill=CAB)
    base_conds = [('A', '$C$7'), ('B', '$C$8'), ('D', '$C$9')]
    for j in range(NA + 1):
        col = L(6 + j)
        if j < NA:
            f_ = f'=IF({col}$13="","",{SD("M", ("F", "\"4.*\""), *base_conds, ("E", f"{col}$13"))})'
        else:
            f_ = f'={SD("M", ("F", "\"4.*\""), *base_conds)}'
        put(ws, f'{col}14', f_, font=F_CAB, fill=CAB, fmt=NUM)

    def f2121(j, crit, r, col):
        if j < NA:
            return f'=IF(OR($E{r}="",{col}$13=""),"",{SD("M", ("F", crit), *base_conds, ("E", f"{col}$13"))})'
        return f'=IF($E{r}="","",{SD("M", ("F", crit), *base_conds)})'
    filas_catalogo(ws, 15, NA + 1, f2121, 'I', usadas(lambda d: d[0] == '01' and d[1] == '03' and d[3] == '00'))
    ws.freeze_panes = 'F15'
    pie(ws, 15 + NFORM + 1, '2121', 'NOTA: para proyectos por administración directa escriba el código del proyecto en C9: las columnas pasan a ser las obras (01 en adelante).')

    # -------------------------------------------------------------- 2124
    ws = sh['2124']
    encabezado(ws, 'PARTICIPACIÓN FINANCIERA EN ORGANISMOS PÚBLICOS MUNICIPALES', 11)
    head(ws, 6, 1, 6, 4, 'O R G A N I S M O'); head(ws, 6, 5, 6, 6, 'M U N I C I P I O'); head(ws, 6, 7, 6, 10, 'C Ó D I G O'); head(ws, 6, 11, 7, 11, 'OBSERVACIONES [13]')
    for j, t in enumerate(['N O M B R E [3] (igual que el receptor en DISTRIBUCION)', 'UBICACIÓN GEOGRÁFICA [4]', 'T I P O [5]', 'CAPITAL SOCIAL O PRESUPUESTO ANUAL [6]',
                           'CUOTA DE PARTICIPACIÓN (Bs.) [7]', '% [8]', 'SECTOR [9]', 'PROG. [10]', 'SUB-PROG. [11]', 'PART. [12]']):
        head(ws, 7, 1 + j, 7, 1 + j, t)
    ws.row_dimensions[7].height = 44
    widths(ws, {'A': 40, 'B': 22, 'C': 24, 'D': 17, 'E': 17, 'F': 9, 'G': 8, 'H': 8, 'I': 9, 'J': 15, 'K': 30})
    ENTES = [(IMDEP, 'Los Teques, estado Miranda', 'Instituto autónomo sin fines empresariales', 75 * M, 'Fomento del deporte municipal',
              'Promover la práctica deportiva y la recreación en el municipio'),
             (FUNDA, 'Los Teques, estado Miranda', 'Fundación sin fines empresariales', 12 * M, 'Promoción cultural',
              'Promover y difundir las expresiones culturales del municipio')]
    for k in range(20):
        r = 8 + k
        en = ENTES[k] if (ex and k < len(ENTES)) else None
        cap(ws, f'A{r}', en[0] if en else None, fmt=TXT, al=WRAP); cap(ws, f'B{r}', en[1] if en else None, fmt=TXT, al=WRAP)
        cap(ws, f'C{r}', en[2] if en else None, fmt=TXT, al=WRAP); cap(ws, f'D{r}', en[3] if en else None)
        put(ws, f'E{r}', f'=IF(A{r}="","",{SD("M", ("N", f"A{r}"))})', fmt=NUM)
        put(ws, f'F{r}', f'=IF(OR(A{r}="",N(D{r})=0),"",E{r}/D{r})', fmt=PCT)
        mt = f'MATCH(A{r},{DS}!$N${D0}:$N${D1},0)'
        for col, sc in zip('GHI', 'ABC'):
            put(ws, f'{col}{r}', f'=IF(A{r}="","",IFERROR(INDEX({DS}!${sc}${D0}:${sc}${D1},{mt}),""))', al=CEN, fmt=TXT)
        put(ws, f'J{r}', f'=IF(A{r}="","",IFERROR(INDEX({DS}!$F${D0}:$F${D1},{mt}),""))', al=CEN, fmt=TXT)
        cap(ws, f'K{r}', en[4] if en else None, fmt=TXT, al=WRAP)
    pie(ws, 30, '2124', 'La cuota se suma sola desde DISTRIBUCION (columna Receptor). % = cuota / capital social o presupuesto anual del ente. Los códigos son los del primer crédito encontrado.')

    # -------------------------------------------------------------- 2126
    ws = sh['2126']
    encabezado(ws, 'RELACIÓN DE ENTES DESCENTRALIZADOS ADSCRITOS A LA ENTIDAD MUNICIPAL', 4)
    for j, t in enumerate(['N O M B R E DEL ENTE [3]', 'OBJETO DE CREACIÓN [4]', 'ASIGNACIÓN PRESUPUESTARIA ANUAL (Bs.) [5]', 'OBSERVACIONES [6]']):
        head(ws, 6, 1 + j, 6, 1 + j, t)
    widths(ws, {'A': 44, 'B': 50, 'C': 20, 'D': 34})
    ws.row_dimensions[6].height = 30
    for k in range(20):
        r = 7 + k
        en = ENTES[k] if (ex and k < len(ENTES)) else None
        put(ws, f'A{r}', f"=IF('2124'!A{8+k}=\"\",\"\",'2124'!A{8+k})", al=WRAP)
        cap(ws, f'B{r}', en[5] if en else None, fmt=TXT, al=WRAP)
        put(ws, f'C{r}', f'=IF(A{r}="","",{SD("M", ("N", f"A{r}"))})', fmt=NUM)
        cap(ws, f'D{r}', None, fmt=TXT, al=WRAP)
    put(ws, 'B27', 'TOTAL', font=F_CAB, fill=CAB); put(ws, 'C27', '=SUM(C7:C26)', font=F_CAB, fill=CAB, fmt=NUM)
    pie(ws, 29, '2126', 'Los nombres se toman de la Forma 2124 y la asignación de DISTRIBUCION.')

    # -------------------------------------------------------------- CONVERSION
    CO.escribir_hoja(sh['CONVERSION'], CONV, '2127', 'columna ¿INVERSIÓN? de DISTRIBUCION = 1', CONV_HOJAS, put, cap, head, widths, F_TIT, F_NOTA, F_B, TXT, CEN, WRAP)

    # -------------------------------------------------------------- 2127
    ws = sh['2127']
    ws.sheet_view.showGridLines = False
    put(ws, 'A1', '="(1) CÓDIGO: "&CODMUN', font=F_B, border=False)
    put(ws, 'A2', '="(2) ENTIDAD FEDERAL Y MUNICIPAL: "&ENTIDAD&" - "&MUNICIPIO', font=F_B, border=False)
    put(ws, 'A3', '="(3) PERÍODO PRESUPUESTARIO: "&PERIODO', font=F_B, border=False)
    ws.merge_cells('A4:C4'); put(ws, 'A4', 'CUENTA AHORRO/ INVERSIÓN/ FINANCIAMIENTO (Municipio)', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A5:C5'); put(ws, 'A5', '(En Bolívares)', al=CEN, border=False)
    head(ws, 6, 1, 6, 1, 'CÓDIGO CLASIFICADOR ECONÓMICO (4)'); head(ws, 6, 2, 6, 2, 'DENOMINACIÓN (5)'); head(ws, 6, 3, 6, 3, 'AÑO PRESUPUESTADO (6)')
    head(ws, 6, 5, 6, 5, 'DETALLE'); head(ws, 6, 6, 6, 6, 'RAÍZ')
    ws.row_dimensions[6].height = 30
    widths(ws, {'A': 20, 'B': 80, 'C': 20, 'D': 2, 'E': 16, 'F': 18})
    rows = list(CUENTA)
    # "Ahorro/Desahorro en cuenta corriente" abre la cuenta de capital
    ia = next(i for i, x in enumerate(rows) if x[0] == '' and x[1].startswith('Ahorro'))
    a = rows.pop(ia)
    ic = next(i for i, x in enumerate(rows) if x[0] == '1.1.3.0.0.0.00.00.0')
    rows.insert(ic, a)
    codes = [x[0] for x in rows if x[0]]

    def raiz_e(c):
        s = c.split('.')
        while len(s) > 1 and s[-1].strip('0') == '':
            s.pop()
        return '.'.join(s)
    hdrs = set()
    for c in codes:
        rc = raiz_e(c)
        if any(o != c and o.startswith(rc + '.') for o in codes):
            hdrs.add(c)
    rowof = {}
    r = 7
    for c, nm in rows:
        rowof[c or nm] = r; r += 1
    R = lambda code: f'$C${rowof[code]}'
    for c, nm in rows:
        r = rowof[c or nm]
        if not c:
            put(ws, f'A{r}', '', fill=CAB); put(ws, f'B{r}', nm.upper().replace(' : ', ': '), font=F_CAB, fill=CAB)
            if nm.upper().startswith('RESULTADO ECONOMICO') or nm.startswith('Ahorro'):
                fo = f'={R("1.1.0.0.0.0.00.00.0")}-{R("2.1.1.0.0.0.00.00.0")}'
            elif nm.upper().startswith('RESULTADO FINANCIERO'):
                fo = f'={R("1.1.0.0.0.0.00.00.0")}-{R("2.1.1.0.0.0.00.00.0")}+{R("1.1.3.0.0.0.00.00.0")}-{R("2.1.2.0.0.0.00.00.0")}'
            elif 'SUPER' in nm.upper():
                fo = f'=MAX(0,{R("1.1.0.0.0.0.00.00.0")}-{R("2.1.1.0.0.0.00.00.0")}+{R("1.1.3.0.0.0.00.00.0")}-{R("2.1.2.0.0.0.00.00.0")})'
            else:
                fo = f'=MAX(0,-({R("1.1.0.0.0.0.00.00.0")}-{R("2.1.1.0.0.0.00.00.0")}+{R("1.1.3.0.0.0.00.00.0")}-{R("2.1.2.0.0.0.00.00.0")}))'
            put(ws, f'C{r}', fo, font=F_CAB, fill=CAB, fmt=NUMT)
            continue
        hd = c in hdrs
        lvl = len(raiz_e(c).split('.'))
        fnt = F_B if hd else F_N
        fill = BANDA if (hd and lvl <= 3) else (GRIS if hd else None)
        put(ws, f'A{r}', c, font=fnt, fill=fill, fmt=TXT)
        put(ws, f'B{r}', nm, font=fnt, fill=fill, al=Alignment(indent=min(6, max(0, lvl - 2))))
        put(ws, f'F{r}', raiz_e(c), font=F_NOTA)
        if hd:
            put(ws, f'E{r}', None, font=F_NOTA)
            fo = f'=SUMIFS($E$7:$E${6+len(rows)},$A$7:$A${6+len(rows)},F{r}&".*")'
            if c == '1.1.0.0.0.0.00.00.0':     # corrientes = ordinarios + extraordinarios (sin 1.1.3 de capital)
                fo = f'={R("1.1.1.0.0.0.00.00.0")}+{R("1.1.2.0.0.0.00.00.0")}'
            put(ws, f'C{r}', fo, font=fnt, fill=fill, fmt=NUM)
        else:
            if c.startswith('1.'):
                fo = f'=SUMIFS({I2}!$D$9:$D$108,{I2}!$F$9:$F$108,A{r},{I2}!$G$9:$G$108,"D")'
            else:
                fo = f'=SUMIFS({DS}!$M${D0}:$M${D1},{DS}!$V${D0}:$V${D1},A{r})'
            put(ws, f'E{r}', fo, font=F_NOTA, fmt=NUM)
            put(ws, f'C{r}', f'=E{r}', fmt=NUM)
            put(ws, f'G{r}', f'=A{r}', font=F_NOTA)
    last = 6 + len(rows)
    put(ws, f'A{last+2}', 'FORMA: 2127', font=F_B, border=False)
    put(ws, f'A{last+3}', 'Los ingresos salen de 2102 (columna Código económico) y los gastos de DISTRIBUCION a través de la hoja CONVERSION. Las columnas E y F son de cálculo.', font=F_NOTA, border=False)
    ws.freeze_panes = 'C7'
    ws.print_area = f'A1:C{last}'
    ws.column_dimensions['E'].hidden = True; ws.column_dimensions['F'].hidden = True; ws.column_dimensions['G'].hidden = True
    wb.defined_names['LINEAS_2127'] = DefinedName('LINEAS_2127', attr_text=f"'2127'!$G$7:$G${last}")
    chk.append(('DISTRIBUCIÓN: filas cuyo código económico no es línea de detalle de la Forma 2127 (ver hoja CONVERSION, filas en rojo)',
                f'=SUMPRODUCT(({DS}!$V${D0}:$V${D1}<>"")*({DS}!$V${D0}:$V${D1}<>"SIN CONVERSIÓN")*(COUNTIF(LINEAS_2127,{DS}!$V${D0}:$V${D1})=0))', 'n'))
    ws.page_setup.orientation = 'portrait'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = '6:6'
    chk.append(('2127: todo el ingreso de 2102 llega a la cuenta (códigos económicos válidos y de detalle)',
                f"='2127'!{R('1.1.0.0.0.0.00.00.0')}+'2127'!{R('1.1.3.0.0.0.00.00.0')}+'2127'!{R('1.2.0.0.0.0.00.00.0')}-{I2}!$C$8", 'd'))
    chk.append(('2127: todo el gasto llega a la cuenta (egresos 2.0 = total de gastos)', f"='2127'!{R('2.0.0.0.0.0.00.00.0')}-{DTOT}", 'd'))
    chk.append(('2127: la cuenta cierra (resultado financiero + fuentes - aplicaciones = 0)',
                f"='2127'!$C${next(v for k_, v in rowof.items() if k_.upper().startswith('RESULTADO FINANCIERO'))}+'2127'!{R('1.2.0.0.0.0.00.00.0')}-'2127'!{R('2.2.0.0.0.0.00.00.0')}", 'd'))

    # -------------------------------------------------------------- GUIA
    ws = gu
    ws.sheet_view.showGridLines = False
    widths(ws, {'A': 3, 'B': 26, 'C': 92, 'D': 18, 'E': 16})
    ws.merge_cells('B1:E1'); put(ws, 'B1', 'INSTRUCTIVO Nº 21 (ONAPRE, 2027) - FORMULACIÓN DEL PRESUPUESTO DEL MUNICIPIO', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('B2:E2')
    put(ws, 'B2', 'Libro armado a partir del PDF oficial (septiembre 2026). Cada dato se escribe UNA vez, en las celdas azules; lo demás se calcula.', font=F_NOTA, al=CEN, border=False)
    put(ws, 'D3', 'Se escribe', fill=AZUL, font=F_CAP, al=CEN); put(ws, 'E3', 'No aplica', fill=NEGRO, font=F_CAB, al=CEN)
    r = 5
    head(ws, r, 2, r, 3, 'ORDEN DE TRABAJO'); r += 1
    pasos = [('1. 2100', 'Datos del municipio: entidad, código, nombre y año. Encabezan todos los formularios.'),
             ('2. 2101', 'Texto de la política de financiamiento, de gastos y de cobertura.'),
             ('3. 2103', 'Índice de categorías: sectores, programas, proyectos, actividades (51 en adelante) y obras (01 a 49), con su unidad ejecutora.'),
             ('4. CATALOGO', 'Partidas que usará el municipio, con sus totales de genérica y específica.'),
             ('5. DISTRIBUCION', 'El gasto: una fila por categoría, partida y fuente de financiamiento. Si es transferencia, escriba el receptor.'),
             ('6. 2102', 'Ingresos: código, denominación, monto (columna D), fuente y código económico. Deben igualar al gasto, fuente por fuente.'),
             ('7. 2107 y 2108', 'Cargos y jubilados por género y montos de los tres años. El año presupuestado debe cuadrar con las partidas (cuadro al pie).'),
             ('8. 2111, 2112', 'Descripción de cada programa y sus metas (el costo de las metas debe sumar el gasto del programa).'),
             ('9. 2124, 2126', 'Entes y organismos con participación del municipio (el aporte sale solo del gasto).'),
             ('10. Revisar', 'Todas las verificaciones de abajo deben decir CUADRA.'),
             ('Se llenan solos', '2104, 2105, 2106, 2109, 2110, 2115, 2119, 2120, 2121 y 2127. En 2115, 2120 y 2121 se escribe el sector o programa a imprimir.'),
             ('Imprimir 2119-2121', 'Muestran solas las partidas con monto. El área de impresión viene ajustada al ejemplo: si su presupuesto tiene más líneas, '
              'amplíela en Diseño de página > Área de impresión (las filas vacías no tienen bordes).'),
             ('Formularios omitidos', '2113, 2114, 2116, 2117, 2118, 2122, 2123 y 2125 (la alcaldía no los usa). Se pueden agregar después.')]
    for t, d in pasos:
        put(ws, f'B{r}', t, font=F_B, al=WRAP); put(ws, f'C{r}', d, al=WRAP)
        ws.row_dimensions[r].height = 28
        r += 1
    r += 1
    head(ws, r, 2, r, 2, 'VERIFICACIÓN'); head(ws, r, 3, r, 3, 'QUÉ SE COMPRUEBA'); head(ws, r, 4, r, 4, 'DIFERENCIA / CASOS'); head(ws, r, 5, r, 5, 'ESTADO')
    r += 1; f0 = r
    for k, (desc, fo, kind) in enumerate(chk):
        put(ws, f'B{r}', f'Verificación {k+1}', font=F_B)
        put(ws, f'C{r}', desc, al=WRAP)
        put(ws, f'D{r}', '=ROUND(' + fo[1:] + ',2)', fmt=INT if kind == 'n' else NUM)
        put(ws, f'E{r}', f'=IF(ABS(D{r})<0.01,"CUADRA","REVISAR")', font=F_B, al=CEN)
        ws.row_dimensions[r].height = 26
        r += 1
    put(ws, f'C{r}', 'RESULTADO GENERAL', font=F_B)
    put(ws, f'E{r}', f'=IF(COUNTIF(E{f0}:E{r-1},"CUADRA")={len(chk)},"TODO CUADRA","HAY QUE REVISAR")', font=F_B, al=CEN)
    red = PatternFill('solid', fgColor='F8CBAD', bgColor='F8CBAD'); green = PatternFill('solid', fgColor='C6EFCE', bgColor='C6EFCE')
    ws.conditional_formatting.add(f'E{f0}:E{r}', FormulaRule(formula=[f'ISNUMBER(SEARCH("REVISAR",E{f0}))'], fill=red))
    ws.conditional_formatting.add(f'E{f0}:E{r}', FormulaRule(formula=[f'ISNUMBER(SEARCH("CUADRA",E{f0}))'], fill=green))
    ws.page_setup.orientation = 'portrait'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    for s in wb.worksheets:
        s.sheet_properties.tabColor = {'GUIA': 'C00000'}.get(s.title, '1F4E78' if s.title in (
            '2100', '2101', '2102', '2103', 'CATALOGO', 'DISTRIBUCION', '2107', '2108', '2111', '2112', '2124', '2126', 'CONVERSION') else '70AD47')
    return wb, len(chk), tf


for ex, out in ((True, OUT_EJ), (False, OUT_BL)):
    wb, n, tf = build(ex)
    wb.save(out)
    print('ok', out, 'verificaciones', n)
tot = sum(tf.values())
inv = sum(sum(d[6].values()) for d in DIST if d[5].startswith(('4.04', '4.07.03', '4.05.01')) or (d[3] not in ('', '00')))
print('total', tot, {k: v for k, v in tf.items()}, 'inversion', inv, round(inv / tot * 100, 2), '%')

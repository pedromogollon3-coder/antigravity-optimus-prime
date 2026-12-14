# -*- coding: utf-8 -*-
"""Biblioteca común para generar libros ONAPRE con openpyxl.

Uso típico en un generador:
    import sys; sys.path.insert(0, r'<ruta del skill>/scripts')
    from onapre_xlsx_lib import *
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = '2100'
    nombre(wb, 'PERIODO', "'2100'!$B$7")
    encabezado(ws2, 'TÍTULO DEL FORMULARIO', ncols=9)
    cap(ws, 'B7', 2027, fmt='0')                     # celda azul de captura
    put(ws, 'C9', '=' + sumifs("'DISTRIBUCION'", 'M', 6, 405, ('F', '"4.01.*"')), fmt=NUM)
    chk = Verificaciones(); chk.dif('Ingresos = gastos', "='2102'!C8-'DISTRIBUCION'!M406")
    hoja_guia(wb.create_sheet('GUIA', 0), 'TÍTULO', pasos, chk)

Ver references/patrones.md y el ejemplo completo en assets/ejemplo_instructivo21/build_i21.py.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

# ------------------------------------------------------------------ estilos
AZUL = PatternFill('solid', fgColor='BDD7EE')      # se escribe
CAB = PatternFill('solid', fgColor='1F4E78')       # encabezados y totales
BANDA = PatternFill('solid', fgColor='D9E1F2')     # subtotales
GRIS = PatternFill('solid', fgColor='F2F2F2')      # totales intermedios
NEGRO = PatternFill('solid', fgColor='595959')     # no aplica
VERDE = PatternFill('solid', fgColor='E2EFDA')
ROJO_CF = PatternFill('solid', fgColor='F8CBAD', bgColor='F8CBAD')
VERDE_CF = PatternFill('solid', fgColor='C6EFCE', bgColor='C6EFCE')
F_CAB = Font(bold=True, color='FFFFFF', size=9)
F_TIT = Font(bold=True, size=12, color='1F4E78')
F_B = Font(bold=True, size=9)
F_N = Font(size=9)
F_CAP = Font(size=9, color='1F3864')
F_NOTA = Font(italic=True, size=8, color='595959')
_th = Side(style='thin', color='A6A6A6')
BOX = Border(left=_th, right=_th, top=_th, bottom=_th)
WRAP = Alignment(wrap_text=True, vertical='center')
TOP = Alignment(wrap_text=True, vertical='top')
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
NUM = '#,##0.00;[Red]-#,##0.00;"-"'
NUMT = '#,##0.00;-#,##0.00;"-"'          # para fondos oscuros (sin rojo)
PCT = '0.00%;[Red]-0.00%;"-"'
INT = '#,##0;[Red]-#,##0;"-"'
TXT = '@'

# nombres que se rechazan como nombres definidos: Excel los acepta, pero se confunden con funciones al leer las fórmulas
NOMBRES_PROHIBIDOS = {'TRIM', 'SUM', 'MAX', 'MIN', 'INDEX', 'MATCH', 'ROUND', 'TEXT', 'DATE', 'YEAR', 'MONTH', 'DAY',
                      'VALUE', 'N', 'T', 'IF', 'AND', 'OR', 'NOT', 'LEFT', 'RIGHT', 'MID', 'LEN', 'FIND', 'TOTAL'}


# ------------------------------------------------------------------ celdas
def put(ws, ref, val, font=F_N, fill=None, fmt=None, al=None, border=True):
    """Escribe valor o fórmula con estilo. En fondo oscuro cambia el formato rojo por uno legible."""
    if fill is CAB and fmt in (NUM, PCT):
        fmt = NUMT if fmt == NUM else '0.00%;-0.00%;"-"'
    c = ws[ref]
    c.value = val
    c.font = font
    if fill: c.fill = fill
    if fmt: c.number_format = fmt
    if al: c.alignment = al
    if border: c.border = BOX
    return c


def cap(ws, ref, val=None, fmt=NUM, al=None):
    """Celda azul de captura (el usuario escribe aquí)."""
    return put(ws, ref, val, font=F_CAP, fill=AZUL, fmt=fmt, al=al)


def bloque_azul(ws, r1, c1, r2, c2, val=None, fmt=TXT, al=TOP):
    """Celda combinada grande de captura (textos)."""
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    cap(ws, f'{L(c1)}{r1}', val, fmt=fmt, al=al)
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            ws.cell(r, c).fill = AZUL; ws.cell(r, c).border = BOX


def head(ws, r1, c1, r2, c2, text):
    """Encabezado de tabla (combina si hace falta)."""
    if (r1, c1) != (r2, c2):
        ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            x = ws.cell(r, c); x.fill = CAB; x.font = F_CAB; x.alignment = CEN; x.border = BOX
    ws.cell(r1, c1).value = text


def widths(ws, d):
    for k, v in d.items():
        ws.column_dimensions[k].width = v


def nombre(wb, nom, ref):
    """Nombre definido seguro (evita los que chocan con funciones)."""
    if nom.upper() in NOMBRES_PROHIBIDOS:
        raise ValueError(f'El nombre {nom} se confunde con una función de Excel; use otro (p. ej. {nom}N)')
    wb.defined_names[nom] = DefinedName(nom, attr_text=ref)


def pagina(ws, landscape=True):
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = 'landscape' if landscape else 'portrait'
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def encabezado(ws, titulo, ncols, lineas=None, landscape=True, bolivares=True):
    """Filas 1-5: identificación (fórmulas con nombres definidos), título y '(EN BOLÍVARES)'.
    lineas: lista de 3 fórmulas para las filas 1-3. Por defecto, formato municipal (ENTIDAD, CODMUN, MUNICIPIO, PERIODO)."""
    lineas = lineas or ['="[1] ENTIDAD FEDERAL: "&ENTIDAD',
                        '="     CÓDIGO PRESUPUESTARIO Y NOMBRE DEL MUNICIPIO: "&CODMUN&" - "&MUNICIPIO',
                        '="[2] PERÍODO PRESUPUESTARIO: "&PERIODO']
    for i, f in enumerate(lineas[:3]):
        put(ws, f'A{i+1}', f, font=F_B, border=False)
    last = L(ncols)
    ws.merge_cells(f'A4:{last}4'); put(ws, 'A4', titulo, font=F_TIT, al=CEN, border=False)
    ws.row_dimensions[4].height = 30
    if bolivares:
        ws.merge_cells(f'A5:{last}5'); put(ws, 'A5', '(EN BOLÍVARES)', al=CEN, border=False)
    pagina(ws, landscape)


def pie(ws, row, forma, nota=None):
    put(ws, f'A{row}', f'FORMULARIO: {forma}', font=F_B, border=False)
    if nota:
        put(ws, f'A{row+1}', nota, font=F_NOTA, border=False)


def lista(ws, rango, opciones):
    """Validación de lista desplegable (opciones de menos de 255 caracteres en total)."""
    dv = DataValidation(type='list', formula1='"' + ','.join(opciones) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(rango)
    return dv


# ------------------------------------------------------------------ fórmulas reutilizables
def sumifs(hoja, col, f0, f1, *conds):
    """SUMIFS sobre un rango fijo de filas. conds = (columna, criterio-en-fórmula), p. ej. ('F', '"4.01.*"') o ('A', 'C$7')."""
    s = f'SUMIFS({hoja}!${col}${f0}:${col}${f1}'
    for c, k in conds:
        s += f',{hoja}!${c}${f0}:${c}${f1},{k}'
    return s + ')'


def F_RAIZ(c):
    """Raíz del código x.xx.xx.xx.xx en la celda c (quita los segmentos finales .00)."""
    return (f'=IF({c}="","",IF(RIGHT({c},9)=".00.00.00",LEFT({c},4),IF(RIGHT({c},6)=".00.00",LEFT({c},7),'
            f'IF(RIGHT({c},3)=".00",LEFT({c},10),{c}))))')


def F_TIPO(c, craiz, rango_codigos):
    """'T' si algún otro código cuelga de este; 'D' si es detalle. Resta 1 porque el código .00 se cuenta a sí mismo."""
    return f'=IF({c}="","",IF(COUNTIF({rango_codigos},{craiz}&".*")-IF({c}={craiz},0,1)>0,"T","D"))'


def F_CRITERIO(c, ctipo, craiz):
    return f'=IF({c}="","",IF({ctipo}="T",{craiz}&".*",{c}))'


def F_NUMERAR(cond, col, fila, fila_cabecera):
    """Correlativo 1,2,3… para filas que cumplen cond (para listas automáticas con MATCH/INDEX)."""
    return f'=IF({cond},MAX({col}${fila_cabecera}:{col}{fila-1})+1,"")'


def F_PREFIJO_MAS_LARGO(c, hoja, col_pref, col_val, f0, f1, si_no='SIN CONVERSIÓN'):
    """Valor de la tabla cuyo prefijo coincide más largo con c (tabla ordenada de general a específico)."""
    P = f'{hoja}!${col_pref}${f0}:${col_pref}${f1}'
    V = f'{hoja}!${col_val}${f0}:${col_val}${f1}'
    return f'=IF({c}="","",IFERROR(LOOKUP(2,1/(({P}<>"")*(LEFT({c},LEN({P}))={P})),{V}),"{si_no}"))'


def F_INDEX_TXT(hoja, col, f0, f1, fila_idx):
    """INDEX que devuelve texto vacío (no 0) cuando la celda está en blanco."""
    return f'INDEX({hoja}!${col}${f0}:${col}${f1},{fila_idx})&""'


def partir_codigo(ws, r, celda_codigo, cols='ABCD'):
    """Escribe PART/GEN/ESP/SUB-ESP a partir de un código completo x.xx.xx.xx.xx."""
    a, b, c, d = cols
    put(ws, f'{a}{r}', f'=IF({celda_codigo}="","",LEFT({celda_codigo},4))', al=CEN, fmt=TXT)
    put(ws, f'{b}{r}', f'=IF({celda_codigo}="","",MID({celda_codigo},6,2))', al=CEN, fmt=TXT)
    put(ws, f'{c}{r}', f'=IF({celda_codigo}="","",MID({celda_codigo},9,2))', al=CEN, fmt=TXT)
    put(ws, f'{d}{r}', f'=IF({celda_codigo}="","",MID({celda_codigo},12,2))', al=CEN, fmt=TXT)


def raiz_py(code):
    """Raíz en Python (para decidir totales cuando la lista es fija)."""
    s = code.split('.')
    while len(s) > 1 and s[-1].strip('0') == '':
        s.pop()
    return '.'.join(s)


def totales_fijos(codigos):
    """Conjunto de códigos que tienen hijos dentro de la lista (jerarquía fija conocida)."""
    rs = {c: raiz_py(c) for c in codigos}
    return {c for c in codigos if any(o != c and o.startswith(rs[c] + '.') for o in codigos)}


# ------------------------------------------------------------------ verificaciones y guía
class Verificaciones:
    """Acumula verificaciones: dif() espera diferencia 0; conteo() espera 0 casos."""
    def __init__(self):
        self.items = []

    def dif(self, texto, formula):
        self.items.append((texto, formula, 'd'))

    def conteo(self, texto, formula):
        self.items.append((texto, formula, 'n'))

    def __len__(self):
        return len(self.items)


def hoja_guia(ws, titulo, pasos, chk, subtitulo=None):
    """Hoja de guía: orden de trabajo + cuadro de verificaciones con CUADRA/REVISAR y resultado general.
    pasos: lista de (rótulo, descripción). Devuelve la fila del RESULTADO GENERAL."""
    ws.sheet_view.showGridLines = False
    widths(ws, {'A': 3, 'B': 26, 'C': 92, 'D': 18, 'E': 16})
    ws.merge_cells('B1:E1'); put(ws, 'B1', titulo, font=F_TIT, al=CEN, border=False)
    ws.merge_cells('B2:E2')
    put(ws, 'B2', subtitulo or 'Cada dato se escribe UNA vez, en las celdas azules; lo demás se calcula.', font=F_NOTA, al=CEN, border=False)
    put(ws, 'D3', 'Se escribe', fill=AZUL, font=F_CAP, al=CEN); put(ws, 'E3', 'No aplica', fill=NEGRO, font=F_CAB, al=CEN)
    r = 5
    head(ws, r, 2, r, 3, 'ORDEN DE TRABAJO'); r += 1
    for t, d in pasos:
        put(ws, f'B{r}', t, font=F_B, al=WRAP); put(ws, f'C{r}', d, al=WRAP)
        ws.row_dimensions[r].height = 28; r += 1
    r += 1
    head(ws, r, 2, r, 2, 'VERIFICACIÓN'); head(ws, r, 3, r, 3, 'QUÉ SE COMPRUEBA')
    head(ws, r, 4, r, 4, 'DIFERENCIA / CASOS'); head(ws, r, 5, r, 5, 'ESTADO')
    r += 1; f0 = r
    for k, (desc, fo, kind) in enumerate(chk.items):
        put(ws, f'B{r}', f'Verificación {k+1}', font=F_B)
        put(ws, f'C{r}', desc, al=WRAP)
        put(ws, f'D{r}', '=ROUND(' + fo.lstrip('=') + ',2)', fmt=INT if kind == 'n' else NUM)
        put(ws, f'E{r}', f'=IF(ABS(D{r})<0.01,"CUADRA","REVISAR")', font=F_B, al=CEN)
        ws.row_dimensions[r].height = 26; r += 1
    put(ws, f'C{r}', 'RESULTADO GENERAL', font=F_B)
    put(ws, f'E{r}', f'=IF(COUNTIF(E{f0}:E{r-1},"CUADRA")={len(chk)},"TODO CUADRA","HAY QUE REVISAR")', font=F_B, al=CEN)
    ws.conditional_formatting.add(f'E{f0}:E{r}', FormulaRule(formula=[f'ISNUMBER(SEARCH("REVISAR",E{f0}))'], fill=ROJO_CF))
    ws.conditional_formatting.add(f'E{f0}:E{r}', FormulaRule(formula=[f'ISNUMBER(SEARCH("CUADRA",E{f0}))'], fill=VERDE_CF))
    pagina(ws, landscape=False)
    return r


def colorear_pestanas(wb, captura, color_cap='1F4E78', color_calc='70AD47', color_guia='C00000'):
    for s in wb.worksheets:
        s.sheet_properties.tabColor = color_guia if s.title.upper().startswith('GUIA') else (color_cap if s.title in captura else color_calc)


def repartir(total, pesos, redondeo=-3):
    """Reparte total según pesos {clave: peso}; la última clave absorbe el redondeo (para ejemplos que cuadran)."""
    ks = list(pesos); out = {}; acc = 0
    for k in ks[:-1]:
        out[k] = round(total * pesos[k], redondeo); acc += out[k]
    out[ks[-1]] = round(total - acc, 2)
    return out


def revisar_formulas(wb):
    """Llamar antes de wb.save(): devuelve las celdas con llaves de plantilla sin reemplazar dentro de una fórmula,
    que hacen que Excel no abra el archivo."""
    malas = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and v.startswith('=') and ('{' in v or '}' in v):
                    malas.append(f"{ws.title}!{c.coordinate}: {v[:80]}")
    return malas

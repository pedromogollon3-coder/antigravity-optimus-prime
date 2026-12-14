# -*- coding: utf-8 -*-
"""Libro del Instructivo Nº 4 (ONAPRE 2027): formulación del presupuesto de los entes descentralizados
sin fines empresariales (formularios 0401 a 0422). Captura única: celdas azules.
Uso: python -I build_i04.py <carpeta_datos> <salida_ejemplo.xlsx> <salida_blanco.xlsx>
carpeta_datos debe tener: c0420.json, balance.json, resultados.json, caja.json, inversiones.json y catalogo_partidas.json"""
import sys, os, json, re, datetime
sys.path.insert(0, os.path.expanduser('~/.claude/skills/excel-desde-instructivo-onapre/scripts'))
from onapre_xlsx_lib import *
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import conversion_oficial as CO

DAT, OUT_EJ, OUT_BL = sys.argv[1:4]
J = lambda n: json.load(open(os.path.join(DAT, n), encoding='utf-8'))
C0420, BAL, ERL, CAJA, INVL, CLAS = J('c0420.json'), J('balance.json'), J('resultados.json'), J('caja.json'), J('inversiones.json'), J('clasificador_2025.json')
CONV, CONV_AVISOS = CO.tabla_conversion([x[0] for x in C0420 if x[0]])
CONV_HOJAS = CO.hojas_formulario([x[0] for x in C0420 if x[0]])
CV1 = CO.fila_final(CONV)
EGR = [x for x in CLAS if x[0].startswith('4') and x[0] != '4.00.00.00.00']
RAM = [x for x in CLAS if x[0].startswith('3') and x[0] != '3.00.00.00.00']
CATNOM = dict(EGR)

M = 1_000_000
Q = ['TRIMESTRE I', 'TRIMESTRE II', 'TRIMESTRE III', 'TRIMESTRE IV']
FUENTES = [('Ingresos propios', 'F'), ('República - endeudamiento', 'G'), ('República - otras', 'H'),
           ('Entes descentralizados', 'I'), ('Distrito Capital / Territorio Insular', 'J'), ('Otras', 'K'), ('Fuentes financieras', 'L')]
FN = [f for f, _ in FUENTES]
FC = dict(FUENTES)
IP, RE, RO, EN, DC, OT, FF = FN
DS, CT, CA, R9 = "'DISTRIBUCION'", "'CATALOGO'", "'CATEGORIAS'", "'0409'"
D0, D1 = 6, 405            # filas de DISTRIBUCION
C0, C1 = 6, 6 + len(EGR) + 40 - 1   # CATALOGO: clasificador completo + filas para agregar
NRAM = len(RAM) + 20
NFORM = 300                # filas del 0410 (partidas con monto)
RM = "'RAMOS'"
K0, K1 = 6, 55             # filas de CATEGORIAS
I0, I1 = 10, 109           # filas de captura de 0409
DQ = ['Q', 'R', 'S', 'T']  # trimestres en DISTRIBUCION
RQ = ['M', 'N', 'O', 'P']  # trimestres (captura) en 0409
PARTS = [('4.01', 'GASTOS DE PERSONAL'), ('4.02', 'MATERIALES, SUMINISTROS Y MERCANCÍAS'), ('4.03', 'SERVICIOS NO PERSONALES'),
         ('4.04', 'ACTIVOS REALES'), ('4.05', 'ACTIVOS FINANCIEROS'), ('4.06', 'GASTOS DE DEFENSA Y SEGURIDAD DEL ESTADO'),
         ('4.07', 'TRANSFERENCIAS Y DONACIONES'), ('4.08', 'OTROS GASTOS'), ('4.11', 'DISMINUCIÓN DE PASIVOS'), ('4.12', 'DISMINUCIÓN DE PATRIMONIO')]
LINEAS = ['="(1) CÓDIGO PRESUPUESTARIO Y DENOMINACIÓN DEL ENTE: "&CODENTE&" - "&ENTE', '="ÓRGANO DE ADSCRIPCIÓN: "&ORGANO',
          '="PERÍODO PRESUPUESTARIO: "&PERIODO']


def enc(ws, titulo, ncols, **kw):
    encabezado(ws, titulo, ncols, lineas=LINEAS, **kw)


def SD(col, *conds):
    return sumifs(DS, col, D0, D1, *conds)


def SI(col, *conds):
    """Suma en la captura de 0409, sólo filas de detalle."""
    return sumifs(R9, col, I0, I1, ('T', '"D"'), *conds)


# ================================================================== datos de ejemplo
EJ01 = dict(cod='0123', ente='FUNDACIÓN PARA EL DESARROLLO DEPORTIVO (EJEMPLO)', organo='MINISTERIO DEL PODER POPULAR PARA LA JUVENTUD Y EL DEPORTE',
            periodo=2027, razon='FUNDACIÓN PARA EL DESARROLLO DEPORTIVO', sector='Servicios de recreación y deporte', rif='G-00000000-0',
            base='Decreto de creación Nº (indicar) - Gaceta Oficial Nº (indicar) de fecha (indicar)', forma='Fundación del Estado', inicio=2010,
            actividad='Promover la masificación del deporte y la formación de atletas de alto rendimiento.',
            mision='Garantizar el acceso de la población a la práctica deportiva y recreativa.',
            vision='Ser la institución de referencia en el desarrollo deportivo comunal del país.',
            domicilio='Av. (indicar), edificio (indicar)', ciudad='Caracas', edo='Distrito Capital / Libertador', tel='(0212) 000.00.00',
            web='www.ejemplo.gob.ve', fax='(0212) 000.00.01', postal='1010')
CATEG = [  # tipo, codigo, denominacion, inicio, fin, unidad, cantidad, F, M, responsable, objetivo historico, multianual, acumulado, siguiente, posteriores
    ('P', '125834', 'Construcción y dotación del polideportivo comunal', datetime.datetime(2026, 1, 1), datetime.datetime(2028, 12, 31),
     'Obra', 1, None, None, 'Gerencia de Infraestructura', 'II', 'S', 120 * M, 150 * M, 0),
    ('P', '125835', 'Formación de atletas de alto rendimiento', datetime.datetime(2027, 1, 1), datetime.datetime(2027, 12, 31),
     'Atleta', 500, 240, 260, 'Gerencia Técnica Deportiva', 'II', 'N', None, None, None),
    ('AC', '01', 'Dirección y coordinación de los gastos de los trabajadores y trabajadoras') + (None,) * 12,
    ('AC', '02', 'Gestión administrativa') + (None,) * 12,
    ('AC', '03', 'Previsión y protección social') + (None,) * 12,
    ('AC', '07', 'Protección y atención integral a las familias y personas en los refugios en caso de emergencias o desastres') + (None,) * 12,
]
IND = 'INSTITUTO NACIONAL DE DEPORTES (IND)'
BECAS = 'ATLETAS BECADOS DEL PROGRAMA DE ALTO RENDIMIENTO'
# (tipo, codigo, partida, {fuente: monto}, (pT1, pT2, pT3) o None = 25 % c/u, receptor)
DIST = [
    ('AC', '01', '4.01.01.36.00', {RO: 18 * M}, None, ''), ('AC', '01', '4.01.01.01.00', {RO: 60 * M}, None, ''),
    ('AC', '01', '4.01.01.10.00', {RO: 14 * M}, None, ''), ('AC', '01', '4.01.01.18.01', {IP: 9 * M}, None, ''),
    ('AC', '01', '4.01.02.01.00', {RO: 12 * M}, None, ''), ('AC', '01', '4.01.02.07.00', {RO: 3 * M}, None, ''),
    ('AC', '01', '4.01.02.03.00', {RO: 2 * M}, None, ''), ('AC', '01', '4.01.03.08.00', {RO: 4 * M}, None, ''),
    ('AC', '01', '4.01.05.01.00', {RO: 25 * M}, (0, 0, 0), ''), ('AC', '01', '4.01.05.03.00', {RO: 8 * M}, (0, 0, 1), ''),
    ('AC', '01', '4.01.06.01.00', {RO: 7 * M}, None, ''),
    ('AC', '02', '4.02.01.01.00', {IP: 6 * M}, None, ''), ('AC', '02', '4.02.10.05.00', {OT: 4 * M}, None, ''),
    ('AC', '02', '4.03.04.01.00', {OT: 5 * M}, None, ''), ('AC', '02', '4.03.11.07.00', {OT: 3 * M}, None, ''),
    ('AC', '02', '4.03.18.01.00', {OT: 2 * M}, None, ''), ('AC', '02', '4.04.09.02.00', {IP: 6 * M}, (0.5, 0.5, 0), ''),
    ('AC', '02', '4.07.01.03.02', {EN: 5 * M}, None, IND),
    ('AC', '03', '4.07.01.01.02', {RO: 20 * M}, None, ''), ('AC', '03', '4.07.01.01.13', {RO: 5 * M}, (0, 0, 0), ''),
    ('AC', '03', '4.07.01.01.01', {RO: 8 * M}, None, ''), ('AC', '03', '4.07.01.01.09', {RO: 2 * M}, (0, 0, 0), ''),
    ('P', '125834', '4.04.02.01.00', {RE: 150 * M, RO: 30 * M}, (0.1, 0.3, 0.4), ''),
    ('P', '125834', '4.03.18.01.00', {RO: 28.8 * M}, (0.1, 0.3, 0.4), ''),
    ('P', '125834', '4.04.09.01.00', {FF: 10 * M}, (0, 0, 0), ''),
    ('P', '125835', '4.01.01.18.01', {IP: 12 * M}, None, ''), ('P', '125835', '4.02.03.02.00', {EN: 8 * M}, (1, 0, 0), ''),
    ('P', '125835', '4.07.01.02.01', {RO: 15 * M}, None, BECAS),
]
EXTRA_NOM = {'4.01.01.18.00': 'REMUNERACIONES AL PERSONAL CONTRATADO', '4.01.01.18.01': 'Remuneraciones al personal contratado a tiempo determinado',
             '4.01.02.00.00': 'COMPENSACIONES PREVISTAS EN LAS ESCALAS DE SUELDOS Y SALARIOS',
             '4.01.02.01.00': 'Compensaciones previstas en las escalas de sueldos al personal empleado fijo a tiempo completo',
             '4.01.02.03.00': 'Compensaciones previstas en las escalas de salarios al personal obrero fijo a tiempo completo',
             '4.01.02.07.00': 'Compensaciones previstas en las escalas de sueldos del personal de alto nivel y de dirección',
             '4.01.05.03.00': 'Bono vacacional a empleados', '4.04.02.01.00': 'Conservación, ampliaciones y mejoras mayores de obras en bienes del dominio público',
             '4.04.09.01.00': 'Mobiliario y equipos de oficina', '4.07.01.01.00': 'TRANSFERENCIAS CORRIENTES INTERNAS AL SECTOR PRIVADO',
             '4.07.01.01.13': 'Aguinaldos al personal empleado, obrero y militar jubilado', '4.07.01.03.00': 'TRANSFERENCIAS CORRIENTES INTERNAS AL SECTOR PÚBLICO',
             '4.07.01.03.02': 'Transferencias corrientes a entes descentralizados sin fines empresariales'}


def nomp(c):
    n = CATNOM.get(c) or EXTRA_NOM.get(c)
    if not n:
        raise KeyError(c)
    return re.sub(r'\s+', ' ', n).strip()


def catalogo():
    usados = sorted({d[2] for d in DIST}); todos = set(usados)
    for c in usados:
        s = c.split('.')
        for k in (1, 2, 3):
            todos.add('.'.join(s[:k + 1] + ['00'] * (4 - k)))
    return [(c, nomp(c)) for c in sorted(todos)]


def tot_partida(pref):
    return sum(sum(d[3].values()) for d in DIST if d[2].startswith(pref))


def r3(x):
    return round(x, -3)


# ingresos: codigo, denominacion, fuente, codigo economico, otorgante, (pT1..pT4), monto anual
def ingresos():
    tf = {f: 0.0 for f in FN}
    for d in DIST:
        for f, v in d[3].items():
            tf[f] += v
    cap_rep = 58.8 * M                                 # transferencia de capital de la República (otras) para el proyecto
    rows = [
        ('3.01.00.00.00', '', None, None, None, None, None, ''),
        ('3.01.09.00.00', '', None, None, None, None, None, ''),
        ('3.01.09.99.00', '', IP, '1.1.1.2.3.9.00.00.0', None, (0.25,) * 4, tf[IP] - 3 * M, 'uso de instalaciones deportivas'),
        ('3.01.10.00.00', '', None, None, None, None, None, ''),
        ('3.01.10.04.00', '', None, None, None, None, None, ''),
        ('3.01.10.04.01', '', IP, '1.1.1.2.5.1.01.03.0', None, (0.25,) * 4, 3 * M, ''),
        ('3.05.00.00.00', '', None, None, None, None, None, ''),
        ('3.05.01.00.00', '', None, None, None, None, None, ''),
        ('3.05.01.03.00', '', None, None, None, None, None, ''),
        ('3.05.01.03.01', '', RO, '1.1.1.2.6.2.01.01.0', 'MINISTERIO DEL PODER POPULAR PARA LA JUVENTUD Y EL DEPORTE', (0.25,) * 4, tf[RO] - cap_rep, ''),
        ('3.05.01.03.02', '', EN, '1.1.1.2.6.2.01.02.0', 'INSTITUTO NACIONAL DE DEPORTES (IND)', (0.25,) * 4, tf[EN], ''),
        ('3.05.01.03.08', '', OT, '1.1.1.2.6.2.01.08.0', 'GOBERNACIÓN DEL ESTADO (indicar)', (0.25,) * 4, tf[OT], ''),
        ('3.05.02.00.00', '', None, None, None, None, None, ''),
        ('3.05.02.03.00', '', None, None, None, None, None, ''),
        ('3.05.02.03.01', '', RE, '1.1.3.0.2.2.01.01.0', 'MINISTERIO DEL PODER POPULAR PARA LA JUVENTUD Y EL DEPORTE', (0.15, 0.35, 0.35, 0.15), tf[RE], 'proyecto por endeudamiento'),
        ('3.05.02.03.01', '', RO, '1.1.3.0.2.2.01.01.0', 'MINISTERIO DEL PODER POPULAR PARA LA JUVENTUD Y EL DEPORTE', (0.15, 0.35, 0.35, 0.15), cap_rep, 'otras'),
        ('3.11.00.00.00', '', None, None, None, None, None, ''),
        ('3.11.02.00.00', '', None, None, None, None, None, ''),
        ('3.11.02.99.00', '', FF, '1.2.1.0.9.2.09.00.0', None, (1, 0, 0, 0), tf[FF], ''),
    ]
    return rows


def trimestres(total, p):
    q = [r3(total * x) for x in p[:3]]
    return q + [round(total - sum(q), 2)]


# ================================================================== libro
def build(ex):
    wb = openpyxl.Workbook()
    gu = wb.active; gu.title = 'GUIA'
    orden = ['0401', '0402', 'CATEGORIAS', 'CATALOGO', 'RAMOS', 'DISTRIBUCION', '0403', '0404', '0405', '0406', '0407', '0408', '0409', '0410',
             '0411', '0412', '0413', '0414', '0415', '0416', '0417', '0418', '0419', 'CONVERSION', '0420', '0421', '0422']
    sh = {h: wb.create_sheet(h) for h in orden}
    chk = Verificaciones()
    ING = ingresos()
    E = EJ01 if ex else {k: None for k in EJ01}

    # -------------------------------------------------------------- 0401
    ws = sh['0401']; pagina(ws, landscape=False)
    widths(ws, {'A': 40, 'B': 36, 'C': 34, 'D': 24})
    ws.merge_cells('A1:D1'); put(ws, 'A1', 'IDENTIFICACIÓN DEL ENTE', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:D2'); put(ws, 'A2', 'Escriba sólo en las celdas azules. Estos datos encabezan todos los formularios.', font=F_NOTA, al=CEN, border=False)
    campos = [(4, '(1) CÓDIGO PRESUPUESTARIO DEL ENTE:', 'cod', TXT), (5, 'DENOMINACIÓN DEL ENTE:', 'ente', TXT), (6, 'ÓRGANO DE ADSCRIPCIÓN:', 'organo', TXT),
              (7, 'PERÍODO PRESUPUESTARIO (año):', 'periodo', '0'), (8, '(2) RAZÓN SOCIAL:', 'razon', TXT), (9, '(3) SECTOR:', 'sector', TXT),
              (10, '(4) RIF:', 'rif', TXT), (11, '(5) BASE LEGAL DE CREACIÓN Y MODIFICACIONES:', 'base', TXT), (12, '(6) FORMA JURÍDICA:', 'forma', TXT),
              (13, '(7) AÑO DE INICIO DE OPERACIONES:', 'inicio', '0'), (14, '(8) ACTIVIDAD PRINCIPAL:', 'actividad', TXT),
              (15, '(9) MISIÓN:', 'mision', TXT), (16, '(10) VISIÓN:', 'vision', TXT)]
    for r, lab, k, fmt in campos:
        put(ws, f'A{r}', lab, font=F_B); ws.merge_cells(f'B{r}:D{r}'); cap(ws, f'B{r}', E[k], fmt=fmt, al=WRAP)
        for c in 'CD': ws[f'{c}{r}'].fill = AZUL; ws[f'{c}{r}'].border = BOX
        if r >= 14: ws.row_dimensions[r].height = 30
    nombre(wb, 'CODENTE', "'0401'!$B$4"); nombre(wb, 'ENTE', "'0401'!$B$5"); nombre(wb, 'ORGANO', "'0401'!$B$6"); nombre(wb, 'PERIODO', "'0401'!$B$7")
    head(ws, 18, 1, 18, 4, '(11) DOMICILIO LEGAL')
    for i, (lab, k) in enumerate([('DIRECCIÓN:', 'domicilio'), ('CIUDAD:', 'ciudad'), ('ESTADO / MUNICIPIO:', 'edo'), ('TELÉFONOS:', 'tel'),
                                  ('PÁGINA WEB:', 'web'), ('FAX:', 'fax'), ('CÓDIGO POSTAL:', 'postal')]):
        r = 19 + i; put(ws, f'A{r}', lab, font=F_B); ws.merge_cells(f'B{r}:D{r}'); cap(ws, f'B{r}', E[k], fmt=TXT)
        for c in 'CD': ws[f'{c}{r}'].fill = AZUL; ws[f'{c}{r}'].border = BOX
    head(ws, 27, 1, 27, 1, '(12) DIRECTORES / RESPONSABLES'); head(ws, 27, 2, 27, 3, '(13) NOMBRE Y DIRECCIÓN ELECTRÓNICA'); head(ws, 27, 4, 27, 4, '(14) TELÉFONO FIJO Y MÓVIL')
    for i, d in enumerate(['Presidente de la Institución', 'Director General de Planificación y Presupuesto', 'Director de Planificación', 'Director de Presupuesto',
                           'Director de Administración y/o Finanzas', 'Director de Recursos Humanos', 'Analistas Responsables del Presupuesto']):
        r = 28 + i; put(ws, f'A{r}', d, font=F_B); cap(ws, f'B{r}', '(Nombre y apellido)' if ex else None, fmt=TXT); cap(ws, f'C{r}', None, fmt=TXT); cap(ws, f'D{r}', None, fmt=TXT)
    pie(ws, 36, '0401', 'NOTA: anexar la Estructura Organizativa (Organigrama) vigente aprobada por el Ministerio del Poder Popular de Planificación.')

    # -------------------------------------------------------------- 0402
    ws = sh['0402']; enc(ws, 'POLÍTICA PRESUPUESTARIA Y FINANCIERA', 8, landscape=False, bolivares=False)
    widths(ws, {c: 14 for c in 'ABCDEFGH'})
    put(ws, 'A6', '(2) DESCRIPCIÓN DE LA:', font=F_B, border=False)
    txt = {'POLÍTICA FINANCIERA:': 'Los recursos provienen principalmente de las transferencias de la República (corrientes y de capital, éstas en parte por endeudamiento), '
           'de los ingresos propios por uso de instalaciones y de la recuperación de cuentas por cobrar.',
           'POLÍTICA DE EGRESOS (gastos de funcionamiento, otros gastos corrientes, inversión - transferencias, otros):': 'Los gastos de funcionamiento se mantienen en lo indispensable; '
           'la inversión se concentra en el polideportivo comunal y las transferencias en las becas a atletas.',
           'COBERTURA DE LOS SERVICIOS A PRESTAR:': 'Se atenderá a 500 atletas de alto rendimiento y a las comunidades del área de influencia del polideportivo.'}
    r = 7
    for t, v in txt.items():
        ws.merge_cells(f'A{r}:H{r}'); put(ws, f'A{r}', t, font=F_B, fill=BANDA, al=WRAP); ws.row_dimensions[r].height = 28; r += 1
        bloque_azul(ws, r, 1, r + 5, 8, v if ex else None); r += 7
    pie(ws, r + 1, '0402')

    # -------------------------------------------------------------- CATEGORIAS
    ws = sh['CATEGORIAS']; pagina(ws)
    ws.merge_cells('A1:O1'); put(ws, 'A1', 'PROYECTOS Y ACCIONES CENTRALIZADAS DEL ENTE (captura)', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:O3')
    put(ws, 'A2', 'Una fila por proyecto (tipo P, código Sipes) y por acción centralizada (tipo AC: 01, 02, 03, 07 u otra aprobada por la Onapre). '
        'De aquí salen las filas de los formularios 0405, 0406 y 0408. Las columnas M a O sólo para proyectos de ejecución multianual.', font=F_NOTA, al=WRAP, border=False)
    hd = ['TIPO (P / AC)', 'CÓDIGO', 'DENOMINACIÓN', 'FECHA DE INICIO', 'FECHA DE CULMINACIÓN', 'UNIDAD DE MEDIDA DE LA META', 'CANTIDAD', 'FEMENINO', 'MASCULINO',
          'RESPONSABLE DE LA EJECUCIÓN', 'OBJETIVO HISTÓRICO', 'MULTIANUAL (S/N)', 'ACUMULADO AL 31/12 DEL AÑO ANTERIOR', 'AÑO SIGUIENTE AL PRESUPUESTADO', 'AÑOS POSTERIORES',
          'CLAVE', 'Nº PROY.', 'Nº AC', 'Nº MULTIANUAL']
    for j, t in enumerate(hd): head(ws, 5, 1 + j, 5, 1 + j, t)
    ws.row_dimensions[5].height = 44
    widths(ws, {'A': 7, 'B': 10, 'C': 50, 'D': 12, 'E': 12, 'F': 14, 'G': 10, 'H': 10, 'I': 10, 'J': 26, 'K': 10, 'L': 10, 'M': 16, 'N': 16, 'O': 14, 'P': 12, 'Q': 7, 'R': 7, 'S': 7})
    lista(ws, f'A{K0}:A{K1}', ['P', 'AC']); lista(ws, f'L{K0}:L{K1}', ['S', 'N'])
    for k in range(K1 - K0 + 1):
        r = K0 + k
        row = CATEG[k] if k < len(CATEG) and (ex or CATEG[k][0] == 'AC') else None
        fm = [TXT, TXT, TXT, 'dd/mm/yyyy', 'dd/mm/yyyy', TXT, INT, INT, INT, TXT, TXT, TXT, NUM, NUM, NUM]
        for j in range(15):
            v = row[j] if row and j < len(row) else None
            cap(ws, f'{L(1+j)}{r}', v, fmt=fm[j], al=WRAP if j in (2, 9) else CEN)
        put(ws, f'P{r}', f'=IF(B{r}="","",A{r}&"|"&B{r})', font=F_NOTA)
        put(ws, f'Q{r}', F_NUMERAR(f'A{r}="P"', 'Q', r, 5), font=F_NOTA, al=CEN)
        put(ws, f'R{r}', F_NUMERAR(f'A{r}="AC"', 'R', r, 5), font=F_NOTA, al=CEN)
        put(ws, f'S{r}', F_NUMERAR(f'AND(A{r}="P",L{r}="S")', 'S', r, 5), font=F_NOTA, al=CEN)
    ws.freeze_panes = 'C6'

    # -------------------------------------------------------------- CATALOGO (clasificador oficial completo de egresos)
    ws = sh['CATALOGO']; pagina(ws)
    ws.merge_cells('A1:J1'); put(ws, 'A1', 'CATÁLOGO DE PARTIDAS DE EGRESOS (CLASIFICADOR ONAPRE 2025), CON AÑO REAL Y ÚLTIMO AÑO ESTIMADO', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:J3')
    put(ws, 'A2', 'Están todas las partidas del Clasificador Presupuestario de Recursos y Egresos 2025. Escriba el año real y el último estimado sólo en las filas '
        'azules (detalle) de las partidas que usa; el año presupuestado se escribe en DISTRIBUCION. Las filas en verde son las que tienen monto. '
        'Al final hay filas azules por si se necesita una partida nueva. Use el filtro de la fila 5 para ver sólo las usadas.', font=F_NOTA, al=WRAP, border=False)
    for j, t in enumerate(['CÓDIGO', 'DENOMINACIÓN', 'AÑO REAL', 'ÚLTIMO AÑO ESTIMADO', 'TIPO', 'RAÍZ', 'CRITERIO', 'PRESUPUESTADO (DISTRIBUCION)', 'USADA', 'Nº 0410']):
        head(ws, 5, 1 + j, 5, 1 + j, t)
    ws.row_dimensions[5].height = 30
    widths(ws, {'A': 16, 'B': 76, 'C': 16, 'D': 16, 'E': 6, 'F': 13, 'G': 15, 'H': 17, 'I': 7, 'J': 7})
    TOTS = totales_fijos([c for c, _ in EGR])
    cat_real = {}; cat_est = {}
    if ex:
        for d in DIST:
            cat_real[d[2]] = r3(tot_partida(d[2]) * 0.6); cat_est[d[2]] = r3(tot_partida(d[2]) * 0.85)
    for k in range(C1 - C0 + 1):
        r = C0 + k
        if k < len(EGR):
            c, nm = EGR[k]
            put(ws, f'A{r}', c, fmt=TXT); put(ws, f'B{r}', nm)
            if c in TOTS:
                put(ws, f'C{r}', None, fill=GRIS); put(ws, f'D{r}', None, fill=GRIS)
            else:
                cap(ws, f'C{r}', cat_real.get(c)); cap(ws, f'D{r}', cat_est.get(c))
        else:
            for col in 'ABCD': cap(ws, f'{col}{r}', None, fmt=TXT if col in 'AB' else NUM)
        put(ws, f'F{r}', F_RAIZ(f'A{r}'), font=F_NOTA); put(ws, f'E{r}', F_TIPO(f'A{r}', f'F{r}', f'$A${C0}:$A${C1}'), font=F_NOTA, al=CEN)
        put(ws, f'G{r}', F_CRITERIO(f'A{r}', f'E{r}', f'F{r}'), font=F_NOTA)
        put(ws, f'H{r}', f'=IF(A{r}="",0,{SD("M", ("D", f"G{r}"))})', fmt=NUM)
        sc_ = lambda col: sumifs(CT, col, C0, C1, ('E', '"D"'), ('A', f'G{r}'))
        put(ws, f'I{r}', f'=IF(A{r}="","",IF(OR(H{r}<>0,{sc_("C")}<>0,{sc_("D")}<>0),"SÍ",""))', font=F_NOTA, al=CEN)
        uso10 = f"IF('0410'!$C$7=\"\",I{r}=\"SÍ\",{SD('M', ('D', f'G{r}'), ('A', chr(39)+'0410'+chr(39)+'!$C$7'), ('B', chr(39)+'0410'+chr(39)+'!$C$8'))}<>0)"
        put(ws, f'J{r}', f'=IF(AND(A{r}<>"",{uso10}),MAX(J$5:J{r-1})+1,"")', font=F_NOTA, al=CEN)
    ws.conditional_formatting.add(f'A{C0}:B{C1}', FormulaRule(formula=[f'$E{C0}="T"'], font=Font(bold=True, size=9)))
    ws.conditional_formatting.add(f'A{C0}:B{C1}', FormulaRule(formula=[f'$I{C0}="SÍ"'], fill=VERDE))
    ws.freeze_panes = 'C6'; ws.auto_filter.ref = f'A5:J{C1}'
    chk.conteo('CATÁLOGO: no hay montos de año real o estimado en filas de total',
               f'=SUMPRODUCT(({CT}!$E${C0}:$E${C1}="T")*(({CT}!$C${C0}:$C${C1}<>0)+({CT}!$D${C0}:$D${C1}<>0)))')

    # -------------------------------------------------------------- RAMOS (clasificador oficial de recursos)
    ws = sh['RAMOS']; pagina(ws)
    ws.merge_cells('A1:C1'); put(ws, 'A1', 'RAMOS DE RECURSOS - CLASIFICADOR PRESUPUESTARIO ONAPRE 2025', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:C3')
    put(ws, 'A2', 'Todos los ramos de recursos del clasificador. En la Forma 0409 basta con escribir el código: la denominación sale de aquí. '
        'Al final hay filas azules por si se necesita un ramo nuevo.', font=F_NOTA, al=WRAP, border=False)
    for j, t in enumerate(['CÓDIGO', 'DENOMINACIÓN', 'USADO EN 0409']): head(ws, 5, 1 + j, 5, 1 + j, t)
    widths(ws, {'A': 16, 'B': 90, 'C': 10})
    for k in range(NRAM):
        r = 6 + k
        if k < len(RAM):
            put(ws, f'A{r}', RAM[k][0], fmt=TXT); put(ws, f'B{r}', RAM[k][1])
        else:
            cap(ws, f'A{r}', None, fmt=TXT); cap(ws, f'B{r}', None, fmt=TXT)
        put(ws, f'C{r}', f'=IF(A{r}="","",IF(COUNTIF({R9}!$A${I0}:$A${I1},A{r})>0,"SÍ",""))', font=F_NOTA, al=CEN)
    ws.conditional_formatting.add(f'A6:C{5+NRAM}', FormulaRule(formula=['$C6="SÍ"'], fill=VERDE))
    ws.freeze_panes = 'A6'; ws.auto_filter.ref = f'A5:C{5+NRAM}'

    def SC(col, crit):
        return sumifs(CT, col, C0, C1, ('E', '"D"'), ('A', crit))

    # -------------------------------------------------------------- DISTRIBUCION
    ws = sh['DISTRIBUCION']; pagina(ws)
    ws.merge_cells('A1:V1'); put(ws, 'A1', 'DISTRIBUCIÓN DEL GASTO DEL AÑO PRESUPUESTADO (captura única del gasto)', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A2:V3')
    put(ws, 'A2', 'Una fila por crédito: estructura (P = proyecto con su código Sipes, AC = acción centralizada), partida del CATÁLOGO y monto por fuente. '
        'Trimestres: escriba el % del I, II y III trimestre (el IV es el resto); si los deja en blanco se reparte 25 % por trimestre. '
        'Receptor: nombre del ente, institución o persona cuando la partida es una transferencia o un aporte (formularios 0412 y 0413).', font=F_NOTA, al=WRAP, border=False)
    ws.row_dimensions[2].height = 24; ws.row_dimensions[3].height = 24
    hd = ['TIPO', 'CÓDIGO', 'ACCIÓN ESPECÍFICA', 'PARTIDA', 'DENOMINACIÓN (del catálogo)'] + [f.upper() for f in FN] + \
         ['TOTAL', '% I TRIM.', '% II TRIM.', '% III TRIM.', 'I TRIM.', 'II TRIM.', 'III TRIM.', 'IV TRIM.', 'RECEPTOR', 'OBSERVACIONES', 'CLAVE', 'CÓDIGO ECONÓMICO', 'Nº 0412', 'Nº 0413']
    for j, t in enumerate(hd): head(ws, 5, 1 + j, 5, 1 + j, t)
    ws.row_dimensions[5].height = 44
    widths(ws, {'A': 6, 'B': 9, 'C': 9, 'D': 14, 'E': 40, 'F': 14, 'G': 14, 'H': 14, 'I': 14, 'J': 14, 'K': 14, 'L': 14, 'M': 15, 'N': 8, 'O': 8, 'P': 8,
                'Q': 14, 'R': 14, 'S': 14, 'T': 14, 'U': 34, 'V': 24, 'W': 12, 'X': 18, 'Y': 7, 'Z': 7})
    lista(ws, f'A{D0}:A{D1}', ['P', 'AC'])
    CV = "'CONVERSION'"
    for k in range(D1 - D0 + 1):
        r = D0 + k; d = DIST[k] if ex and k < len(DIST) else None
        cap(ws, f'A{r}', d[0] if d else None, fmt=TXT, al=CEN); cap(ws, f'B{r}', d[1] if d else None, fmt=TXT, al=CEN)
        cap(ws, f'C{r}', None, fmt=TXT, al=CEN); cap(ws, f'D{r}', d[2] if d else None, fmt=TXT)
        put(ws, f'E{r}', f'=IF(D{r}="","",IFERROR(VLOOKUP(D{r},{CT}!$A${C0}:$B${C1},2,FALSE),"¡NO ESTÁ EN EL CATÁLOGO!"))')
        for f in FN: cap(ws, f'{FC[f]}{r}', d[3].get(f) if d else None)
        put(ws, f'M{r}', f'=SUM(F{r}:L{r})', fmt=NUM, font=F_B)
        pq = d[4] if d else None
        for j, c in enumerate('NOP'): cap(ws, f'{c}{r}', pq[j] if pq else None, fmt='0%')
        for j, c in enumerate('QRS'):
            pc = 'NOP'[j]
            put(ws, f'{c}{r}', f'=M{r}*IF({pc}{r}="",0.25,{pc}{r})', fmt=NUM)
        put(ws, f'T{r}', f'=M{r}-Q{r}-R{r}-S{r}', fmt=NUM)
        cap(ws, f'U{r}', (d[5] or None) if d else None, fmt=TXT); cap(ws, f'V{r}', None, fmt=TXT)
        put(ws, f'W{r}', f'=IF(D{r}="","",A{r}&"|"&B{r})', font=F_NOTA)
        put(ws, f'X{r}', CO.formula_cuenta(f'D{r}', f'A{r}="P"', CV, 6, CV1), font=F_NOTA)
        c12 = f'AND(U{r}<>"",M{r}<>0,OR(LEFT(D{r},7)="4.05.01",LEFT(D{r},10)="4.07.01.03",LEFT(D{r},10)="4.07.01.04",LEFT(D{r},10)="4.07.03.03",LEFT(D{r},10)="4.07.03.04"))'
        c13 = f'AND(U{r}<>"",M{r}<>0,OR(LEFT(D{r},10)="4.07.01.01",LEFT(D{r},10)="4.07.01.02",LEFT(D{r},10)="4.07.03.01",LEFT(D{r},10)="4.07.03.02"))'
        put(ws, f'Y{r}', F_NUMERAR(c12, 'Y', r, 5), font=F_NOTA, al=CEN); put(ws, f'Z{r}', F_NUMERAR(c13, 'Z', r, 5), font=F_NOTA, al=CEN)
    rt = D1 + 1
    put(ws, f'E{rt}', 'TOTALES', font=F_CAB, fill=CAB)
    for c in 'FGHIJKLMQRST': put(ws, f'{c}{rt}', f'=SUM({c}{D0}:{c}{D1})', font=F_CAB, fill=CAB, fmt=NUM)
    ws.freeze_panes = 'F6'
    DT = f'{DS}!$M${rt}'
    chk.conteo('DISTRIBUCIÓN: filas con partida que no está en el CATÁLOGO',
               f'=SUMPRODUCT(({DS}!$D${D0}:$D${D1}<>"")*(COUNTIF({CT}!$A${C0}:$A${C1},{DS}!$D${D0}:$D${D1})=0))')
    chk.conteo('DISTRIBUCIÓN: filas cuyo proyecto o acción centralizada no está en CATEGORIAS',
               f'=SUMPRODUCT(({DS}!$D${D0}:$D${D1}<>"")*(COUNTIF({CA}!$P${K0}:$P${K1},{DS}!$W${D0}:$W${D1})=0))')
    chk.conteo('DISTRIBUCIÓN: filas sin código económico (hoja CONVERSION)', f'=COUNTIF({DS}!$X${D0}:$X${D1},"SIN CONVERSIÓN")')
    chk.conteo('DISTRIBUCIÓN: filas con % trimestrales que suman más de 100 %',
               f'=SUMPRODUCT(({DS}!$D${D0}:$D${D1}<>"")*(({DS}!$N${D0}:$N${D1}+{DS}!$O${D0}:$O${D1}+{DS}!$P${D0}:$P${D1})>1.0001))')

    # -------------------------------------------------------------- 0409 (captura de recursos)
    ws = sh['0409']; enc(ws, 'PRESUPUESTO DE RECURSOS', 9)
    head(ws, 6, 1, 7, 1, '(2) CÓDIGO (ramo, sub-ramo, específico, sub-específico)'); head(ws, 6, 2, 7, 2, '(3) DENOMINACIÓN')
    head(ws, 6, 3, 7, 3, '(4) AÑO REAL'); head(ws, 6, 4, 7, 4, '(5) ÚLTIMO AÑO ESTIMADO'); head(ws, 6, 5, 6, 9, '(6) A Ñ O   P R E S U P U E S T A D O')
    for j, t in enumerate(Q + ['TOTAL']): head(ws, 7, 5 + j, 7, 5 + j, t)
    head(ws, 6, 11, 6, 22, 'CAPTURA (escriba aquí; las columnas C a I muestran los montos con sus totales)')
    for j, t in enumerate(['AÑO REAL', 'ÚLTIMO AÑO ESTIMADO', 'PRES. I TRIM.', 'PRES. II TRIM.', 'PRES. III TRIM.', 'PRES. IV TRIM.', 'FUENTE DE FINANCIAMIENTO',
                           'CÓDIGO ECONÓMICO (0420)', 'ORGANISMO OTORGANTE (0411)', 'TIPO', 'RAÍZ', 'Nº 0411', 'TOTAL (aux.)', 'DETALLE (opcional, se agrega a la denominación)']):
        head(ws, 7, 11 + j, 7, 11 + j, t)
    ws.row_dimensions[7].height = 44
    widths(ws, {'A': 16, 'B': 54, 'C': 15, 'D': 15, 'E': 15, 'F': 15, 'G': 15, 'H': 15, 'I': 16, 'J': 2, 'K': 15, 'L': 15, 'M': 14, 'N': 14, 'O': 14, 'P': 14,
                'Q': 24, 'R': 20, 'S': 34, 'T': 6, 'U': 12, 'V': 7, 'W': 15, 'X': 30})
    put(ws, 'B9', '(7) TOTAL', font=F_CAB, fill=CAB); put(ws, 'A9', '', fill=CAB)
    for j, c in enumerate('CDEFGH'):
        put(ws, f'{c}9', '=' + SI('KLMNOP'[j]), font=F_CAB, fill=CAB, fmt=NUM)
    put(ws, 'I9', '=SUM(E9:H9)', font=F_CAB, fill=CAB, fmt=NUM)
    lista(ws, f'Q{I0}:Q{I1}', FN)
    for k in range(I1 - I0 + 1):
        r = I0 + k; row = ING[k] if k < len(ING) else None
        dt = bool(row and row[2])
        cap(ws, f'A{r}', row[0] if row else None, fmt=TXT); cap(ws, f'X{r}', (row[7] or None) if row else None, fmt=TXT)
        put(ws, f'B{r}', f'=IF(A{r}="","",IFERROR(VLOOKUP(A{r},{RM}!$A$6:$B${5+NRAM},2,FALSE),"¡NO ESTÁ EN EL CLASIFICADOR!")&IF(X{r}<>""," ("&X{r}&")",""))', al=Alignment(vertical="center", shrink_to_fit=True))
        tq = trimestres(row[6], row[5]) if (ex and dt) else [None] * 4
        cap(ws, f'K{r}', r3(row[6] * 0.6) if (ex and dt) else None); cap(ws, f'L{r}', r3(row[6] * 0.85) if (ex and dt) else None)
        for j, c in enumerate(RQ): cap(ws, f'{c}{r}', tq[j])
        cap(ws, f'Q{r}', row[2] if dt else None, fmt=TXT); cap(ws, f'R{r}', row[3] if dt else None, fmt=TXT); cap(ws, f'S{r}', row[4] if dt else None, fmt=TXT)
        put(ws, f'U{r}', F_RAIZ(f'A{r}'), font=F_NOTA); put(ws, f'T{r}', F_TIPO(f'A{r}', f'U{r}', f'$A${I0}:$A${I1}'), font=F_NOTA, al=CEN)
        for j, c in enumerate('CDEFGH'):
            src = 'KLMNOP'[j]
            put(ws, f'{c}{r}', f'=IF(A{r}="","",IF(T{r}="T",SUMIFS(${src}${I0}:${src}${I1},$T${I0}:$T${I1},"D",$A${I0}:$A${I1},U{r}&".*"),{src}{r}))', fmt=NUM)
        put(ws, f'I{r}', f'=IF(A{r}="","",SUM(E{r}:H{r}))', fmt=NUM, font=F_B)
        put(ws, f'W{r}', f'=IF(T{r}="D",SUM(M{r}:P{r}),0)', font=F_NOTA, fmt=NUM)
        c11 = f'AND(T{r}="D",S{r}<>"",W{r}<>0,OR(LEFT(A{r},10)="3.05.01.03",LEFT(A{r},10)="3.05.01.04",LEFT(A{r},10)="3.05.02.03",LEFT(A{r},10)="3.05.02.04"))'
        put(ws, f'V{r}', F_NUMERAR(c11, 'V', r, 8), font=F_NOTA, al=CEN)
    ws.conditional_formatting.add(f'A{I0}:I{I1}', FormulaRule(formula=[f'$T{I0}="T"'], fill=BANDA, font=Font(bold=True, size=9)))
    ws.print_area = f'A1:I{I1}'; ws.freeze_panes = 'C10'
    pie(ws, I1 + 2, '0409', 'NOTA: desagregar a nivel de sub-específico. Imprima las columnas A a I.')
    chk.dif('Equilibrio: total de recursos presupuestados (0409) = total de egresos (DISTRIBUCIÓN)', f'={R9}!$I$9-{DT}')
    chk.dif('Equilibrio por fuente de financiamiento (recursos de cada fuente = egresos de esa fuente)',
            '=' + '+'.join(f'ABS({sumifs(R9, "W", I0, I1, ("Q", chr(34) + f + chr(34)))}-{DS}!${FC[f]}${rt})' for f in FN))
    chk.conteo('0409: no hay montos escritos en filas de total', f'=SUMPRODUCT(({R9}!$T${I0}:$T${I1}="T")*(({R9}!$K${I0}:$K${I1}<>0)+({R9}!$L${I0}:$L${I1}<>0)+({R9}!$M${I0}:$M${I1}<>0)+({R9}!$P${I0}:$P${I1}<>0)))')
    chk.conteo('0409: todos los códigos de recursos existen en el Clasificador Presupuestario 2025 (hoja RAMOS)',
               f'=SUMPRODUCT(({R9}!$A${I0}:$A${I1}<>"")*(COUNTIF({RM}!$A$6:$A${5+NRAM},{R9}!$A${I0}:$A${I1})=0))')
    chk.conteo('0409: filas de detalle con monto y sin fuente de financiamiento', f'=SUMPRODUCT(({R9}!$T${I0}:$T${I1}="D")*({R9}!$W${I0}:$W${I1}<>0)*({R9}!$Q${I0}:$Q${I1}=""))')

    # -------------------------------------------------------------- 0403
    ws = sh['0403']; enc(ws, 'RECURSOS HUMANOS POR TIPO DE CARGO Y GÉNERO', 22)
    head(ws, 6, 1, 8, 1, '(2) TIPO DE PERSONAL')
    blq = [('(3) AÑO REAL', 2), ('(4) ÚLTIMO AÑO ESTIMADO', 9), ('(5) AÑO PRESUPUESTADO', 16)]
    for t, c0 in blq:
        head(ws, 6, c0, 6, c0 + 6, t); head(ws, 7, c0, 7, c0 + 3, 'Nº DE CARGOS'); head(ws, 7, c0 + 4, 7, c0 + 6, 'MONTO ANUAL')
        for j, x in enumerate(['F', 'M', 'V', 'TOTAL', 'SUELDOS Y SALARIOS', 'COMPENSACIONES', 'TOTAL']): head(ws, 8, c0 + j, 8, c0 + j, x)
    ws.row_dimensions[8].height = 30
    widths(ws, {'A': 34})
    for c in range(2, 23): ws.column_dimensions[L(c)].width = 5 if (c - 2) % 7 < 4 else 14
    EMP = ['DIRECTIVO', 'PROFESIONAL Y TÉCNICO', 'ADMINISTRATIVO', 'DOCENTE', 'DE INVESTIGACIÓN', 'MÉDICO', 'POLICIAL', 'BOMBERO']
    RUB = [('PERSONAL FIJO A TIEMPO COMPLETO', 'TC', ['ALTO NIVEL Y DE DIRECCIÓN'] + EMP + ['OBRERO']),
           ('PERSONAL FIJO A TIEMPO PARCIAL', 'TP', EMP + ['OBRERO']),
           ('PERSONAL CONTRATADO', 'CO', ['DIRECTIVO', 'PROFESIONAL Y TÉCNICO', 'ADMINISTRATIVO', 'DOCENTE', 'DE INVESTIGACIÓN', 'MÉDICO', 'OBRERO'])]
    # grupo -> (partida sueldos, partida compensaciones)
    def grupo(rub, tipo):
        if rub == 'TC':
            return 'AN' if tipo.startswith('ALTO') else ('OB' if tipo == 'OBRERO' else 'EM')
        if rub == 'TP':
            return 'OB' if tipo == 'OBRERO' else 'EM'
        return 'OB' if tipo == 'OBRERO' else 'EM'
    PART03 = {('TC', 'AN'): ('4.01.01.36', '4.01.02.07'), ('TC', 'EM'): ('4.01.01.01', '4.01.02.01'), ('TC', 'OB'): ('4.01.01.10', '4.01.02.03'),
              ('TP', 'EM'): ('4.01.01.02', '4.01.02.02'), ('TP', 'OB'): ('4.01.01.11', '4.01.02.04'), ('CO', 'EM'): ('4.01.01.18.01', None), ('CO', 'OB'): ('4.01.01.12', None)}
    W03 = {('TC', 'EM'): {'DIRECTIVO': 0.15, 'PROFESIONAL Y TÉCNICO': 0.45, 'ADMINISTRATIVO': 0.40}, ('CO', 'EM'): {'PROFESIONAL Y TÉCNICO': 0.6, 'ADMINISTRATIVO': 0.4}}
    CNT03 = {('TC', 'ALTO NIVEL Y DE DIRECCIÓN'): (2, 3, 0), ('TC', 'DIRECTIVO'): (4, 3, 1), ('TC', 'PROFESIONAL Y TÉCNICO'): (22, 18, 2),
             ('TC', 'ADMINISTRATIVO'): (15, 9, 1), ('TC', 'OBRERO'): (3, 11, 0), ('CO', 'PROFESIONAL Y TÉCNICO'): (8, 10, 0), ('CO', 'ADMINISTRATIVO'): (3, 2, 0)}
    ej03 = {}
    if ex:
        for (rub, g), (ps, pc) in PART03.items():
            for bi, fuente_m in enumerate([cat_real, cat_est, None]):
                tot_s = tot_partida(ps) if fuente_m is None else sum(v for c, v in fuente_m.items() if c.startswith(ps))
                tot_c = (tot_partida(pc) if fuente_m is None else sum(v for c, v in fuente_m.items() if c.startswith(pc))) if pc else 0
                tipos = [t for _, rb, ts in RUB if rb == rub for t in ts if grupo(rub, t) == g]
                pesos = W03.get((rub, g), {tipos[0]: 1.0} if len(tipos) == 1 else {'OBRERO': 1.0} if g == 'OB' else {tipos[0]: 1.0})
                for campo, tot in (('S', tot_s), ('C', tot_c)):
                    if tot:
                        for t, v in repartir(tot, pesos).items(): ej03[(rub, t, bi, campo)] = v
    r = 9; subt = []; rr = {}
    for titulo, rub, tipos in RUB:
        rh = r; subt.append(rh); r += 1; rr[rub] = []
        put(ws, f'A{rh}', titulo, font=F_B, fill=BANDA)
        for tipo in tipos:
            rr[rub].append(r); put(ws, f'A{r}', tipo, al=Alignment(indent=1))
            for bi, (_, c0) in enumerate(blq):
                for j, campo in enumerate(['F', 'M', 'V', 'T', 'S', 'C', 'TM']):
                    col = L(c0 + j)
                    if campo == 'T': put(ws, f'{col}{r}', f'=SUM({L(c0)}{r}:{L(c0+2)}{r})', fmt=INT, font=F_B); continue
                    if campo == 'TM': put(ws, f'{col}{r}', f'={L(c0+4)}{r}+{L(c0+5)}{r}', fmt=NUM, font=F_B); continue
                    if (campo == 'V' and (bi == 0 or rub == 'CO')) or (campo == 'C' and rub == 'CO'):
                        put(ws, f'{col}{r}', None, fill=NEGRO); continue
                    v = None
                    if ex:
                        if campo in 'FMV':
                            cn = CNT03.get((rub, tipo)); v = cn['FMV'.index(campo)] if cn else None
                        else:
                            v = ej03.get((rub, tipo, bi, campo))
                    cap(ws, f'{col}{r}', v or None, fmt=INT if campo in 'FMV' else NUM)
            r += 1
        for c in range(2, 23):
            col = L(c); ks = rr[rub]
            put(ws, f'{col}{rh}', f'=SUM({col}{ks[0]}:{col}{ks[-1]})', font=F_B, fill=BANDA, fmt=INT if (c - 2) % 7 < 4 else NUM)
    rt3 = r
    put(ws, f'A{rt3}', '(6) TOTALES', font=F_CAB, fill=CAB)
    for c in range(2, 23):
        put(ws, f'{L(c)}{rt3}', '=' + '+'.join(f'{L(c)}{x}' for x in subt), font=F_CAB, fill=CAB, fmt=INT if (c - 2) % 7 < 4 else NUM)
    put(ws, f'A{rt3+2}', 'FORMULARIO: 0403', font=F_B, border=False)
    put(ws, f'A{rt3+3}', 'Notas: el personal de investigación incluye las áreas judicial, penal y criminalística. Gris: no aplica (vacantes del año real y del personal contratado; compensaciones del contratado).', font=F_NOTA, border=False)
    r = rt3 + 5
    head(ws, r, 1, r, 1, 'CONCILIACIÓN CON LAS PARTIDAS (Clasificación del Personal)'); head(ws, r, 2, r, 8, 'PARTIDA')
    for j, t in enumerate(['DIF. AÑO REAL', 'DIF. ÚLTIMO ESTIMADO', 'DIF. PRESUPUESTADO']): head(ws, r, 9 + 3 * j, r, 11 + 3 * j, t)
    r += 1; cf0 = r
    for (rub, g), (ps, pc) in PART03.items():
        for campo, par in (('S', ps), ('C', pc)):
            if not par: continue
            filas = [x for x in rr[rub] if grupo(rub, ws[f'A{x}'].value) == g]
            put(ws, f'A{r}', f'{dict(TC="Fijo t. completo", TP="Fijo t. parcial", CO="Contratado")[rub]} - {dict(AN="alto nivel", EM="empleados", OB="obreros")[g]} - {"sueldos" if campo == "S" else "compensaciones"}', al=WRAP)
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8); put(ws, f'B{r}', par, font=F_NOTA)
            for bi, (_, c0) in enumerate(blq):
                col = L(c0 + (4 if campo == 'S' else 5))
                seg = '+'.join(f'{col}{x}' for x in filas)
                fuente = SC('C', f'"{par}*"') if bi == 0 else SC('D', f'"{par}*"') if bi == 1 else SD('M', ('D', f'"{par}*"'))
                ws.merge_cells(start_row=r, start_column=9 + 3 * bi, end_row=r, end_column=11 + 3 * bi)
                put(ws, f'{L(9+3*bi)}{r}', f'={seg}-{fuente}', fmt=NUM)
            r += 1
    chk.dif('0403: sueldos y compensaciones de los tres años = partidas de la Clasificación del Personal (4.01.01 y 4.01.02)',
            f"=SUMPRODUCT(ABS('0403'!$I${cf0}:$I${r-1}))+SUMPRODUCT(ABS('0403'!$L${cf0}:$L${r-1}))+SUMPRODUCT(ABS('0403'!$O${cf0}:$O${r-1}))")
    R03T = rt3

    # -------------------------------------------------------------- 0404
    ws = sh['0404']; enc(ws, 'PERSONAL JUBILADO Y PENSIONADO POR GÉNERO', 19)
    head(ws, 6, 1, 8, 1, '(2) DENOMINACIÓN')
    b4 = [('(3) AÑO REAL', 2), ('(4) ÚLTIMO AÑO ESTIMADO', 8), ('(5) AÑO PRESUPUESTADO', 14)]
    for t, c0 in b4:
        head(ws, 6, c0, 6, c0 + 5, t); head(ws, 7, c0, 7, c0 + 2, 'Nº DE PERSONAS')
        for j, x in enumerate(['F', 'M', 'TOTAL']): head(ws, 8, c0 + j, 8, c0 + j, x)
        for j, x in enumerate(['MONTO JUBILACIÓN Y/O PENSIÓN', 'INCIDENCIAS', 'TOTAL']): head(ws, 7, c0 + 3 + j, 8, c0 + 3 + j, x)
    ws.row_dimensions[7].height = 34; widths(ws, {'A': 40})
    for c in range(2, 20): ws.column_dimensions[L(c)].width = 6 if (c - 2) % 6 < 3 else 14
    G04 = {('J', 'AF'): (['4.07.01.06.01'], ['4.07.01.06.06', '4.07.01.06.11', '4.07.01.06.16', '4.07.01.06.98']),
           ('J', 'AN'): (['4.07.01.06.02'], ['4.07.01.06.07', '4.07.01.06.12', '4.07.01.06.17', '4.07.01.06.99']),
           ('J', 'RE'): (['4.07.01.01.02'], ['4.07.01.01.13', '4.07.01.01.14', '4.07.01.01.15', '4.07.01.01.16']),
           ('P', 'AF'): (['4.07.01.05.01'], ['4.07.01.05.06', '4.07.01.05.11', '4.07.01.05.16', '4.07.01.05.98']),
           ('P', 'AN'): (['4.07.01.05.02'], ['4.07.01.05.07', '4.07.01.05.12', '4.07.01.05.17', '4.07.01.05.99']),
           ('P', 'RE'): (['4.07.01.01.01'], ['4.07.01.01.09', '4.07.01.01.10', '4.07.01.01.11', '4.07.01.01.12'])}
    TJ = [('ALTOS FUNCIONARIOS Y DE ELECCIÓN POPULAR', 'AF'), ('ALTO NIVEL Y DE DIRECCIÓN', 'AN'), ('MÉDICO', 'RE'), ('DOCENTE', 'RE'), ('EMPLEADO', 'RE'), ('OBRERO', 'RE')]
    TP_ = TJ[:5] + [('MILITAR', 'RE'), ('OBRERO', 'RE')]
    W04 = {'J': {'EMPLEADO': 0.7, 'OBRERO': 0.3}, 'P': {'EMPLEADO': 1.0}}
    CNT04 = {('J', 'EMPLEADO'): (12, 8), ('J', 'OBRERO'): (3, 6), ('P', 'EMPLEADO'): (5, 4)}
    ej04 = {}
    if ex:
        for gk in 'JP':
            mt, it = G04[(gk, 'RE')]
            for bi, fm_ in enumerate([cat_real, cat_est, None]):
                fsum = (lambda ps: sum(tot_partida(p) for p in ps)) if fm_ is None else (lambda ps, fm_=fm_: sum(v for c, v in fm_.items() for p in ps if c.startswith(p)))
                for campo, tot in (('M', fsum(mt)), ('I', fsum(it))):
                    if tot:
                        for t, v in repartir(tot, W04[gk]).items(): ej04[(gk, t, bi, campo)] = v
    r = 9; sub4 = []; rows4 = {}
    for gk, gname, tipos in (('J', 'JUBILADO', TJ), ('P', 'PENSIONADO', TP_)):
        rh = r; sub4.append(rh); r += 1; rows4[gk] = []
        put(ws, f'A{rh}', gname, font=F_B, fill=BANDA)
        for t, g in tipos:
            rows4[gk].append((r, g)); put(ws, f'A{r}', t, al=Alignment(indent=1))
            for bi, (_, c0) in enumerate(b4):
                cn = CNT04.get((gk, t)) if ex else None
                cap(ws, f'{L(c0)}{r}', cn[0] if cn else None, fmt=INT); cap(ws, f'{L(c0+1)}{r}', cn[1] if cn else None, fmt=INT)
                put(ws, f'{L(c0+2)}{r}', f'={L(c0)}{r}+{L(c0+1)}{r}', fmt=INT, font=F_B)
                cap(ws, f'{L(c0+3)}{r}', ej04.get((gk, t, bi, 'M'))); cap(ws, f'{L(c0+4)}{r}', ej04.get((gk, t, bi, 'I')))
                put(ws, f'{L(c0+5)}{r}', f'={L(c0+3)}{r}+{L(c0+4)}{r}', fmt=NUM, font=F_B)
            r += 1
        for c in range(2, 20):
            ks = [x for x, _ in rows4[gk]]
            put(ws, f'{L(c)}{rh}', f'=SUM({L(c)}{ks[0]}:{L(c)}{ks[-1]})', font=F_B, fill=BANDA, fmt=INT if (c - 2) % 6 < 3 else NUM)
    rt4 = r
    put(ws, f'A{rt4}', '(6) TOTALES', font=F_CAB, fill=CAB)
    for c in range(2, 20):
        put(ws, f'{L(c)}{rt4}', f'={L(c)}{sub4[0]}+{L(c)}{sub4[1]}', font=F_CAB, fill=CAB, fmt=INT if (c - 2) % 6 < 3 else NUM)
    pie(ws, rt4 + 2, '0404')
    r = rt4 + 4
    head(ws, r, 1, r, 1, 'CONCILIACIÓN CON LAS PARTIDAS (Otras consideraciones)'); head(ws, r, 2, r, 7, 'PARTIDAS')
    for j, t in enumerate(['DIF. AÑO REAL', 'DIF. ÚLTIMO ESTIMADO', 'DIF. PRESUPUESTADO']): head(ws, r, 8 + 4 * j, r, 11 + 4 * j, t)
    r += 1; cf4 = r
    for (gk, g), (mt, it) in G04.items():
        for campo, ps in (('M', mt), ('I', it)):
            filas = [x for x, gg in rows4[gk] if gg == g]
            put(ws, f'A{r}', f'{"Jubilados" if gk == "J" else "Pensionados"} - {dict(AF="altos funcionarios", AN="alto nivel", RE="médico, docente, empleado, militar y obrero")[g]} - {"monto" if campo == "M" else "incidencias"}', al=WRAP)
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=7); put(ws, f'B{r}', ', '.join(ps), font=F_NOTA, al=WRAP)
            for bi, (_, c0) in enumerate(b4):
                col = L(c0 + (3 if campo == 'M' else 4))
                seg = '+'.join(f'{col}{x}' for x in filas)
                fu = '+'.join(SC('C', f'"{p}*"') if bi == 0 else SC('D', f'"{p}*"') if bi == 1 else SD('M', ('D', f'"{p}*"')) for p in ps)
                ws.merge_cells(start_row=r, start_column=8 + 4 * bi, end_row=r, end_column=11 + 4 * bi)
                put(ws, f'{L(8+4*bi)}{r}', f'={seg}-({fu})', fmt=NUM)
            ws.row_dimensions[r].height = 24; r += 1
    chk.dif('0404: jubilaciones, pensiones e incidencias de los tres años = partidas 4.07.01.01, 4.07.01.05 y 4.07.01.06',
            f"=SUMPRODUCT(ABS('0404'!$H${cf4}:$H${r-1}))+SUMPRODUCT(ABS('0404'!$L${cf4}:$L${r-1}))+SUMPRODUCT(ABS('0404'!$P${cf4}:$P${r-1}))")
    R04T = rt4

    # -------------------------------------------------------------- 0405
    ws = sh['0405']; enc(ws, 'CONSOLIDADO DE PROYECTOS Y ACCIONES CENTRALIZADAS POR FUENTES DE FINANCIAMIENTO', 18)
    def cab_fuentes(ws, r0, c0):
        head(ws, r0, c0, r0, c0 + 6, 'FUENTES DE FINANCIAMIENTO'); head(ws, r0 + 1, c0, r0 + 1, c0 + 6, 'RECURSOS')
        head(ws, r0 + 2, c0, r0 + 4, c0, 'INGRESOS PROPIOS'); head(ws, r0 + 2, c0 + 1, r0 + 2, c0 + 5, 'TRANSFERENCIAS Y DONACIONES')
        head(ws, r0 + 3, c0 + 1, r0 + 3, c0 + 2, 'DE LA REPÚBLICA'); head(ws, r0 + 4, c0 + 1, r0 + 4, c0 + 1, 'PROYECTOS POR ENDEUDAMIENTO'); head(ws, r0 + 4, c0 + 2, r0 + 4, c0 + 2, 'OTRAS')
        head(ws, r0 + 3, c0 + 3, r0 + 4, c0 + 3, 'DE LOS ENTES DESCENTRALIZADOS'); head(ws, r0 + 3, c0 + 4, r0 + 4, c0 + 4, 'DEL DISTRITO CAPITAL / TERRITORIO INSULAR FRANCISCO DE MIRANDA')
        head(ws, r0 + 3, c0 + 5, r0 + 4, c0 + 5, 'OTRAS'); head(ws, r0 + 2, c0 + 6, r0 + 4, c0 + 6, 'FUENTES FINANCIERAS')
    for j, t in enumerate(['(2) CÓDIGO SIPES', '(3) PROYECTOS']): head(ws, 6, 1 + j, 10, 1 + j, t)
    head(ws, 6, 3, 7, 4, '(4) PLAZO DE EJECUCIÓN'); head(ws, 8, 3, 10, 3, 'FECHA DE INICIO'); head(ws, 8, 4, 10, 4, 'FECHA DE CULMINACIÓN')
    head(ws, 6, 5, 7, 8, '(5) META DEL PROYECTO'); head(ws, 8, 5, 10, 5, 'UNIDAD DE MEDIDA'); head(ws, 8, 6, 10, 6, 'CANTIDAD'); head(ws, 8, 7, 9, 8, 'GÉNERO')
    head(ws, 10, 7, 10, 7, 'FEMENINO'); head(ws, 10, 8, 10, 8, 'MASCULINO')
    cab_fuentes(ws, 6, 9)
    head(ws, 6, 16, 10, 16, '(7) TOTAL ASIGNACIÓN PRESUPUESTARIA'); head(ws, 6, 17, 10, 17, '(8) RESPONSABLE DE LA EJECUCIÓN'); head(ws, 6, 18, 10, 18, '(9) OBJETIVO HISTÓRICO')
    widths(ws, {'A': 10, 'B': 40, 'C': 11, 'D': 11, 'E': 11, 'F': 9, 'G': 9, 'H': 9, 'Q': 22, 'R': 10, 'S': 4})
    for c in range(9, 17): ws.column_dimensions[L(c)].width = 14
    for r_ in (9, 10): ws.row_dimensions[r_].height = 30
    NPR = 20
    def ix(col, rr_):
        return F_INDEX_TXT(CA, col, K0, K1, f'$S{rr_}')
    for k in range(NPR):
        r = 11 + k
        put(ws, f'S{r}', f'=IFERROR(MATCH({k+1},{CA}!$Q${K0}:$Q${K1},0),"")', font=F_NOTA)
        put(ws, f'A{r}', f'=IF($S{r}="","",{ix("B", r)})', al=CEN, fmt=TXT); put(ws, f'B{r}', f'=IF($S{r}="","",{ix("C", r)})', al=WRAP)
        for c, sc in zip('CD', 'DE'):
            put(ws, f'{c}{r}', f'=IF($S{r}="","",INDEX({CA}!${sc}${K0}:${sc}${K1},$S{r}))', fmt='dd/mm/yyyy', al=CEN)
        put(ws, f'E{r}', f'=IF($S{r}="","",{ix("F", r)})', al=CEN)
        for c, sc in zip('FGH', 'GHI'):
            put(ws, f'{c}{r}', f'=IF($S{r}="","",INDEX({CA}!${sc}${K0}:${sc}${K1},$S{r}))', fmt=INT)
        for j, f in enumerate(FN):
            put(ws, f'{L(9+j)}{r}', f'=IF($S{r}="","",{SD(FC[f], ("A", chr(34)+"P"+chr(34)), ("B", f"$A{r}"))})', fmt=NUM)
        put(ws, f'P{r}', f'=IF($S{r}="","",SUM(I{r}:O{r}))', fmt=NUM, font=F_B)
        put(ws, f'Q{r}', f'=IF($S{r}="","",{ix("J", r)})', al=WRAP); put(ws, f'R{r}', f'=IF($S{r}="","",{ix("K", r)})', al=CEN)
    r10 = 11 + NPR
    ws.merge_cells(f'A{r10}:H{r10}'); put(ws, f'A{r10}', '(10) SUB TOTAL', font=F_CAB, fill=CAB, al=Alignment(horizontal='right'))
    for c in range(9, 17): put(ws, f'{L(c)}{r10}', f'=SUM({L(c)}11:{L(c)}{r10-1})', font=F_CAB, fill=CAB, fmt=NUM)
    r = r10 + 2
    head(ws, r, 1, r + 4, 1, '(11) CÓDIGO'); head(ws, r, 2, r + 4, 8, '(12) ACCIONES CENTRALIZADAS'); cab_fuentes(ws, r, 9); head(ws, r, 16, r + 4, 16, '(14) TOTAL ASIGNACIÓN PRESUPUESTARIA')
    r += 5; a0 = r; NAC = 8
    for k in range(NAC):
        put(ws, f'S{r}', f'=IFERROR(MATCH({k+1},{CA}!$R${K0}:$R${K1},0),"")', font=F_NOTA)
        put(ws, f'A{r}', f'=IF($S{r}="","",{ix("B", r)})', al=CEN, fmt=TXT)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8); put(ws, f'B{r}', f'=IF($S{r}="","",{ix("C", r)})', al=WRAP)
        for j, f in enumerate(FN):
            put(ws, f'{L(9+j)}{r}', f'=IF($S{r}="","",{SD(FC[f], ("A", chr(34)+"AC"+chr(34)), ("B", f"$A{r}"))})', fmt=NUM)
        put(ws, f'P{r}', f'=IF($S{r}="","",SUM(I{r}:O{r}))', fmt=NUM, font=F_B); ws.row_dimensions[r].height = 24
        r += 1
    r15 = r
    ws.merge_cells(f'A{r15}:H{r15}'); put(ws, f'A{r15}', '(15) SUB TOTAL', font=F_CAB, fill=CAB, al=Alignment(horizontal='right'))
    for c in range(9, 17): put(ws, f'{L(c)}{r15}', f'=SUM({L(c)}{a0}:{L(c)}{r15-1})', font=F_CAB, fill=CAB, fmt=NUM)
    r16 = r15 + 2
    ws.merge_cells(f'A{r16}:H{r16}'); put(ws, f'A{r16}', '(16) TOTAL PROYECTOS Y ACCIONES CENTRALIZADAS', font=F_CAB, fill=CAB, al=Alignment(horizontal='right'))
    for c in range(9, 17): put(ws, f'{L(c)}{r16}', f'={L(c)}{r10}+{L(c)}{r15}', font=F_CAB, fill=CAB, fmt=NUM)
    ws.column_dimensions['S'].hidden = True
    pie(ws, r16 + 2, '0405', '* Otras acciones centralizadas: sujetas a la aprobación de la Onapre.')
    chk.dif('0405: total de proyectos y acciones centralizadas = total de egresos', f"='0405'!$P${r16}-{DT}")
    P05 = (r10, r15, r16)

    # -------------------------------------------------------------- 0406
    ws = sh['0406']; enc(ws, 'CONSOLIDADO DE PROYECTOS Y ACCIONES CENTRALIZADAS POR PARTIDAS DE EGRESOS', 12)
    P06 = [p for p, _ in PARTS if p != '4.12']
    for bloque, r0, tcod, tnom, titp, ttot, nk, ncol in (('P', 6, '(2) CÓDIGO PROYECTO', '(3) DENOMINACIÓN', '(4) PARTIDAS DE EGRESOS', '(5) TOTAL', NPR, 'Q'),
                                                        ('AC', None, '(7) CÓDIGO ACCIÓN CENTRALIZADA', '(8) DENOMINACIÓN', '(9) PARTIDAS DE EGRESOS', '(10) TOTAL', NAC, 'R')):
        if r0 is None: r0 = rsub + 2
        head(ws, r0, 1, r0 + 1, 1, tcod); head(ws, r0, 2, r0 + 1, 2, tnom); head(ws, r0, 3, r0, 2 + len(P06), titp); head(ws, r0, 3 + len(P06), r0 + 1, 3 + len(P06), ttot)
        for j, p in enumerate(P06): head(ws, r0 + 1, 3 + j, r0 + 1, 3 + j, p)
        r = r0 + 2; f0_ = r
        for k in range(nk):
            put(ws, f'N{r}', f'=IFERROR(MATCH({k+1},{CA}!${ncol}${K0}:${ncol}${K1},0),"")', font=F_NOTA)
            put(ws, f'A{r}', f'=IF($N{r}="","",{F_INDEX_TXT(CA, "B", K0, K1, f"$N{r}")})', al=CEN, fmt=TXT)
            put(ws, f'B{r}', f'=IF($N{r}="","",{F_INDEX_TXT(CA, "C", K0, K1, f"$N{r}")})', al=WRAP)
            for j, p in enumerate(P06):
                put(ws, f'{L(3+j)}{r}', f'=IF($N{r}="","",{SD("M", ("A", chr(34)+bloque+chr(34)), ("B", f"$A{r}"), ("D", chr(34)+p+".*"+chr(34)))})', fmt=NUM)
            put(ws, f'{L(3+len(P06))}{r}', f'=IF($N{r}="","",SUM(C{r}:{L(2+len(P06))}{r}))', fmt=NUM, font=F_B)
            r += 1
        rsub = r
        put(ws, f'B{rsub}', '(6) SUB-TOTAL' if bloque == 'P' else '(11) SUB-TOTAL', font=F_CAB, fill=CAB); put(ws, f'A{rsub}', '', fill=CAB)
        for j in range(len(P06) + 1): put(ws, f'{L(3+j)}{rsub}', f'=SUM({L(3+j)}{f0_}:{L(3+j)}{rsub-1})', font=F_CAB, fill=CAB, fmt=NUM)
        if bloque == 'P': s6 = rsub
    r12 = rsub + 2
    put(ws, f'B{r12}', '(12) TOTAL PROYECTOS Y ACCIONES CENTRALIZADAS', font=F_CAB, fill=CAB); put(ws, f'A{r12}', '', fill=CAB)
    for j in range(len(P06) + 1): put(ws, f'{L(3+j)}{r12}', f'={L(3+j)}{s6}+{L(3+j)}{rsub}', font=F_CAB, fill=CAB, fmt=NUM)
    widths(ws, {'A': 12, 'B': 46, 'N': 4}); ws.column_dimensions['N'].hidden = True
    for j in range(len(P06) + 1): ws.column_dimensions[L(3 + j)].width = 14
    pie(ws, r12 + 2, '0406')
    chk.dif('0406: total por partidas de egresos = total de egresos (todas las partidas usadas están entre 4.01 y 4.11)', f"='0406'!${L(3+len(P06))}${r12}-{DT}")

    # -------------------------------------------------------------- 0407
    ws = sh['0407']; enc(ws, 'RESUMEN DE CRÉDITOS POR PARTIDAS Y FUENTES DE FINANCIAMIENTO', 12)
    head(ws, 6, 1, 11, 1, '(2) CÓDIGO'); head(ws, 6, 2, 11, 2, '(3) PARTIDAS DE GASTOS'); head(ws, 6, 3, 11, 3, '(4) AÑO REAL'); head(ws, 6, 4, 11, 4, '(5) ÚLTIMO AÑO ESTIMADO')
    head(ws, 6, 5, 6, 12, '(6) AÑO PRESUPUESTADO'); cab_fuentes(ws, 7, 5); head(ws, 7, 12, 11, 12, '(7) TOTAL')
    for c in range(5, 12):
        for rr_ in (7, 8):
            pass
    widths(ws, {'A': 8, 'B': 40})
    for c in range(3, 13): ws.column_dimensions[L(c)].width = 14
    for k, (p, nm) in enumerate(PARTS):
        r = 12 + k
        put(ws, f'A{r}', p, fmt=TXT, al=CEN); put(ws, f'B{r}', nm)
        put(ws, f'C{r}', '=' + SC('C', f'"{p}.*"'), fmt=NUM); put(ws, f'D{r}', '=' + SC('D', f'"{p}.*"'), fmt=NUM)
        for j, f in enumerate(FN):
            put(ws, f'{L(5+j)}{r}', '=' + SD(FC[f], ('D', f'"{p}.*"')), fmt=NUM, fill=GRIS if p == '4.12' else None)
        put(ws, f'L{r}', f'=SUM(E{r}:K{r})', fmt=NUM, font=F_B)
    r8 = 12 + len(PARTS)
    put(ws, f'B{r8}', '(8) TOTAL', font=F_CAB, fill=CAB); put(ws, f'A{r8}', '', fill=CAB)
    for c in range(3, 13): put(ws, f'{L(c)}{r8}', f'=SUM({L(c)}12:{L(c)}{r8-1})', font=F_CAB, fill=CAB, fmt=NUM)
    pie(ws, r8 + 2, '0407', 'NOTA: para el año presupuestado se bloquea la partida 4.12 Disminución de Patrimonio (gris).')
    chk.dif('0407: total presupuestado por fuentes = total de egresos', f"='0407'!$L${r8}-{DT}")

    # -------------------------------------------------------------- 0408
    ws = sh['0408']; enc(ws, 'RESUMEN DE PROYECTOS DE EJECUCIÓN MULTIANUAL', 13)
    for j, t in enumerate(['(2) CÓDIGO SIPES', '(3) PROYECTOS']): head(ws, 6, 1 + j, 8, 1 + j, t)
    head(ws, 6, 3, 7, 4, '(4) PLAZO DE EJECUCIÓN'); head(ws, 8, 3, 8, 3, 'FECHA DE INICIO'); head(ws, 8, 4, 8, 4, 'FECHA DE CULMINACIÓN')
    head(ws, 6, 5, 7, 8, '(5) META DEL PROYECTO')
    for j, t in enumerate(['UNIDAD DE MEDIDA', 'CANTIDAD', 'FEMENINO', 'MASCULINO']): head(ws, 8, 5 + j, 8, 5 + j, t)
    head(ws, 6, 9, 8, 9, '="(6) ACUMULADO AL 31/12/"&(PERIODO-1)'); head(ws, 6, 10, 8, 10, '="(7) PRESUPUESTO "&PERIODO')
    head(ws, 6, 11, 8, 11, '="(8) "&(PERIODO+1)'); head(ws, 6, 12, 8, 12, '(9) POSTERIORES'); head(ws, 6, 13, 8, 13, '(10) TOTALES')
    widths(ws, {'A': 10, 'B': 40, 'C': 11, 'D': 11, 'E': 11, 'F': 9, 'G': 9, 'H': 9, 'I': 15, 'J': 15, 'K': 15, 'L': 15, 'M': 16, 'N': 4})
    for k in range(15):
        r = 9 + k
        put(ws, f'N{r}', f'=IFERROR(MATCH({k+1},{CA}!$S${K0}:$S${K1},0),"")', font=F_NOTA)
        SRC08 = {'A': 'B', 'B': 'C', 'C': 'D', 'D': 'E', 'E': 'F', 'F': 'G', 'G': 'H', 'H': 'I', 'I': 'M', 'K': 'N', 'L': 'O'}
        def g(col, fmt=TXT, al=CEN, r=r):
            sc = SRC08[col]
            idx = f'INDEX({CA}!${sc}${K0}:${sc}${K1},$N{r})' + ('&""' if fmt == TXT else '')
            put(ws, f'{col}{r}', f'=IF($N{r}="","",{idx})', fmt=fmt, al=al)
        g('A'); g('B', al=WRAP); g('C', 'dd/mm/yyyy'); g('D', 'dd/mm/yyyy'); g('E'); g('F', INT); g('G', INT); g('H', INT); g('I', NUM); g('K', NUM); g('L', NUM)
        put(ws, f'J{r}', f'=IF($N{r}="","",{SD("M", ("A", chr(34)+"P"+chr(34)), ("B", f"$A{r}"))})', fmt=NUM)
        put(ws, f'M{r}', f'=IF($N{r}="","",SUM(I{r}:L{r}))', fmt=NUM, font=F_B)
    put(ws, 'H24', '(11) TOTAL', font=F_CAB, fill=CAB)
    for c in 'IJKLM': put(ws, f'{c}24', f'=SUM({c}9:{c}23)', font=F_CAB, fill=CAB, fmt=NUM)
    ws.column_dimensions['N'].hidden = True
    pie(ws, 26, '0408', 'Los proyectos multianuales y sus montos acumulados, del año siguiente y posteriores se escriben en CATEGORIAS (columnas L a O).')

    # -------------------------------------------------------------- 0410
    ws = sh['0410']; enc(ws, 'PRESUPUESTO DE EGRESOS', 12)
    put(ws, 'A6', 'ESTRUCTURA (deje en blanco = consolidado):', font=F_B, border=False)
    put(ws, 'A7', 'TIPO (P / AC):', font=F_B); cap(ws, 'C7', None, fmt=TXT, al=CEN); put(ws, 'A8', 'CÓDIGO:', font=F_B); cap(ws, 'C8', None, fmt=TXT, al=CEN)
    put(ws, 'E7', f'=IF(C7="","CONSOLIDADO DE PROYECTOS Y ACCIONES CENTRALIZADAS",IFERROR(INDEX({CA}!$C${K0}:$C${K1},MATCH(C7&"|"&C8,{CA}!$P${K0}:$P${K1},0)),"¡No está en CATEGORIAS!"))', font=F_B, border=False)
    head(ws, 9, 1, 9, 4, '(2) CÓDIGOS')
    for j, t in enumerate(['PARTIDA', 'GENÉRICA', 'ESPECÍFICA', 'SUB-ESPECÍFICA']): head(ws, 10, 1 + j, 10, 1 + j, t)
    head(ws, 9, 5, 10, 5, '(3) DENOMINACIÓN'); head(ws, 9, 6, 10, 6, '(4) AÑO REAL'); head(ws, 9, 7, 10, 7, '(5) ÚLTIMO AÑO ESTIMADO')
    head(ws, 9, 8, 9, 12, '(6) A Ñ O   P R E S U P U E S T A D O')
    for j, t in enumerate(Q + ['TOTAL']): head(ws, 10, 8 + j, 10, 8 + j, t)
    widths(ws, {'A': 8, 'B': 8, 'C': 9, 'D': 9, 'E': 50})
    for c in range(6, 13): ws.column_dimensions[L(c)].width = 15
    crit_t = 'IF($C$7="","*",$C$7)'; crit_c = 'IF($C$7="","*",$C$8)'
    put(ws, 'E11', '(7) TOTAL', font=F_CAB, fill=CAB)
    for c in 'ABCD': put(ws, f'{c}11', '', fill=CAB)
    put(ws, 'F11', f'=IF($C$7="",{SC("C", chr(34)+"4.*"+chr(34))},0)', font=F_CAB, fill=CAB, fmt=NUM)
    put(ws, 'G11', f'=IF($C$7="",{SC("D", chr(34)+"4.*"+chr(34))},0)', font=F_CAB, fill=CAB, fmt=NUM)
    for j, dq in enumerate(DQ):
        put(ws, f'{L(8+j)}11', '=' + SD(dq, ('D', '"4.*"'), ('A', crit_t), ('B', crit_c)), font=F_CAB, fill=CAB, fmt=NUM)
    put(ws, 'L11', '=SUM(H11:K11)', font=F_CAB, fill=CAB, fmt=NUM)
    n10 = 0
    if ex:
        usados = {d[2] for d in DIST}
        n10 = sum(1 for c, _ in EGR if any(x == c or x.startswith(raiz_py(c) + '.') for x in usados))
    for k in range(NFORM):
        r = 12 + k
        put(ws, f'N{r}', f'=IFERROR(MATCH({k+1},{CT}!$J${C0}:$J${C1},0),"")', font=F_NOTA)
        cod = f'INDEX({CT}!$A${C0}:$A${C1},$N{r})'
        for col, f_ in zip('ABCD', ['LEFT({0},4)', 'MID({0},6,2)', 'MID({0},9,2)', 'MID({0},12,2)']):
            put(ws, f'{col}{r}', f'=IF($N{r}="","",{f_.format(cod)})', al=CEN, fmt=TXT, border=False)
        put(ws, f'E{r}', f'=IF($N{r}="","",INDEX({CT}!$B${C0}:$B${C1},$N{r}))', border=False)
        crit = f'INDEX({CT}!$G${C0}:$G${C1},$N{r})'
        put(ws, f'F{r}', f'=IF(OR($N{r}="",$C$7<>""),"",{SC("C", crit)})', fmt=NUM, border=False)
        put(ws, f'G{r}', f'=IF(OR($N{r}="",$C$7<>""),"",{SC("D", crit)})', fmt=NUM, border=False)
        for j, dq in enumerate(DQ):
            put(ws, f'{L(8+j)}{r}', f'=IF($N{r}="","",{SD(dq, ("D", crit), ("A", crit_t), ("B", crit_c))})', fmt=NUM, border=False)
        put(ws, f'L{r}', f'=IF($N{r}="","",SUM(H{r}:K{r}))', fmt=NUM, font=F_B, border=False)
    ws.column_dimensions['N'].hidden = True
    ws.conditional_formatting.add(f'A12:L{11+NFORM}', FormulaRule(formula=['$N12<>""'], border=BOX))
    ws.conditional_formatting.add(f'A12:L{11+NFORM}', FormulaRule(formula=[f'IF($N12="",FALSE,INDEX({CT}!$E${C0}:$E${C1},$N12)="T")'], font=Font(bold=True, size=9), fill=GRIS))
    ws.freeze_panes = 'F12'
    ws.print_area = f'A1:L{12 + (n10 if ex else 60) + 1}'
    chk.conteo('0410: la cantidad de partidas con monto cabe en el formulario', f'=MAX(0,MAX({CT}!$J${C0}:$J${C1})-{NFORM})')
    pie(ws, 13 + NFORM, '0410', 'Aparecen solas las partidas con monto (y sus totales). Para un proyecto o acción centralizada escriba su tipo y código en C7 y C8. '
        'El área de impresión viene ajustada al ejemplo: amplíela si su presupuesto tiene más líneas.')

    # -------------------------------------------------------------- 0411 / 0412 / 0413 (listas automáticas)
    def lista_auto(ws, titulo, forma, hoja, f0, f1, col_n, col_cod, col_den, col_extra, col_monto, nota):
        enc(ws, titulo, 3)
        head(ws, 6, 1, 6, 1, '(2) CÓDIGO'); head(ws, 6, 2, 6, 2, '(3) DENOMINACIÓN'); head(ws, 6, 3, 6, 3, '(4) MONTO')
        widths(ws, {'A': 16, 'B': 90, 'C': 18, 'D': 4})
        put(ws, 'B7', '(5) TOTAL', font=F_CAB, fill=CAB); put(ws, 'A7', '', fill=CAB); put(ws, 'C7', '=SUM(C8:C67)', font=F_CAB, fill=CAB, fmt=NUM)
        for k in range(60):
            r = 8 + k
            put(ws, f'D{r}', f'=IFERROR(MATCH({k+1},{hoja}!${col_n}${f0}:${col_n}${f1},0),"")', font=F_NOTA)
            put(ws, f'A{r}', f'=IF($D{r}="","",{F_INDEX_TXT(hoja, col_cod, f0, f1, f"$D{r}")})', fmt=TXT, al=CEN)
            put(ws, f'B{r}', f'=IF($D{r}="","",{F_INDEX_TXT(hoja, col_den, f0, f1, f"$D{r}")}&" - "&{F_INDEX_TXT(hoja, col_extra, f0, f1, f"$D{r}")})')
            put(ws, f'C{r}', f'=IF($D{r}="","",INDEX({hoja}!${col_monto}${f0}:${col_monto}${f1},$D{r}))', fmt=NUM)
        ws.column_dimensions['D'].hidden = True
        pie(ws, 69, forma, nota)
    lista_auto(sh['0411'], 'RELACIÓN DE TRANSFERENCIAS Y DONACIONES POR RECIBIR DEL SECTOR PÚBLICO', '0411', R9, I0, I1, 'V', 'A', 'B', 'S', 'W',
               'Sale sola de 0409: sub-específicos 3.05.01.03/04 y 3.05.02.03/04 con organismo otorgante. IMPORTANTE: detallar el nombre de la institución que otorga.')
    lista_auto(sh['0412'], 'RELACIÓN DE TRANSFERENCIAS Y DONACIONES AL SECTOR PÚBLICO', '0412', DS, D0, D1, 'Y', 'D', 'E', 'U', 'M',
               'Sale sola de DISTRIBUCION: 4.05.01, 4.07.01.03/04 y 4.07.03.03/04 con receptor escrito.')
    lista_auto(sh['0413'], 'RELACIÓN DE TRANSFERENCIAS Y DONACIONES AL SECTOR PRIVADO', '0413', DS, D0, D1, 'Z', 'D', 'E', 'U', 'M',
               'Sale sola de DISTRIBUCION: 4.07.01.01/02 y 4.07.03.01/02 con receptor escrito (institución o persona).')

    # -------------------------------------------------------------- 0414
    ws = sh['0414']; pagina(ws)
    put(ws, 'A1', '="(1) CÓDIGO DEL ENTE: "&CODENTE&"     DENOMINACIÓN DEL ENTE: "&ENTE', font=F_B, border=False)
    put(ws, 'A2', '="ÓRGANO DE ADSCRIPCIÓN: "&ORGANO&"     PERÍODO PRESUPUESTADO: "&PERIODO', font=F_B, border=False)
    ws.merge_cells('A3:L3'); put(ws, 'A3', 'PROYECTOS POR ENDEUDAMIENTO (En Bolívares)', font=F_TIT, al=CEN, border=False)
    put(ws, 'A4', '(2) CONCEPTO POR OPERACIÓN DE CRÉDITO PÚBLICO:', font=F_B); ws.merge_cells('B4:H4')
    cap(ws, 'B4', 'Proyecto ejecutado por intermediación de órganos o entes del sector público' if ex else None, fmt=TXT)
    put(ws, 'A5', '(3) CÓDIGO DEL PROYECTO EN SIPES:', font=F_B); cap(ws, 'B5', '125834' if ex else None, fmt=TXT, al=CEN)
    put(ws, 'C5', f'=IFERROR(INDEX({CA}!$C${K0}:$C${K1},MATCH("P|"&B5,{CA}!$P${K0}:$P${K1},0)),"")', font=F_B, border=False)
    put(ws, 'A6', 'Nº DE GACETA OFICIAL Y FECHA DE PUBLICACIÓN:', font=F_B); ws.merge_cells('B6:H6'); cap(ws, 'B6', None, fmt=TXT)
    head(ws, 8, 1, 10, 1, 'C O N C E P T O S (4)'); head(ws, 8, 2, 8, 3, '="AÑO REAL "&(PERIODO-2)'); head(ws, 8, 4, 8, 5, '="ÚLTIMO AÑO ESTIMADO "&(PERIODO-1)')
    head(ws, 8, 6, 9, 6, '="PRESUPUESTADO "&PERIODO'); head(ws, 8, 7, 9, 7, 'AÑOS POSTERIORES'); head(ws, 8, 8, 8, 9, 'TOTALES')
    for j, t in enumerate(['LEY Y MODIFIC.', 'EJECUTADO', 'LEY Y MODIFIC.', 'EJECUTADO']): head(ws, 9, 2 + j, 9, 2 + j, t)
    head(ws, 9, 8, 9, 8, 'LEY Y MODIFIC.'); head(ws, 9, 9, 9, 9, 'EJECUTADO')
    head(ws, 10, 6, 10, 6, 'PROYECTO DE LEY DE PPTO.'); head(ws, 10, 7, 10, 7, '')
    for j, t in enumerate(['(5)', '(6)', '(7)', '(8)']): head(ws, 10, 2 + j, 10, 2 + j, t)
    head(ws, 10, 8, 10, 8, '(11) = 5+7+9'); head(ws, 10, 9, 10, 9, '(12) = 6+8')
    widths(ws, {'A': 52, 'B': 15, 'C': 15, 'D': 15, 'E': 15, 'F': 17, 'G': 15, 'H': 16, 'I': 16})
    conc = [('FINANCIAMIENTO (A+B)', 'tot'), ('A. PRESUPUESTO ORDINARIO', 'ord'), ('B. PRESUPUESTO EXTRAORDINARIO (a + b)', 'ext'),
            ('   a) INTERNO', 'int'), ('   b) EXTERNO', 'h'), ('       MILES US$', 'c'), ('       OTRAS (MONEDA EXTRANJERA)', 'c'), ('       MILLONES Bs.', 'extb'),
            ('   c) TIPO DE CAMBIO', 'c'), ('   d) PRESTATARIOS:', 'h'), ('       BANCO A', 'c'), ('       BANCO B', 'c'),
            ('C. FINANCIAMIENTO EXTERNO PARA EQUIPOS Y OTROS PAGOS EN EL EXTERIOR', 'c'), ('D. CONTRATOS', 'h'), ('       DEL AÑO', 'c'), ('       DE AÑOS ANTERIORES', 'c'),
            ('E. CAUSADO', 'h'), ('       DEL AÑO', 'c'), ('       DE AÑOS ANTERIORES', 'c'), ('F. PAGADO', 'h'), ('       DEL AÑO', 'c'), ('       DE AÑOS ANTERIORES', 'c'),
            ('G. AVANCE FÍSICO - UNIDAD DE MEDIDA:', 'c'), ('       %', 'c')]
    rows14 = {}
    for k, (t, kind) in enumerate(conc):
        r = 11 + k; rows14.setdefault(kind, []).append(r)
        put(ws, f'A{r}', t, font=F_B if kind in ('tot', 'ord', 'ext', 'h') else F_N)
        for c in 'BCDEFG':
            if kind in ('c', 'int', 'ord', 'extb'):
                if c == 'F' and kind in ('ord', 'int'):
                    fu = f'({SD("M", ("A", chr(34)+"P"+chr(34)), ("B", "$B$5"))}-{SD("G", ("A", chr(34)+"P"+chr(34)), ("B", "$B$5"))})' if kind == 'ord' else SD('G', ('A', '"P"'), ('B', '$B$5'))
                    put(ws, f'{c}{r}', '=' + fu, fmt=NUM)
                else:
                    cap(ws, f'{c}{r}', None)
            elif kind == 'h':
                put(ws, f'{c}{r}', None, fill=GRIS)
        if kind not in ('h',):
            put(ws, f'H{r}', f'=B{r}+D{r}+F{r}', fmt=NUM, font=F_B); put(ws, f'I{r}', f'=C{r}+E{r}', fmt=NUM, font=F_B)
    ro, ri, rb = rows14['ord'][0], rows14['int'][0], rows14['extb'][0]
    for c in 'BCDEFG':
        put(ws, f'{c}{rows14["ext"][0]}', f'={c}{ri}+{c}{rb}', fmt=NUM, font=F_B)
        put(ws, f'{c}{rows14["tot"][0]}', f'={c}{ro}+{c}{rows14["ext"][0]}', fmt=NUM, font=F_B)
    pie(ws, 11 + len(conc) + 1, '0414', 'El año presupuestado de A (ordinario) y a) (interno, proyectos por endeudamiento) sale de DISTRIBUCION para el proyecto de B5. Copie la hoja para otro proyecto.')

    # -------------------------------------------------------------- 0415
    ws = sh['0415']; enc(ws, 'RESUMEN DE INVERSIONES', 15)
    head(ws, 6, 1, 7, 1, '(2) CÓDIGO CONTABLE / PRESUPUESTARIO / ECONÓMICO'); head(ws, 6, 2, 7, 2, '(3) DENOMINACIÓN'); head(ws, 6, 3, 7, 3, 'PARTIDA ASOCIADA (inversión bruta)')
    head(ws, 6, 4, 7, 4, '(4) INVERSIÓN BRUTA ACUMULADA AÑO REAL'); head(ws, 6, 5, 7, 5, '(5) INVERSIÓN BRUTA ACUMULADA ÚLTIMO AÑO ESTIMADO')
    head(ws, 6, 6, 6, 10, '(6) AÑO PRESUPUESTADO - INVERSIÓN BRUTA')
    for j, t in enumerate(Q + ['TOTAL']): head(ws, 7, 6 + j, 7, 6 + j, t)
    head(ws, 6, 11, 7, 11, '(7) VENTA Y/O DESINCORPORACIÓN DE ACTIVOS'); head(ws, 6, 12, 7, 12, '(8) INVERSIÓN BRUTA ACUMULADA AL 31/12')
    head(ws, 6, 13, 7, 13, '(9) DEPRECIACIÓN Y/O AMORTIZACIÓN ANUAL'); head(ws, 6, 14, 7, 14, '(10) INVERSIÓN NETA DEL EJERCICIO')
    ws.row_dimensions[7].height = 54
    widths(ws, {'A': 18, 'B': 46, 'C': 13})
    for c in range(4, 15): ws.column_dimensions[L(c)].width = 15
    MAP15 = {'1.2.1.01.01': '4.05.01.01', '1.2.1.01.02': '4.05.01.02', '1.2.1.01.03': '4.05.01.03', 'Conservación': '4.04.02',
             '1.2.3.01.02': '4.04.03', '1.2.3.01.03': '4.04.04', '1.2.3.01.04': '4.04.05', '1.2.3.01.05': '4.04.06', '1.2.3.01.06': '4.04.07',
             '1.2.3.01.08': '4.04.09', '1.2.4.01': '4.04.12.01', '1.2.4.02': '4.04.12.02', '1.2.4.03': '4.04.12.03', '1.2.4.04': '4.04.12.04',
             '1.2.4.05': '4.04.12.05', '1.2.4.99': '4.04.12.99'}
    EJ15 = {'Conservación': (200 * M, 320 * M, 0, 16 * M), '1.2.3.01.08': (40 * M, 46 * M, 0, 8 * M)}
    rows = []
    gc = False
    for c, n in INVL:
        if not c and n.startswith('Gastos Capitalizables'):
            gc = True; rows.append(('', 'GASTOS CAPITALIZABLES (PROPIAS DE LA INSTITUCIÓN)', 1, 'GC')); continue
        if gc:
            if c.startswith('4.'): rows.append((c, n, 2, 'gc'))
            elif not c: rows.append(('', n, 3, 'gc'))
            else: rows.append((c, n, 4, 'gc'))
            continue
        if c:
            rows.append((c, n, len(c.split('.')) - 2 if len(c.split('.')) > 3 else 1, ''))
        else:
            rows.append(('', n, 4, ''))   # Adquisición / Conservación (hijas de 1.2.3.01.01)
    # nivel: 1.2.1 -> 1, 1.2.1.01 -> 2, 1.2.1.01.01 -> 3; las filas sin código de PP&E -> 4
    def lvl(i):
        c, n, l, t = rows[i]
        if t == 'GC' or t == 'gc': return l
        if not c: return 4
        return len(c.split('.')) - 2
    r0 = 9; rowof15 = {}; hdrs = {}
    for i in range(len(rows)):
        kids = []
        for j in range(i + 1, len(rows)):
            if lvl(j) <= lvl(i): break
            kids.append(j)
        if kids: hdrs[i] = kids
    leaf_rows = []
    for i, (c, n, l, t) in enumerate(rows):
        r = r0 + i; key = c or n.split()[0].strip(',.;:')
        rowof15.setdefault(c or key, r)
        hd_ = i in hdrs
        fill = BANDA if (hd_ and lvl(i) == 1) else (GRIS if hd_ else None)
        put(ws, f'A{r}', c, font=F_B if hd_ else F_N, fill=fill, fmt=TXT)
        put(ws, f'B{r}', n, font=F_B if hd_ else F_N, fill=fill, al=Alignment(indent=max(0, lvl(i) - 1), wrap_text=True))
        if hd_:
            put(ws, f'C{r}', '', fill=fill)
            hijos = [r0 + j for j in hdrs[i] if j not in hdrs]
            for col in 'DEFGHIKM':
                put(ws, f'{col}{r}', '=' + ('+'.join(f'{col}{x}' for x in hijos) or '0'), font=F_B, fill=fill, fmt=NUM)
        else:
            leaf_rows.append(r)
            mp = MAP15.get(c) or MAP15.get(key)
            e15 = EJ15.get(c) or EJ15.get(key) if ex else None
            if t == 'gc':
                put(ws, f'C{r}', '', fill=None)
                for col in 'FGHI': cap(ws, f'{col}{r}', None)
            else:
                cap(ws, f'C{r}', mp, fmt=TXT)
                for j, col in enumerate('FGHI'):
                    put(ws, f'{col}{r}', f'=IF($C{r}="",0,{SD(DQ[j], ("D", f"$C{r}&{chr(34)}*{chr(34)}"))})', fmt=NUM)
            cap(ws, f'D{r}', e15[0] if e15 else None); cap(ws, f'E{r}', e15[1] if e15 else None)
            cap(ws, f'K{r}', e15[2] if e15 and e15[2] else None); cap(ws, f'M{r}', e15[3] if e15 else None)
        put(ws, f'J{r}', f'=SUM(F{r}:I{r})', fmt=NUM, font=F_B, fill=fill)
        put(ws, f'L{r}', f'=E{r}+J{r}-K{r}', fmt=NUM, fill=fill)
        put(ws, f'N{r}', f'=J{r}-K{r}-M{r}', fmt=NUM, fill=fill)
    r11 = r0 + len(rows)
    tops = [r0 + i for i in range(len(rows)) if lvl(i) == 1]
    put(ws, f'B{r11}', '(11) TOTALES', font=F_CAB, fill=CAB); put(ws, f'A{r11}', '', fill=CAB); put(ws, f'C{r11}', '', fill=CAB)
    for col in 'DEFGHIJKLMN': put(ws, f'{col}{r11}', '=' + '+'.join(f'{col}{x}' for x in tops), font=F_CAB, fill=CAB, fmt=NUM)
    ws.freeze_panes = 'D9'
    pie(ws, r11 + 2, '0415', 'NOTA: cada código contable de esta forma debe contenerlo el Balance General. La partida asociada (columna C) se puede cambiar.')
    gc_rows = [r0 + i for i, x in enumerate(rows) if x[3] in ('GC', 'gc')]
    mapped = [x for x in leaf_rows if x not in gc_rows]
    chk.dif('0415: la inversión bruta del año (cuentas con partida asociada) = partidas 4.04 y 4.05.01 de DISTRIBUCIÓN',
            '=' + '+'.join(f"'0415'!J{x}" for x in mapped) + f'-{SD("M", ("D", chr(34)+"4.04*"+chr(34)))}-{SD("M", ("D", chr(34)+"4.05.01*"+chr(34)))}')
    DEPTOT = f"'0415'!$M${r11}"

    # -------------------------------------------------------------- 0416 Estado de resultados
    ws = sh['0416']; enc(ws, 'ESTADO DE RESULTADOS', 11)
    head(ws, 6, 1, 7, 1, '(2) CÓDIGO CONTABLE'); head(ws, 6, 2, 7, 2, '(3) DENOMINACIÓN'); head(ws, 6, 3, 7, 3, 'ORIGEN 1 (ramo o partida)'); head(ws, 6, 4, 7, 4, 'ORIGEN 2')
    head(ws, 6, 5, 7, 5, '(4) AÑO REAL'); head(ws, 6, 6, 7, 6, '(5) ÚLTIMO AÑO ESTIMADO'); head(ws, 6, 7, 6, 11, '(6) AÑO PRESUPUESTADO')
    for j, t in enumerate(Q + ['TOTAL']): head(ws, 7, 7 + j, 7, 7 + j, t)
    widths(ws, {'A': 18, 'B': 50, 'C': 13, 'D': 13})
    for c in range(5, 12): ws.column_dimensions[L(c)].width = 15
    ws.row_dimensions[7].height = 30
    MAP16 = {'5.1.1.03': ('3.01.03', ''), '5.1.1.04': ('3.01.04', ''), '5.1.2.01': ('3.01.05', ''), '5.1.4.01': ('3.01.09', ''),
             '6.4.3.01': ('4.08.07', ''), '5.1.4.05': ('3.03.04', ''), '5.1.4.99': ('3.03.99', ''), '5.1.5.02': ('3.01.10.04', ''),
             '5.1.5.03': ('3.01.10.05', ''), '5.1.6.99': ('3.04', ''), '5.1.7.01': ('3.05.01', ''), '5.1.8.99': ('3.01.99', '3.01.11'), '5.2.9.99': ('3.02', ''),
             '6.1.1': ('4.01', ''), '6.1.2': ('4.02', ''), '6.1.3': ('4.03', ''), '6.1.4': ('DEP', ''), '6.2.1.01': ('4.08.02', ''),
             '6.3.1': ('4.07.01', '4.07.02'), '6.3.2.07': ('4.07.12.01', ''), '6.4.1.01': ('4.08.05', ''), '6.4.2.07': ('4.08.06.07', ''),
             '6.4.2.08': ('4.08.06.08', ''), '6.4.3.02': ('4.08.08', ''), '6.4.3.99': ('4.08.99', ''), '6.5.1': ('4.06', '')}
    rows = [x for x in ERL if x[0] != '3.2.5.02']
    sec = None; info = []
    for c, n in rows:
        if not c and n.startswith('INGRESOS CORRIENTES'): sec = 'I'
        if not c and n.startswith('GASTOS CORRIENTES'): sec = 'G'
        inv = c.startswith(('1.1.3', '2.1.2'))
        info.append((c, n, sec, inv))
    codes16 = [x[0] for x in info if x[0] and not x[3]]
    # montos anuales de ejemplo por línea
    def ej_ingreso(pref):
        return sum(x[6] for x in ING if x[2] and x[0].startswith(pref))
    ann = {}
    for c, (o1, o2) in MAP16.items():
        if o1 == 'DEP': ann[c] = 24 * M; continue
        v = 0
        for o in (o1, o2):
            if not o: continue
            v += ej_ingreso(o) if o.startswith('3') else tot_partida(o)
        ann[c] = v
    r0 = 9; rowof16 = {}
    sumrows = {'I': [], 'G': []}
    for i, (c, n, s, inv) in enumerate(info):
        r = r0 + i; rowof16[c or n] = r
    put(ws, 'B8', '', border=False)
    for i, (c, n, s, inv) in enumerate(info):
        r = r0 + i
        if not c and (n.startswith('INGRESOS') or n.startswith('GASTOS')):
            put(ws, f'A{r}', '', fill=CAB); put(ws, f'B{r}', n, font=F_CAB, fill=CAB)
            for col in 'CD': put(ws, f'{col}{r}', '', fill=CAB)
            continue
        if not c and n.startswith('Venta de Bienes'):       # venta neta = 5.1.4.01 - 6.4.3.01
            put(ws, f'B{r}', n + ' Netas', font=F_B, al=Alignment(indent=2))
            for col in 'EFGHIJK':
                put(ws, f'{col}{r}', f'={col}{rowof16["5.1.4.01"]}-{col}{rowof16["6.4.3.01"]}', fmt=NUM, font=F_B)
            continue
        hd_ = bool(c) and not inv and any(o != c and o.startswith(c + '.') for o in codes16)
        fill = GRIS if hd_ else None
        put(ws, f'A{r}', c, font=F_B if hd_ else F_N, fill=fill, fmt=TXT)
        put(ws, f'B{r}', n, font=F_B if hd_ else F_N, fill=fill, al=Alignment(indent=max(0, len(c.split('.')) - 2), wrap_text=True))
        if inv:
            for col in 'CDEFGHIJK': put(ws, f'{col}{r}', None, fill=GRIS)
            put(ws, f'B{r}', n, font=F_NOTA, al=Alignment(indent=3)); continue
        if hd_:
            kids = [rowof16[o] for o in codes16 if o.startswith(c + '.') and o != '6.4.3.01' and not any(o2 != o and o2.startswith(o + '.') for o2 in codes16)]
            if c == '5.1.4': kids.append(rowof16['6.4.3.01'])
            put(ws, f'C{r}', '', fill=fill); put(ws, f'D{r}', '', fill=fill)
            for col in 'EFGHIJ':
                put(ws, f'{col}{r}', '=' + '+'.join(('-' if info[k_ - r0][0] == '6.4.3.01' else '+') + f'{col}{k_}' for k_ in kids).lstrip('+'), font=F_B, fill=fill, fmt=NUM)
            put(ws, f'K{r}', f'=SUM(G{r}:J{r})', fmt=NUM, font=F_B, fill=fill)
            continue
        sumrows[s].append((r, -1 if c == '6.4.3.01' else 1))
        o1, o2 = MAP16.get(c, ('', ''))
        if o1 == 'DEP':
            put(ws, f'C{r}', 'DEPRECIACIÓN (0415)', font=F_NOTA); put(ws, f'D{r}', '')
            for j, col in enumerate('GHIJ'): put(ws, f'{col}{r}', f'={DEPTOT}/4', fmt=NUM)
        else:
            cap(ws, f'C{r}', o1 or None, fmt=TXT); cap(ws, f'D{r}', o2 or None, fmt=TXT)
            for j, col in enumerate('GHIJ'):
                def term(oc):
                    if s == 'I' and not c.startswith('6.'):
                        return f'IF({oc}{r}="",0,{SI(RQ[j], ("A", f"{oc}{r}&{chr(34)}*{chr(34)}"))})'
                    return f'IF({oc}{r}="",0,{SD(DQ[j], ("D", f"{oc}{r}&{chr(34)}*{chr(34)}"))})'
                put(ws, f'{col}{r}', f'={term("$C")}+{term("$D")}', fmt=NUM)
        a = ann.get(c, 0) if ex else 0
        cap(ws, f'E{r}', r3(a * 0.6) or None if ex else None); cap(ws, f'F{r}', r3(a * 0.85) or None if ex else None)
        put(ws, f'K{r}', f'=SUM(G{r}:J{r})', fmt=NUM, font=F_B)
    rr_ = r0 + len(info)
    tI, tG, tR = rr_, rr_ + 1, rr_ + 2
    put(ws, f'B{tI}', 'TOTAL INGRESOS CORRIENTES', font=F_B, fill=BANDA); put(ws, f'B{tG}', 'TOTAL GASTOS CORRIENTES', font=F_B, fill=BANDA)
    put(ws, f'A{tR}', '3.2.5.02', font=F_CAB, fill=CAB); put(ws, f'B{tR}', '(7) RESULTADO DEL EJERCICIO (INGRESO - GASTO)', font=F_CAB, fill=CAB)
    for col in 'EFGHIJK':
        put(ws, f'{col}{tI}', '=' + '+'.join(('-' if sg < 0 else '+') + f'{col}{x}' for x, sg in sumrows['I']).lstrip('+'), font=F_B, fill=BANDA, fmt=NUM)
        put(ws, f'{col}{tG}', '=' + '+'.join(f'{col}{x}' for x, sg in sumrows['G']), font=F_B, fill=BANDA, fmt=NUM)
        put(ws, f'{col}{tR}', f'={col}{tI}-{col}{tG}', font=F_CAB, fill=CAB, fmt=NUM)
    # ejemplo: ajustar "otros gastos" real/estimado para que el resultado coincida con el balance
    RES_REAL, RES_EST = 5 * M, -4 * M
    if ex:
        ingR = sum(r3(ann.get(info[x - r0][0], 0) * 0.6) * sg for x, sg in sumrows['I'])
        gasR = sum(r3(ann.get(info[x - r0][0], 0) * 0.6) for x, sg in sumrows['G'] if info[x - r0][0] != '6.4.3.99')
        ingE = sum(r3(ann.get(info[x - r0][0], 0) * 0.85) * sg for x, sg in sumrows['I'])
        gasE = sum(r3(ann.get(info[x - r0][0], 0) * 0.85) for x, sg in sumrows['G'] if info[x - r0][0] != '6.4.3.99')
        r99 = rowof16['6.4.3.99']
        ws[f'E{r99}'].value = ingR - gasR - RES_REAL; ws[f'F{r99}'].value = ingE - gasE - RES_EST
    ws.freeze_panes = 'E9'
    pie(ws, tR + 2, '0416', 'Las columnas C y D dicen de qué ramo o partida sale cada línea del año presupuestado (se pueden cambiar). Este resultado pasa al Balance General (3.2.5.02).')
    ERR = f"'0416'"
    chk.dif('0416: ingresos y gastos corrientes del año presupuestado = recursos y egresos corrientes (todas las cuentas asociadas)',
            f"=ABS({ERR}!$K${tI}-({SI('W', ('A', chr(34)+'3.01*'+chr(34)))}+{SI('W', ('A', chr(34)+'3.02*'+chr(34)))}+{SI('W', ('A', chr(34)+'3.03*'+chr(34)))}+{SI('W', ('A', chr(34)+'3.04*'+chr(34)))}+{SI('W', ('A', chr(34)+'3.05.01*'+chr(34)))}-{SD('M', ('D', chr(34)+'4.08.07*'+chr(34)))}))"
            f"+ABS({ERR}!$K${tG}-{DEPTOT}-({SD('M', ('D', chr(34)+'4.01*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.02*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.03*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.06*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.07.01*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.07.02*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.07.12.01*'+chr(34)))}+{SD('M', ('D', chr(34)+'4.08*'+chr(34)))}-{SD('M', ('D', chr(34)+'4.08.07*'+chr(34)))}))")
    ER_RES = tR

    # -------------------------------------------------------------- 0417 Presupuesto de caja
    ws = sh['0417']; enc(ws, 'PRESUPUESTO DE CAJA', 9)
    head(ws, 6, 1, 7, 1, '(2) CÓDIGO PRESUPUESTARIO'); head(ws, 6, 2, 7, 2, '(3) DENOMINACIÓN'); head(ws, 6, 3, 7, 3, '(4) AÑO REAL'); head(ws, 6, 4, 7, 4, '(5) ÚLTIMO AÑO ESTIMADO')
    head(ws, 6, 5, 6, 9, '(6) AÑO PRESUPUESTADO')
    for j, t in enumerate(Q + ['TOTAL']): head(ws, 7, 5 + j, 7, 5 + j, t)
    widths(ws, {'A': 16, 'B': 64})
    for c in range(3, 10): ws.column_dimensions[L(c)].width = 15
    codes17 = [c for c, n in CAJA if c]
    def desc(c):
        rc = raiz_py(c)
        return [o for o in codes17 if o != c and raiz_py(o).startswith(rc + '.')]
    SECC = ['INGRESOS CORRIENTES', 'INGRESOS DE CAPITAL', 'INGRESOS FINANCIEROS', 'DISMINUCIÓN DE ACTIVOS', 'INCREMENTO DE PASIVOS', 'INCREMENTO DE PATRIMONIO',
            'GASTOS DE CONSUMO/OPERACIÓN', 'OTROS GASTOS CORRIENTES', 'GASTOS DE CAPITAL', 'GASTOS FINANCIEROS', 'INCREMENTO DE ACTIVOS', 'DISMINUCIÓN DE PASIVOS', 'DISMINUCIÓN DE PATRIMONIO']
    r0 = 8; rowof17 = {}; secrows = {}; cur = None; lines = []
    for c, n in CAJA:
        lab = n.strip()
        if not c and lab in SECC: cur = lab; secrows[cur] = []
        lines.append((c, lab, cur))
    # montos anuales del ejemplo por línea (para real / estimado)
    def ann17(c):
        ex_ = desc(c); rc = raiz_py(c)
        if c.startswith('3'):
            v = sum(x[6] for x in ING if x[2] and x[0].startswith(rc))
            v -= sum(x[6] for x in ING if x[2] and any(x[0].startswith(raiz_py(o)) for o in ex_))
        else:
            v = tot_partida(rc) - sum(tot_partida(raiz_py(o)) for o in ex_)
        return v
    for i, (c, lab, s) in enumerate(lines):
        rowof17[c or lab] = r0 + i
    for i, (c, lab, s) in enumerate(lines):
        r = r0 + i
        if not c:
            put(ws, f'A{r}', '', fill=BANDA); put(ws, f'B{r}', lab, font=F_B, fill=BANDA)
            continue
        neg = c.startswith('4.08.07')
        put(ws, f'A{r}', c, fmt=TXT); put(ws, f'B{r}', lab, al=Alignment(indent=1))
        secrows[s].append((r, -1 if neg else 1))
        ex_ = desc(c); rc = raiz_py(c)
        for j, col in enumerate('EFGH'):
            if c.startswith('3'):
                f_ = SI(RQ[j], ('A', f'"{rc}*"')) + ''.join('-' + SI(RQ[j], ('A', f'"{raiz_py(o)}*"')) for o in ex_)
            else:
                f_ = SD(DQ[j], ('D', f'"{rc}*"')) + ''.join('-' + SD(DQ[j], ('D', f'"{raiz_py(o)}*"')) for o in ex_)
            put(ws, f'{col}{r}', '=' + f_, fmt=NUM, fill=GRIS if c.startswith(('3.13', '4.12')) else None)
        a = ann17(c) if ex else 0
        cap(ws, f'C{r}', r3(a * 0.6) or None if ex else None); cap(ws, f'D{r}', r3(a * 0.85) or None if ex else None)
        put(ws, f'I{r}', f'=SUM(E{r}:H{r})', fmt=NUM, font=F_B)
    def fsum(col, s):
        return '+'.join(('-' if sg < 0 else '+') + f'{col}{x}' for x, sg in secrows[s]).lstrip('+') or '0'
    for s in SECC:
        if s in ('GASTOS DE CONSUMO/OPERACIÓN', 'OTROS GASTOS CORRIENTES'): pass
        r = rowof17[s]
        for col in 'CDEFGHI': put(ws, f'{col}{r}', '=' + fsum(col, s), fmt=NUM, font=F_B, fill=BANDA)
    rS, rSI, rGC, rTG, rSF = rowof17['SALDO INICIAL (CAJA Y BANCOS)'], rowof17['SALDO INICIAL + INGRESOS + FUENTES'], rowof17['GASTOS CORRIENTES'], rowof17['TOTAL GASTOS'], rowof17['SALDO FINAL (CAJA Y BANCO)']
    ING_S, GAS_S = SECC[:6], SECC[6:]
    for col in 'CDEFGHI':
        put(ws, f'{col}{rGC}', f'={col}{rowof17["GASTOS DE CONSUMO/OPERACIÓN"]}+{col}{rowof17["OTROS GASTOS CORRIENTES"]}', fmt=NUM, font=F_B, fill=BANDA)
        put(ws, f'{col}{rSI}', f'={col}{rS}+' + '+'.join(f'{col}{rowof17[s]}' for s in ING_S), fmt=NUM, font=F_B, fill=BANDA)
        put(ws, f'{col}{rTG}', '=' + '+'.join(f'{col}{rowof17[s]}' for s in GAS_S), fmt=NUM, font=F_B, fill=BANDA)
        put(ws, f'{col}{rSF}', f'={col}{rSI}-{col}{rTG}', fmt=NUM, font=F_CAB, fill=CAB)
    for r_ in (rS, rSF): put(ws, f'A{r_}', '', fill=CAB); put(ws, f'B{r_}', ws[f'B{r_}'].value, font=F_CAB, fill=CAB)
    SALDO_REAL0 = 30 * M
    cap(ws, f'C{rS}', SALDO_REAL0 if ex else None)
    put(ws, f'D{rS}', f'=C{rSF}', fmt=NUM, font=F_CAB, fill=CAB)
    put(ws, f'E{rS}', f'=D{rSF}', fmt=NUM, font=F_CAB, fill=CAB)
    for a, b in zip('FGH', 'EFG'): put(ws, f'{a}{rS}', f'={b}{rSF}', fmt=NUM, font=F_CAB, fill=CAB)
    put(ws, f'I{rS}', f'=E{rS}', fmt=NUM, font=F_CAB, fill=CAB)
    for col in 'I':
        put(ws, f'{col}{rSI}', f'={col}{rS}+' + '+'.join(f'{col}{rowof17[s]}' for s in ING_S), fmt=NUM, font=F_B, fill=BANDA)
    if ex:   # ajustar gastos de personal real / estimado para que el saldo final real sea 35 y el estimado 40 (millones)
        rP = rowof17['4.01.00.00.00']
        totI_R = sum(r3(ann17(c) * 0.6) * (-1 if c.startswith('4.08.07') else 1) for c, lab, s in lines if c and s in ING_S)
        totG_R = sum(r3(ann17(c) * 0.6) for c, lab, s in lines if c and s in GAS_S and c != '4.01.00.00.00')
        totI_E = sum(r3(ann17(c) * 0.85) * (-1 if c.startswith('4.08.07') else 1) for c, lab, s in lines if c and s in ING_S)
        totG_E = sum(r3(ann17(c) * 0.85) for c, lab, s in lines if c and s in GAS_S and c != '4.01.00.00.00')
        ws[f'C{rP}'].value = SALDO_REAL0 + totI_R - totG_R - 35 * M
        ws[f'D{rP}'].value = 35 * M + totI_E - totG_E - 40 * M
    pie(ws, rSF + 2, '0417', 'NOTA: no se registran para el año presupuestado las cuentas 3.13 incremento de patrimonio ni 4.12 disminución de patrimonio (gris). '
        'El saldo inicial de cada período es el saldo final del anterior.')
    CJ = "'0417'"
    chk.dif('0417: los recursos y los egresos de caja del año presupuestado = 0409 y DISTRIBUCIÓN (todos los códigos tienen línea)',
            f'=ABS({CJ}!$I${rSI}-{CJ}!$I${rS}-{R9}!$I$9)+ABS({CJ}!$I${rTG}-{DT})')
    chk.dif('0417: el saldo final de caja no es negativo en ningún trimestre', '=' + '+'.join(f'MIN(0,{CJ}!${c}${rSF})' for c in 'EFGH'))

    # -------------------------------------------------------------- 0418 Balance general
    ws = sh['0418']; enc(ws, 'BALANCE GENERAL', 9)
    head(ws, 6, 1, 7, 1, '(2) CÓDIGO'); head(ws, 6, 2, 7, 2, '(3) DENOMINACIÓN'); head(ws, 6, 3, 7, 3, '(4) SALDO AÑO REAL'); head(ws, 6, 4, 7, 4, '(5) SALDO ÚLTIMO AÑO ESTIMADO')
    head(ws, 6, 5, 6, 8, '(6) SALDO AÑO PRESUPUESTADO')
    for j, t in enumerate(Q): head(ws, 7, 5 + j, 7, 5 + j, t)
    head(ws, 6, 9, 7, 9, '(7) VARIACIÓN ANUAL')
    widths(ws, {'A': 16, 'B': 66})
    for c in range(3, 10): ws.column_dimensions[L(c)].width = 15
    EJB = {'1.1.1.01.02.01': (35 * M, 40 * M), '1.1.2.03.99': (12 * M, 10 * M), '1.2.3.01.01': (200 * M, 320 * M), '2.2.5.01.01': (20 * M, 30 * M),
           '1.2.3.01.08': (40 * M, 46 * M), '2.2.5.01.08': (8 * M, 12 * M), '2.1.1.04': (9 * M, 8 * M), '3.2.1.01': (100 * M, 100 * M),
           '3.2.2.01.02': (120 * M, 240 * M), '3.2.5.01': (25 * M, 30 * M), '3.2.5.02': (RES_REAL, RES_EST)}
    lines = []; sec = 'A'; seen_contra = set()
    for c, n in BAL:
        if c == '2' and n.strip().upper() == 'PASIVO': sec = 'P'
        if c == '3': sec = 'T'
        kind = 'code' if c else ('neto' if re.search(r'neto', n, re.I) else ('total' if n.upper().startswith(('TOTAL', '(8)')) else 'cap'))
        contra = bool(c) and sec == 'A' and c.startswith(('2.2.4', '2.2.5'))
        lines.append([c, n.strip(), sec, kind, contra])
    def lvlb(i):
        c, n, s, k, ct = lines[i]
        if k == 'cap': return 9 if not n.startswith('Gastos Capitalizables') else 3
        return len(c.split('.'))
    r0 = 9; rowofb = {}
    for i, x in enumerate(lines):
        rowofb.setdefault(x[0] or x[1], r0 + i)
    # bloques de cada fila de código (no contrapartida)
    detail_b = []; blocks = {}
    for i, (c, n, s, k, ct) in enumerate(lines):
        if k not in ('code', 'cap') or ct: continue
        kids = []
        for j in range(i + 1, len(lines)):
            cj, nj, sj, kj, ctj = lines[j]
            if kj in ('neto', 'total'): continue
            if ctj or kj == 'cap' and lvlb(j) > lvlb(i):
                kids.append(j); continue
            if kj == 'code' and not cj.startswith(c + '.'): break          # sólo cuentas que cuelgan de este código
            if lvlb(j) <= lvlb(i): break
            kids.append(j)
        if any(not lines[j][4] for j in kids): blocks[i] = kids      # una cuenta seguida sólo de su 'Menos:' no es total
    def es_det(j):
        return j not in blocks and lines[j][3] in ('code', 'cap')
    # movimientos del año presupuestado por cuenta
    CUM = lambda fn, q: '+'.join(fn(k) for k in range(q + 1))
    def ingq(pref, q): return CUM(lambda k: SI(RQ[k], ('A', f'"{pref}*"')), q)
    def gasq(pref, q): return CUM(lambda k: SD(DQ[k], ('D', f'"{pref}*"')), q)
    FLOW = {'1.1.2.03.99': lambda q: f'-({ingq("3.11.02", q)})-({ingq("3.11.03", q)})+({gasq("4.05.06", q)})+({gasq("4.05.20", q)})',
            '2.1.1.04': lambda q: f'+({ingq("3.12", q)})-({gasq("4.11", q)})',
            '3.2.1.01': lambda q: f'+({ingq("3.13", q)})-({ingq("3.13.04", q)})-({gasq("4.12", q)})',
            '3.2.2.01.01': lambda q: f'+({ingq("3.05.02.01", q)})', '3.2.2.01.02': lambda q: f'+({ingq("3.05.02.03", q)})',
            '3.2.2.01.03': lambda q: f'+({ingq("3.05.02.05", q)})', '3.2.2.02.01': lambda q: f'+({ingq("3.05.02.02", q)})+({ingq("3.05.02.04", q)})',
            '3.2.2.02.02': lambda q: f'+({ingq("3.05.02.06", q)})'}
    r15 = {k: v for k, v in rowof15.items()}
    for i, (c, n, s, k, ct) in enumerate(lines):
        r = r0 + i
        if k == 'total':
            put(ws, f'A{r}', '', fill=CAB); put(ws, f'B{r}', n, font=F_CAB, fill=CAB); continue
        if k == 'neto':
            put(ws, f'B{r}', n, font=F_NOTA, al=Alignment(indent=3))
            for col in 'CDEFGHI': put(ws, f'{col}{r}', f'={col}{r-2}-{col}{r-1}', fmt=NUM, font=F_NOTA)
            continue
        hd_ = i in blocks
        lv = lvlb(i) if k == 'code' else 4
        fill = BANDA if (hd_ and lv <= 2) else (GRIS if hd_ else None)
        put(ws, f'A{r}', c, font=F_B if hd_ else F_N, fill=fill, fmt=TXT)
        put(ws, f'B{r}', n, font=F_B if hd_ else F_N, fill=fill, al=Alignment(indent=min(5, max(0, lv - 1)), wrap_text=True))
        if hd_:
            for col in 'CDEFGH':
                terms = [('-' if lines[j][4] else '+') + f'{col}{r0+j}' for j in blocks[i] if es_det(j)]
                put(ws, f'{col}{r}', '=' + (''.join(terms).lstrip('+') or '0'), font=F_B, fill=fill, fmt=NUM)
            put(ws, f'I{r}', f'=H{r}-D{r}', font=F_B, fill=fill, fmt=NUM)
            continue
        primera = rowofb.get(c) == r
        e = EJB.get(c) if (ex and primera) else None
        cap(ws, f'C{r}', e[0] if e else None); cap(ws, f'D{r}', e[1] if e else None)
        for q, col in enumerate('EFGH'):
            if not primera:
                fo = f'=D{r}'
            elif c == '1.1.1.01.02.01':
                otros = [r0 + j for j, x in enumerate(lines) if x[0].startswith('1.1.1.01.') and x[0] != c and es_det(j)]
                fo = f"={CJ}!{'EFGH'[q]}{rSF}" + ''.join(f'-D{x}' for x in otros)
            elif c == '3.2.5.02':
                fo = '=' + '+'.join(f"{ERR}!{'GHIJ'[k_]}{ER_RES}" for k_ in range(q + 1))
            elif c == '3.2.5.01':
                fo = f'=D{r}+D{rowofb["3.2.5.02"]}+({ingq("3.13.04", q)})'
            elif c.startswith(('2.2.5.01', '2.2.5.02')) and ct:
                asset = ('1.2.3.01.' if c.startswith('2.2.5.01') else '1.2.4.') + c.split('.')[-1]
                ra = r15.get(asset)
                fo = f"=D{r}+'0415'!M{ra}/4*{q+1}" if ra else f'=D{r}'
            elif c in r15 and c.startswith(('1.2.1', '1.2.3', '1.2.4')):
                ra = r15[c]
                fo = f"=D{r}+" + '+'.join(f"'0415'!{'FGHI'[k_]}{ra}" for k_ in range(q + 1)) + f"-'0415'!K{ra}/4*{q+1}"
            elif c in FLOW:
                fo = f'=D{r}{FLOW[c](q)}'
            else:
                fo = f'=D{r}'
            put(ws, f'{col}{r}', fo, fmt=NUM)
        put(ws, f'I{r}', f'=H{r}-D{r}', fmt=NUM)
    rlast = r0 + len(lines)
    rA, rP, rT = rowofb['1'], rowofb['2'], rowofb['3']
    for i, (c, n, s, k, ct) in enumerate(lines):
        if k != 'total': continue
        r = r0 + i; tgt = {'TOTAL ACTIVO CORRIENTE': '1.1', 'TOTAL ACTIVO NO CORRIENTE': '1.2', 'TOTAL ACTIVO': '1', 'TOTAL PASIVO CORRIENTE': '2.1',
                           'TOTAL PASIVO NO CORRIENTE': '2.2', 'TOTAL PASIVO': '2', 'TOTAL PATRIMONIO INSTITUCIONAL': '3.2'}.get(n.upper().strip())
        for col in 'CDEFGHI':
            if tgt: put(ws, f'{col}{r}', f'={col}{rowofb[tgt]}', font=F_CAB, fill=CAB, fmt=NUM)
            else: put(ws, f'{col}{r}', f'={col}{rP}+{col}{rT}', font=F_CAB, fill=CAB, fmt=NUM)
    put(ws, f'B{rlast}', 'DIFERENCIA: ACTIVO - (PASIVO + PATRIMONIO)  (debe ser cero)', font=F_B, fill=BANDA)
    for col in 'CDEFGH': put(ws, f'{col}{rlast}', f'={col}{rA}-{col}{rP}-{col}{rT}', font=F_B, fill=BANDA, fmt=NUM)
    ws.freeze_panes = 'C9'
    pie(ws, rlast + 2, '0418', 'Sólo se escriben los saldos del año real y del último estimado (columnas C y D). El año presupuestado se calcula: bancos = caja (0417); '
        'activos fijos = inversión (0415) menos depreciación; resultado = 0416; transferencias de capital recibidas = 0409; cuentas por cobrar y por pagar = fuentes y aplicaciones.')
    BL = "'0418'"
    chk.dif('0418: el balance cuadra en el año real, el último estimado y los cuatro trimestres', '=' + '+'.join(f'ABS({BL}!{c}{rlast})' for c in 'CDEFGH'))
    rcb = rowofb['1.1.1.01']
    chk.dif('0418 / 0417: caja y bancos del balance = saldo final de caja (año real y último estimado)', f'=ABS({BL}!C{rcb}-{CJ}!C{rSF})+ABS({BL}!D{rcb}-{CJ}!D{rSF})')
    chk.dif('0418 / 0416: resultado del ejercicio del balance = Estado de Resultados (año real y último estimado)',
            f'=ABS({BL}!C{rowofb["3.2.5.02"]}-{ERR}!E{ER_RES})+ABS({BL}!D{rowofb["3.2.5.02"]}-{ERR}!F{ER_RES})')
    det_b = {lines[j][0] for j in range(len(lines)) if es_det(j) and lines[j][0]}
    pares = [(c, r15[c]) for c in r15 if c and c.startswith(('1.2.1', '1.2.3', '1.2.4')) and c in det_b]
    chk.dif('0415 / 0418: inversión acumulada del último año estimado = saldo de esas cuentas en el balance',
            '=' + '+'.join(f"ABS('0415'!E{ra}-{BL}!D{rowofb[c]})" for c, ra in pares))

    # -------------------------------------------------------------- 0419
    ws = sh['0419']; enc(ws, 'RELACIÓN DE DEUDAS POR SERVICIOS BÁSICOS', 7)
    for j, t in enumerate(['(2) DENOMINACIÓN DE SERVICIOS', '(3) SALDO AÑO REAL', '(4) SALDO ÚLTIMO AÑO ESTIMADO']): head(ws, 6, 1 + j, 7, 1 + j, t)
    head(ws, 6, 4, 6, 5, '(5) VARIACIÓN DEUDA'); head(ws, 7, 4, 7, 4, 'DISMINUCIÓN'); head(ws, 7, 5, 7, 5, 'INCREMENTO')
    head(ws, 6, 6, 7, 6, '(6) SALDO AÑO PRESUPUESTADO'); head(ws, 6, 7, 7, 7, '(7) INTERESES A CAUSAR AÑO PRESUPUESTADO')
    widths(ws, {'A': 40, 'B': 16, 'C': 16, 'D': 16, 'E': 16, 'F': 18, 'G': 18})
    ws.row_dimensions[7].height = 30
    SERV = ['ELECTRICIDAD', 'GAS', 'AGUA', 'TELÉFONO', 'SERVICIO DE COMUNICACIONES', 'SERVICIO DE ASEO URBANO Y DOMICILIARIO', 'SERVICIO DE CONDOMINIO']
    for k, s_ in enumerate(SERV):
        r = 8 + k; put(ws, f'A{r}', s_)
        vals = {0: (1.2 * M, 0.9 * M, 0.9 * M, 0), 4: (0.3 * M, 0.2 * M, 0.2 * M, 0)}.get(k) if ex else None
        for j, c in enumerate('BCDE'): cap(ws, f'{c}{r}', vals[j] or None if vals else None)
        put(ws, f'F{r}', f'=C{r}-D{r}+E{r}', fmt=NUM, font=F_B); cap(ws, f'G{r}', None)
    put(ws, 'A15', '(8) TOTAL', font=F_CAB, fill=CAB)
    for c in 'BCDEFG': put(ws, f'{c}15', f'=SUM({c}8:{c}14)', font=F_CAB, fill=CAB, fmt=NUM)
    pie(ws, 17, '0419')

    # -------------------------------------------------------------- CONVERSION
    CO.escribir_hoja(sh['CONVERSION'], CONV, '0420', 'filas de DISTRIBUCION de tipo P, proyecto', CONV_HOJAS, put, cap, head, widths, F_TIT, F_NOTA, F_B, TXT, CEN, WRAP)

    # -------------------------------------------------------------- 0420
    ws = sh['0420']; pagina(ws, landscape=False)
    for i, f in enumerate(LINEAS): put(ws, f'A{i+1}', f, font=F_B, border=False)
    ws.merge_cells('A4:C4'); put(ws, 'A4', 'CUENTA AHORRO-INVERSIÓN-FINANCIAMIENTO DE LOS ENTES DESCENTRALIZADOS SIN FINES EMPRESARIALES', font=F_TIT, al=CEN, border=False)
    ws.merge_cells('A5:C5'); put(ws, 'A5', '(En Bolívares)', al=CEN, border=False)
    head(ws, 6, 1, 6, 1, '(2) CÓDIGO CLASIFICADOR ECONÓMICO'); head(ws, 6, 2, 6, 2, '(3) DENOMINACIÓN'); head(ws, 6, 3, 6, 3, '(4) AÑO PRESUPUESTADO')
    ws.row_dimensions[6].height = 30
    widths(ws, {'A': 20, 'B': 80, 'C': 20, 'D': 2, 'E': 16, 'F': 18})
    rows = [list(x) for x in C0420 if x[0]]
    def ins(before_code, items):
        i = next(k for k, x in enumerate(rows) if x[0] == before_code)
        for it in reversed(items): rows.insert(i, it)
    ins('1.1.0.0.0.0.00.00.0', [['', '1. CUENTA CORRIENTE']])
    ins('1.1.3.0.0.0.00.00.0', [['', '1.3 RESULTADO ECONÓMICO EN CUENTA CORRIENTE: AHORRO / (DESAHORRO) / EQUILIBRIO'], ['', '2. CUENTA CAPITAL'], ['', 'Ahorro / desahorro en cuenta corriente']])
    ins('1.2.0.0.0.0.00.00.0', [['', '2.3 RESULTADO FINANCIERO: SUPERÁVIT / (DÉFICIT) / EQUILIBRIO'], ['', '3. CUENTA FINANCIERA']])
    ins('2.2.0.0.0.0.00.00.0', [['', 'SUPERÁVIT FINANCIERO']])
    rows.append(['', 'DÉFICIT FINANCIERO'])
    codes = [x[0] for x in rows if x[0]]
    T20 = totales_fijos(codes)
    rowof20 = {}
    for i, (c, n) in enumerate(rows): rowof20[c or n] = 7 + i
    RR = lambda code: f'$C${rowof20[code]}'
    last = 6 + len(rows)
    ah = f'({RR("1.1.0.0.0.0.00.00.0")}-{RR("2.1.1.0.0.0.00.00.0")})'
    rf = f'({ah}+{RR("1.1.3.0.0.0.00.00.0")}-{RR("2.1.2.0.0.0.00.00.0")})'
    DESC = '2.1.1.0.1.7.00.00.0'
    for i, (c, n) in enumerate(rows):
        r = 7 + i
        if not c:
            lab = n
            if lab[0].isdigit() and 'CUENTA' in lab and 'RESULTADO' not in lab:
                put(ws, f'A{r}', '', fill=BANDA); put(ws, f'B{r}', lab, font=F_B, fill=BANDA); put(ws, f'C{r}', '', fill=BANDA); continue
            fo = {'1.3': f'={ah}', 'Ahor': f'={ah}', '2.3': f'={rf}', 'SUPE': f'=MAX(0,{rf})', 'DÉFI': f'=MAX(0,-{rf})'}[lab[:4] if lab[:4] in ('Ahor', 'SUPE', 'DÉFI') else lab[:3]]
            put(ws, f'A{r}', '', fill=CAB); put(ws, f'B{r}', lab, font=F_CAB, fill=CAB); put(ws, f'C{r}', fo, font=F_CAB, fill=CAB, fmt=NUM)
            continue
        hd_ = c in T20
        lv = len(raiz_py(c).split('.'))
        fill = BANDA if (hd_ and lv <= 3) else (GRIS if hd_ else None)
        put(ws, f'A{r}', c, font=F_B if hd_ else F_N, fill=fill, fmt=TXT)
        put(ws, f'B{r}', re.sub(r'^\d\.\d\s+', '', n), font=F_B if hd_ else F_N, fill=fill, al=Alignment(indent=min(6, max(0, lv - 2))))
        put(ws, f'F{r}', raiz_py(c), font=F_NOTA)
        if hd_:
            fo = f'=SUMIFS($E$7:$E${last},$A$7:$A${last},F{r}&".*")'
            if c == '1.1.0.0.0.0.00.00.0':
                fo = f'={RR("1.1.1.0.0.0.00.00.0")}+{RR("1.1.2.0.0.0.00.00.0")}-{RR(DESC)}'
            if c == '2.1.1.0.0.0.00.00.0':
                fo = f'=SUMIFS($E$7:$E${last},$A$7:$A${last},F{r}&".*")-{RR(DESC)}'
            put(ws, f'C{r}', fo, font=F_B, fill=fill, fmt=NUM)
        else:
            src = (f"=SUMIFS({R9}!$W${I0}:$W${I1},{R9}!$R${I0}:$R${I1},A{r})" if c.startswith('1.') else
                   f"=SUMIFS({DS}!$M${D0}:$M${D1},{DS}!$X${D0}:$X${D1},A{r})")
            put(ws, f'E{r}', src, font=F_NOTA, fmt=NUM); put(ws, f'C{r}', f'=E{r}', fmt=NUM); put(ws, f'G{r}', f'=A{r}', font=F_NOTA)
    ws.column_dimensions['E'].hidden = True; ws.column_dimensions['F'].hidden = True; ws.column_dimensions['G'].hidden = True
    nombre(wb, 'LINEAS_0420', f"'0420'!$G$7:$G${last}")
    chk.conteo('DISTRIBUCIÓN: filas cuyo código económico no es línea de detalle de la Forma 0420 (ver hoja CONVERSION, filas en rojo)',
               f'=SUMPRODUCT(({DS}!$X${D0}:$X${D1}<>"")*({DS}!$X${D0}:$X${D1}<>"SIN CONVERSIÓN")*(COUNTIF(LINEAS_0420,{DS}!$X${D0}:$X${D1})=0))')
    ws.freeze_panes = 'C7'; ws.print_area = f'A1:C{last}'; ws.print_title_rows = '6:6'
    pie(ws, last + 2, '0420', 'Los recursos salen de 0409 (código económico) y los egresos de DISTRIBUCION a través de la hoja CONVERSION.')
    A20 = "'0420'"
    chk.dif('0420: todos los recursos de 0409 llegan a la cuenta (códigos económicos válidos y de detalle)',
            f'=SUMIFS({A20}!$E$7:$E${last},{A20}!$A$7:$A${last},"1.*")-{R9}!$I$9')
    chk.dif('0420: todos los egresos llegan a la cuenta', f'=SUMIFS({A20}!$E$7:$E${last},{A20}!$A$7:$A${last},"2.*")-{DT}')
    chk.dif('0420: la cuenta cierra (resultado financiero + fuentes - aplicaciones = 0)',
            f"={A20}!$C${rowof20['2.3 RESULTADO FINANCIERO: SUPERÁVIT / (DÉFICIT) / EQUILIBRIO']}+{A20}!{RR('1.2.0.0.0.0.00.00.0')}-{A20}!{RR('2.2.0.0.0.0.00.00.0')}")

    # -------------------------------------------------------------- 0421
    ws = sh['0421']; enc(ws, 'RESUMEN DE SERIE ESTADÍSTICAS', 7)
    head(ws, 6, 1, 7, 2, '(2) CONCEPTOS'); head(ws, 6, 3, 6, 7, 'AÑOS')
    for j, t in enumerate(['="(3) AÑO REAL "&(PERIODO-4)', '="(4) AÑO REAL "&(PERIODO-3)', '="(5) AÑO REAL "&(PERIODO-2)', '="(6) ÚLTIMO AÑO ESTIMADO "&(PERIODO-1)', '="(7) AÑO PRESUPUESTADO "&PERIODO']):
        head(ws, 7, 3 + j, 7, 3 + j, t)
    widths(ws, {'A': 26, 'B': 52, 'C': 16, 'D': 16, 'E': 16, 'F': 18, 'G': 18})
    ws.row_dimensions[7].height = 30
    X = lambda code: f"{A20}!{RR(code)}"
    conc = [('INFORMACIÓN FINANCIERA', None), ('INGRESOS CORRIENTES', 'Ingresos Propios/Operación', f'={X("1.1.1.2.3.0.00.00.0")}+{X("1.1.1.2.4.0.00.00.0")}'),
            (None, 'Transferencias y Donaciones del Sector Público', f'={X("1.1.1.2.6.2.00.00.0")}+{X("1.1.2.0.4.2.00.00.0")}'),
            (None, 'Otros Ingresos Corrientes', f'={X("1.1.0.0.0.0.00.00.0")}-G{{r1}}-G{{r2}}'),
            ('GASTOS CORRIENTES', 'Gastos de Consumo/Operación', f'={X("2.1.1.0.1.0.00.00.0")}-{X(DESC)}'), (None, 'Intereses y Gastos Financieros', f'={X("2.1.1.0.3.0.00.00.0")}'),
            (None, 'Otros Gastos Corrientes', f'={X("2.1.1.0.0.0.00.00.0")}-G{{r4}}-G{{r5}}'),
            ('GESTIÓN ECONÓMICA', 'Ahorro / (Desahorro) / Equilibrio', f'={A20}!$C${rowof20["1.3 RESULTADO ECONÓMICO EN CUENTA CORRIENTE: AHORRO / (DESAHORRO) / EQUILIBRIO"]}'),
            (None, 'Recursos de Capital', f'={X("1.1.3.0.0.0.00.00.0")}'), (None, 'Transferencias y Donaciones de Capital (Recibidas)', f'={X("1.1.3.0.2.0.00.00.0")}'),
            (None, 'Inversión Real', f'={X("2.1.2.0.1.0.00.00.0")}'),
            (None, 'Superávit / (Déficit) Financiero / Equilibrio', f'={A20}!$C${rowof20["2.3 RESULTADO FINANCIERO: SUPERÁVIT / (DÉFICIT) / EQUILIBRIO"]}'),
            (None, 'Ajustes Contables', 'CAP'),
            ('SITUACIÓN PATRIMONIAL', 'Activo', f'={BL}!H{rA}'), (None, 'Pasivo', f'={BL}!H{rP}'), (None, 'Patrimonio', f'={BL}!H{rT}'),
            ('PRESUPUESTO', 'Proyectos', f"='0405'!P{P05[0]}"), (None, 'Acciones Centralizadas', f"='0405'!P{P05[1]}"), (None, 'Total Presupuesto', '=G{r16}+G{r17}'),
            ('(8) CANTIDAD DE RECURSOS HUMANOS', 'Empleados y Obreros (incluye al personal contratado)', f"='0403'!S{R03T}"),
            (None, 'Pensionados y Jubilados', f"='0404'!P{R04T}"),
            ('(9) PROYECTOS / ACCIONES CENTRALIZADAS (asignación)', 'Proyectos', f"='0405'!P{P05[0]}"), (None, 'Acciones Centralizadas', f"='0405'!P{P05[1]}")]
    r = 8; idx = {}
    EJ21 = [0.35, 0.45, 0.6, 0.85]
    for k, it in enumerate(conc):
        if it[1] is None:
            ws.merge_cells(f'A{r}:G{r}'); put(ws, f'A{r}', it[0], font=F_B, fill=BANDA); r += 1; continue
        g_, t, fo = it
        idx[len(idx) + 1] = r
        put(ws, f'A{r}', g_ or '', font=F_B); put(ws, f'B{r}', t)
        intro = t in ('Empleados y Obreros (incluye al personal contratado)', 'Pensionados y Jubilados')
        fo2 = fo.replace('{r1}', str(idx.get(1, 0))).replace('{r2}', str(idx.get(2, 0))).replace('{r4}', str(idx.get(4, 0))).replace('{r5}', str(idx.get(5, 0))) \
                .replace('{r16}', str(idx.get(16, 0))).replace('{r17}', str(idx.get(17, 0)))
        if fo == 'CAP': cap(ws, f'G{r}', None)
        else: put(ws, f'G{r}', fo2, fmt=INT if intro else NUM, font=F_B)
        for j, c in enumerate('CDEF'):
            cap(ws, f'{c}{r}', None, fmt=INT if intro else NUM)
        r += 1
    if ex:   # serie de ejemplo: fracción del año presupuestado (se escribe como número, no fórmula)
        pass
    pie(ws, r + 1, '0421', 'Notas: n = año presupuestado (se calcula solo). Los años reales deben corresponderse con los Estados Financieros Auditados.')

    # -------------------------------------------------------------- 0422
    ws = sh['0422']; enc(ws, 'PRECIOS Y / O TARIFAS PROMEDIOS', 6)
    for j, t in enumerate(['(2) PRODUCTOS Y/O SERVICIOS OFRECIDOS', '(3) AÑO DE VIGENCIA DEL PRECIO Y/O TARIFA ESTABLECIDO', '(4) UNIDAD DE MEDIDA DEL PRODUCTO Y/O SERVICIO']):
        head(ws, 6, 1 + j, 7, 1 + j, t)
    head(ws, 6, 4, 6, 6, '(5) PRECIOS Y TARIFAS')
    for j, t in enumerate(['AÑO REAL', 'ÚLTIMO AÑO ESTIMADO', 'AÑO PRESUPUESTADO']): head(ws, 7, 4 + j, 7, 4 + j, t)
    widths(ws, {'A': 46, 'B': 18, 'C': 22, 'D': 16, 'E': 16, 'F': 16}); ws.row_dimensions[6].height = 40
    EJ22 = [('Alquiler de cancha deportiva', 2026, 'Hora', 400, 600, 800), ('Uso de piscina', 2026, 'Persona / mes', 250, 350, 450)]
    for k in range(15):
        r = 8 + k; e_ = EJ22[k] if ex and k < len(EJ22) else None
        cap(ws, f'A{r}', e_[0] if e_ else None, fmt=TXT); cap(ws, f'B{r}', e_[1] if e_ else None, fmt='0'); cap(ws, f'C{r}', e_[2] if e_ else None, fmt=TXT)
        for j, c in enumerate('DEF'): cap(ws, f'{c}{r}', e_[3 + j] if e_ else None)
    pie(ws, 24, '0422')

    # -------------------------------------------------------------- GUIA
    pasos = [('1. 0401 y 0402', 'Identificación del ente (encabeza todos los formularios) y textos de la política presupuestaria.'),
             ('2. CATEGORIAS', 'Proyectos (código Sipes, plazo, meta, responsable, objetivo histórico, datos multianuales) y acciones centralizadas.'),
             ('3. CATALOGO', 'Partidas que usará el ente, con el monto del año real y del último año estimado.'),
             ('4. DISTRIBUCION', 'El gasto del año presupuestado: una fila por estructura, partida y fuente, con el % de cada trimestre y el receptor de las transferencias.'),
             ('5. 0409', 'Recursos: código, denominación, año real, estimado y los cuatro trimestres, fuente, código económico y organismo otorgante. Deben igualar al gasto, fuente por fuente.'),
             ('6. 0403 y 0404', 'Cargos y jubilados por género y montos de los tres años; deben cuadrar con las partidas (cuadro al pie).'),
             ('7. 0415, 0416, 0417, 0418', 'Saldos y montos del año real y del último estimado; el año presupuestado se calcula solo con lo anterior.'),
             ('8. 0414, 0419, 0421, 0422', 'Endeudamiento del proyecto, deudas por servicios, serie de años anteriores y precios o tarifas.'),
             ('9. Revisar', 'Todas las verificaciones de abajo deben decir CUADRA.'),
             ('Se llenan solos', '0405, 0406, 0407, 0408, 0410, 0411, 0412, 0413 y 0420. En 0410 escriba tipo y código para imprimir una estructura.'),
             ('Omitidos', 'Formularios 0423 a 0430 (sólo para entes de carácter financiero) y los anexos de frecuencias.')]
    hoja_guia(gu, 'INSTRUCTIVO Nº 4 (ONAPRE, 2027) - FORMULACIÓN DEL PRESUPUESTO DE LOS ENTES DESCENTRALIZADOS SIN FINES EMPRESARIALES', pasos, chk,
              'Libro armado a partir del PDF oficial (septiembre 2026). Cada dato se escribe UNA vez, en las celdas azules; lo demás se calcula.')
    colorear_pestanas(wb, {'0401', '0402', 'CATEGORIAS', 'CATALOGO', 'DISTRIBUCION', '0403', '0404', '0409', '0414', '0415', '0416', '0417', '0418', '0419', 'CONVERSION', '0421', '0422'})
    malas = revisar_formulas(wb)
    assert not malas, malas[:5]
    return wb, len(chk)


for ex, out in ((True, OUT_EJ), (False, OUT_BL)):
    wb, n = build(ex)
    wb.save(out); print('ok', out, 'verificaciones', n)
tot = sum(sum(d[3].values()) for d in DIST)
print('total egresos', tot)

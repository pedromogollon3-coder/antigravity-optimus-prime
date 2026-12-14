# -*- coding: utf-8 -*-
"""Revisa un libro en Excel real (COM, instancia propia: nunca toca el Excel abierto del usuario).

Uso:
  python -I verificar_excel.py <libro.xlsx> [--hoja GUIA] [--guardar destino.xlsx]
                               [--poner "Hoja!C5=3" ...] [--png carpeta Hoja1,Hoja2] [--biseccion]

  --hoja       hoja con el cuadro de verificaciones (columna E = CUADRA/REVISAR, C = descripción, D = diferencia).
               Por defecto: la primera hoja cuyo nombre empieza por GUIA o DATOS.
  --guardar    guarda desde Excel (formato .xlsx) para que el archivo lleve valores calculados.
  --poner      cambia celdas antes de recalcular (probar selectores: trimestre, sector, programa). Se puede repetir.
  --png        exporta esas hojas a PDF y la primera página a PNG en la carpeta (para mirarlas).
  --biseccion  si Excel no abre el libro, prueba copias con una sola hoja para encontrar la que falla.
Salida: número de celdas con error y su lista, estado de cada verificación y resultado general.
"""
import sys, os, io, shutil, tempfile
import win32com.client as w

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
args = sys.argv[1:]
src = os.path.abspath(args[0])


def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default


hoja = opt('--hoja'); destino = opt('--guardar'); png = opt('--png')
poner = [args[i + 1] for i, a in enumerate(args) if a == '--poner']


def abrir(xl, path, ro=False):
    return xl.Workbooks.Open(path, 0, ro)


def biseccion(xl):
    import openpyxl
    names = openpyxl.load_workbook(src).sheetnames
    tmp = tempfile.mkdtemp()
    for keep in names:
        wb = openpyxl.load_workbook(src)
        for n in names:
            if n != keep: del wb[n]
        p = os.path.join(tmp, 'solo.xlsx'); wb.save(p)
        try:
            abrir(xl, p, True).Close(False); ok = True
        except Exception:
            ok = False
        print(f'  hoja {keep!r}: {"abre" if ok else "NO ABRE"}')
    wb = openpyxl.load_workbook(src)
    for k in list(wb.defined_names.keys()): del wb.defined_names[k]
    p = os.path.join(tmp, 'sin_nombres.xlsx'); wb.save(p)
    try:
        abrir(xl, p, True).Close(False); print('  sin nombres definidos: abre (el problema está en un nombre definido)')
    except Exception:
        print('  sin nombres definidos: sigue sin abrir')
    shutil.rmtree(tmp, ignore_errors=True)


xl = w.DispatchEx('Excel.Application'); xl.Visible = False; xl.DisplayAlerts = False
try:
    try:
        wb = abrir(xl, src)
    except Exception as e:
        print('Excel NO pudo abrir el libro:', e)
        if '--biseccion' in args:
            biseccion(xl)
        sys.exit(1)
    # Excel no siempre reconoce las áreas de impresión escritas por openpyxl: se vuelven a aplicar desde Excel
    try:
        import openpyxl
        wbx = openpyxl.load_workbook(src)
        for wsx in wbx.worksheets:
            pa = wsx.print_area
            if pa:
                rango = (pa if isinstance(pa, str) else pa[0]).split('!')[-1]
                wb.Worksheets(wsx.title).PageSetup.PrintArea = rango
            if wsx.print_title_rows:
                try:
                    tr = wsx.print_title_rows.split('!')[-1].replace('$', '')
                    a, b_ = tr.split(':')
                    wb.Worksheets(wsx.title).PageSetup.PrintTitleRows = f'${a}:${b_}'
                except Exception:
                    pass
    except Exception as e:
        print('Aviso: no se pudieron reaplicar las áreas de impresión:', e)
    for p in poner:
        ref, val = p.split('=', 1)
        sh, cell = ref.split('!')
        v = float(val) if val.replace('.', '', 1).isdigit() and not val.startswith('0') else val
        wb.Worksheets(sh.strip("'")).Range(cell).Value = v
    xl.CalculateFull()
    errs = []
    for ws in wb.Worksheets:
        ur = ws.UsedRange; vals = ur.Value; r0, c0 = ur.Row, ur.Column
        if not isinstance(vals, tuple): vals = ((vals,),)
        for i, row in enumerate(vals):
            for j, v in enumerate(row):
                if isinstance(v, int) and v < -2146826200:     # códigos de error de Excel por COM
                    c = ws.Cells(r0 + i, c0 + j)
                    errs.append((ws.Name, c.Address, c.Formula[:110]))
    print('Celdas con error:', len(errs))
    for e in errs[:40]: print('  ', e)
    if not hoja:
        hoja = next((s.Name for s in wb.Worksheets if s.Name.upper().startswith(('GUIA', 'DATOS'))), None)
    if hoja:
        g = wb.Worksheets(hoja); ur = g.UsedRange
        for r in range(1, ur.Row + ur.Rows.Count + 1):
            e = g.Cells(r, 5).Value
            if e in ('CUADRA', 'REVISAR', 'TODO CUADRA', 'HAY QUE REVISAR'):
                d = g.Cells(r, 4).Value
                print(f'{e:16} {"" if d is None else round(d, 2):>16}  {g.Cells(r, 3).Value}')
    if png:
        carpeta = os.path.abspath(png); os.makedirs(carpeta, exist_ok=True)
        hojas = [h for h in args[args.index('--png') + 2].split(',')] if len(args) > args.index('--png') + 2 and not args[args.index('--png') + 2].startswith('--') else [s.Name for s in wb.Worksheets]
        import fitz
        for h in hojas:
            pdf = os.path.join(carpeta, f'{h}.pdf'.replace(' ', '_'))
            wb.Worksheets(h).ExportAsFixedFormat(0, pdf, IgnorePrintAreas=False)
            d = fitz.open(pdf); d[0].get_pixmap(dpi=80).save(pdf[:-4] + '.png')
            print(f'  {h}: {d.page_count} pág. -> {pdf[:-4]}.png')
    if destino:
        wb.SaveAs(os.path.abspath(destino), 51); print('Guardado desde Excel:', destino)
    wb.Close(False)
finally:
    xl.Quit()

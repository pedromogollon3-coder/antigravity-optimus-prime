"""Abre un .xlsx exportado en una instancia propia de Excel, recalcula todo y
lee las verificaciones de la GUIA."""
import sys
import time
import win32com.client as w

ruta = sys.argv[1]
t = time.time()
xl = w.DispatchEx("Excel.Application")
xl.Visible = False
xl.DisplayAlerts = False
try:
    tmp = xl.Workbooks.Add()
    xl.Calculation = -4135  # manual mientras abre
    wb = xl.Workbooks.Open(ruta, 0, True)
    print("abierto en", round(time.time() - t), "s", flush=True)
    xl.CalculateFull()
    print("recalculado en", round(time.time() - t), "s", flush=True)
    g = wb.Worksheets("GUIA")
    malos = [f"{r}:{g.Cells(r, 5).Text}" for r in range(20, 48) if g.Cells(r, 5).Text != "CUADRA"]
    print("General:", g.Range("E47").Text, "| distintas de CUADRA:", malos, flush=True)
    print("0409 K110:", wb.Worksheets("0409").Range("K110").Text, flush=True)
    wb.Close(False)
    tmp.Close(False)
finally:
    xl.Quit()

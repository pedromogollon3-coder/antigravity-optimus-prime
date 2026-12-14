"""Abre un libro en una instancia propia de Excel, recalcula todo y lo guarda
con valores (para libros generados sin Excel). Uso: python -I recalcular_excel.py origen.xlsx destino.xlsx
Ejecútelo en segundo plano con tiempo límite: en algunas PC Excel se queda detenido al abrir libros grandes."""
import sys, time, win32com.client as w
origen, destino = sys.argv[1], sys.argv[2]
t = time.time()
xl = w.DispatchEx("Excel.Application")
xl.Visible = False; xl.DisplayAlerts = False; xl.ScreenUpdating = False
xl.AskToUpdateLinks = False; xl.EnableEvents = False; xl.AutomationSecurity = 3
try:
    xl.Interactive = False
except Exception:
    pass
try:
    print("excel listo", flush=True)
    wb = xl.Workbooks.Open(origen, UpdateLinks=0, ReadOnly=True, IgnoreReadOnlyRecommended=True,
                           Notify=False, AddToMru=False, CorruptLoad=1)
    print("abierto", round(time.time()-t), flush=True)
    xl.CalculateFull(); print("calculado", round(time.time()-t), flush=True)
    wb.SaveAs(destino, 51); print("guardado", round(time.time()-t), flush=True)
    wb.Close(False)
finally:
    xl.Quit()

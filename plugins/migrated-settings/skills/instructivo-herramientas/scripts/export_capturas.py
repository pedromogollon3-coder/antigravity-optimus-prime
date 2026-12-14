# -*- coding: utf-8 -*-
"""
export_capturas.py — Genera capturas PNG (recortadas) de cada hoja de un libro de Excel,
o de una página HTML, para insertarlas en el instructivo.

Ejemplos:
  python export_capturas.py "Libro.xlsx" --salida capturas
  python export_capturas.py "Libro.xlsx" --salida capturas --hojas "Principal,Liquidacion"
  python export_capturas.py "Libro.xlsx" --salida capturas --area "Prestaciones=$A$1:$U$44" --area "Tasas=$B$2:$N$30"
  python export_capturas.py "app.html" --salida capturas --ancho 1280 --alto 1800

Resultado: <salida>/img_<Hoja>_<n>.png (n = página de impresión 0, 1, ...).
Métodos:
  - Windows con Microsoft Excel: usa Excel (COM vía PowerShell) hoja por hoja. El archivo
    original NO se modifica (se trabaja sobre una copia temporal que se cierra sin guardar).
  - Si no hay Excel: LibreOffice headless convierte el libro completo a PDF y se guarda
    una imagen por página (img_pagina_<n>.png); identifique usted cada hoja.
  - HTML: Chrome o Edge en modo headless (--screenshot). SOLO para el estado inicial: el modo
    headless congela el reloj y la página no llega a cargar datos. Para estados con datos use
    capturas_html_estados.py.
Las hojas largas conviene limitarlas con --area para que la captura sea legible.
Requiere: pymupdf (fitz) y Pillow.
"""
import argparse, glob, io, os, shutil, subprocess, sys, tempfile

def recortar_y_guardar(pdf, prefijo, dpi):
    import fitz
    from PIL import Image, ImageChops
    salidas = []
    d = fitz.open(pdf)
    for i, p in enumerate(d):
        im = Image.open(io.BytesIO(p.get_pixmap(dpi=dpi).tobytes("png"))).convert("RGB")
        bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
        if bb:
            im = im.crop((max(0, bb[0] - 8), max(0, bb[1] - 8), min(im.size[0], bb[2] + 8), min(im.size[1], bb[3] + 8)))
        ruta = f"{prefijo}_{i}.png"; im.save(ruta); salidas.append((ruta, im.size))
    return salidas

def con_excel(archivo, salida, hojas, areas, dpi):
    tmpd = tempfile.mkdtemp(prefix="capt_")
    copia = os.path.join(tmpd, "copia" + os.path.splitext(archivo)[1])
    shutil.copy2(archivo, copia)
    ps_areas = "\n".join(f'try {{ $wb.Worksheets.Item("{h}").PageSetup.PrintArea = \'{a}\' }} catch {{}}' for h, a in areas.items())
    filtro = ",".join(f'"{h}"' for h in hojas) if hojas else ""
    ps = f'''
$ErrorActionPreference = "Stop"
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
try {{
  $wb = $xl.Workbooks.Open("{copia}")
  $xl.CalculateFull()
  {ps_areas}
  $filtro = @({filtro})
  foreach ($ws in $wb.Worksheets) {{
    if ($ws.Visible -ne -1) {{ continue }}
    if ($filtro.Count -gt 0 -and -not ($filtro -contains $ws.Name)) {{ continue }}
    $n = ($ws.Name -replace '[^A-Za-z0-9_\\-]', '_')
    $ws.ExportAsFixedFormat(0, "{tmpd}\\hoja_$n.pdf")
    Write-Output "OK $($ws.Name)"
  }}
  $wb.Close($false)
}} finally {{ $xl.Quit() }}
'''
    ps1 = os.path.join(tmpd, "exp.ps1")
    open(ps1, "w", encoding="utf-8-sig").write(ps)
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1], capture_output=True, text=True)
    print(r.stdout.strip());
    if r.returncode != 0: print(r.stderr, file=sys.stderr); return False
    for pdf in sorted(glob.glob(os.path.join(tmpd, "hoja_*.pdf"))):
        nombre = os.path.basename(pdf)[5:-4]
        for ruta, tam in recortar_y_guardar(pdf, os.path.join(salida, f"img_{nombre}"), dpi):
            print(ruta, tam)
    return True

def con_libreoffice(archivo, salida, dpi):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        for c in [r"C:\Program Files\LibreOffice\program\soffice.exe", "/Applications/LibreOffice.app/Contents/MacOS/soffice"]:
            if os.path.exists(c): soffice = c
    if not soffice:
        print("No se encontró Excel ni LibreOffice.", file=sys.stderr); return False
    tmpd = tempfile.mkdtemp(prefix="capt_")
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmpd, archivo], check=True)
    pdf = glob.glob(os.path.join(tmpd, "*.pdf"))[0]
    for ruta, tam in recortar_y_guardar(pdf, os.path.join(salida, "img_pagina"), dpi):
        print(ruta, tam)
    print("Nota: con LibreOffice se obtiene una imagen por página impresa; identifique a qué hoja corresponde cada una.")
    return True

def html_captura(archivo, salida, ancho, alto):
    nav = None
    for c in [shutil.which("chrome"), shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("msedge"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]:
        if c and os.path.exists(c): nav = c; break
    if not nav:
        print("No se encontró Chrome/Edge. Use las herramientas de navegador de la sesión para tomar capturas.", file=sys.stderr); return False
    url = archivo if archivo.startswith("http") else "file:///" + os.path.abspath(archivo).replace("\\", "/")
    destino = os.path.join(salida, "img_html_0.png")
    subprocess.run([nav, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={ancho},{alto}",
                    f"--screenshot={os.path.abspath(destino)}", url], capture_output=True)
    print(destino if os.path.exists(destino) else "La captura falló.")
    return os.path.exists(destino)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo"); ap.add_argument("--salida", default="capturas")
    ap.add_argument("--hojas", default=""); ap.add_argument("--area", action="append", default=[])
    ap.add_argument("--dpi", type=int, default=130); ap.add_argument("--metodo", default="auto", choices=["auto", "excel", "libreoffice"])
    ap.add_argument("--ancho", type=int, default=1280); ap.add_argument("--alto", type=int, default=1800)
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    arch = os.path.abspath(a.archivo) if not a.archivo.startswith("http") else a.archivo
    if arch.lower().endswith((".html", ".htm")) or arch.startswith("http"):
        sys.exit(0 if html_captura(arch, a.salida, a.ancho, a.alto) else 1)
    hojas = [h.strip() for h in a.hojas.split(",") if h.strip()]
    areas = dict(x.split("=", 1) for x in a.area)
    ok = False
    if a.metodo in ("auto", "excel") and os.name == "nt":
        ok = con_excel(arch, a.salida, hojas, areas, a.dpi)
    if not ok and a.metodo in ("auto", "libreoffice"):
        ok = con_libreoffice(arch, a.salida, a.dpi)
    sys.exit(0 if ok else 1)

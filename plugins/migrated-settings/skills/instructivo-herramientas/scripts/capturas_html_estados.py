# -*- coding: utf-8 -*-
"""
capturas_html_estados.py — Capturas de un artefacto/app HTML en VARIOS ESTADOS (con datos
cargados, modos, errores, vista móvil) usando Playwright con el Chrome/Edge ya instalado.

  python capturas_html_estados.py "<app.html o URL>" --estados estados.json --salida capturas

estados.json (lista):
[
  {"nombre": "vacio"},
  {"nombre": "con-datos", "hash": "#estado=con-datos", "esperar_titulo": "LISTO"},
  {"nombre": "modo-b", "js": "toggleModo(); await new Promise(r=>setTimeout(r,800));"},
  {"nombre": "movil", "ancho": 390, "alto": 800, "hash": "#estado=con-datos", "esperar_titulo": "LISTO"},
  {"nombre": "panel", "elemento": "#sidebar"}
]
Campos opcionales por estado:
  hash / query      se agregan a la URL (útil con un "arnés" que reproduce acciones según el hash)
  js                código JavaScript (puede usar await) que se ejecuta tras cargar la página
  esperar_titulo    espera a que document.title sea ese texto (señal de "listo" del arnés)
  esperar_selector  espera a que exista y sea visible ese selector CSS
  espera_ms         pausa extra antes de capturar (por defecto 800)
  ancho / alto      tamaño de ventana (por defecto --ancho/--alto)
  pagina_completa   true para capturar todo el alto de la página
  elemento          selector CSS: captura solo ese elemento
Si se da un archivo local, se sirve por HTTP desde su carpeta (fetch() no funciona con file://),
de modo que el arnés puede leer archivos de ejemplo de una subcarpeta (p. ej. muestras/).
Diálogos confirm()/alert() se aceptan automáticamente.
Requiere: pip install playwright  (usa channel="chrome" o "msedge"; no descarga navegadores).
"""
import argparse, json, os, sys, threading, http.server, socketserver, functools
from urllib.parse import quote

class _Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k):
        pass

def servir(carpeta):
    handler = functools.partial(_Silencioso, directory=carpeta)
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("app"); ap.add_argument("--estados", required=True); ap.add_argument("--salida", default="capturas")
    ap.add_argument("--ancho", type=int, default=1400); ap.add_argument("--alto", type=int, default=850)
    ap.add_argument("--escala", type=float, default=1.0, help="device_scale_factor (2 = capturas más nítidas)")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    os.makedirs(a.salida, exist_ok=True)
    estados = json.load(open(a.estados, encoding="utf-8"))
    srv = None
    if a.app.startswith(("http://", "https://")):
        base = a.app
    else:
        ruta = os.path.abspath(a.app)
        srv, port = servir(os.path.dirname(ruta))
        base = f"http://127.0.0.1:{port}/{quote(os.path.basename(ruta))}"
    with sync_playwright() as p:
        nav = None
        for canal in ("chrome", "msedge", None):
            try:
                nav = p.chromium.launch(channel=canal) if canal else p.chromium.launch(); break
            except Exception:
                continue
        if not nav:
            sys.exit("No se pudo iniciar Chrome/Edge. Instale Chrome o ejecute: python -m playwright install chromium")
        for e in estados:
            ctx = nav.new_context(viewport={"width": e.get("ancho", a.ancho), "height": e.get("alto", a.alto)}, device_scale_factor=a.escala)
            pg = ctx.new_page()
            pg.on("dialog", lambda d: d.accept())
            errores = []
            pg.on("pageerror", lambda ex: errores.append(str(ex)))
            url = base + e.get("query", "") + e.get("hash", "")
            pg.goto(url, wait_until="networkidle", timeout=60000)
            if e.get("js"):
                pg.evaluate("async () => { " + e["js"] + " }")
            if e.get("esperar_titulo"):
                pg.wait_for_function(f"document.title === {json.dumps(e['esperar_titulo'])}", timeout=60000)
            if e.get("esperar_selector"):
                pg.wait_for_selector(e["esperar_selector"], state="visible", timeout=30000)
            pg.wait_for_timeout(e.get("espera_ms", 800))
            destino = os.path.join(a.salida, f"img_{e['nombre']}.png")
            if e.get("elemento"):
                pg.locator(e["elemento"]).first.screenshot(path=destino)
            else:
                pg.screenshot(path=destino, full_page=bool(e.get("pagina_completa")))
            print(destino, "(errores JS: " + "; ".join(errores) + ")" if errores else "")
            ctx.close()
        nav.close()
    if srv: srv.shutdown()

if __name__ == "__main__":
    main()

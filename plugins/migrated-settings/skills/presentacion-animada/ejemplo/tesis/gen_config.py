import json
import base64
bg = base64.b64encode(open("lay/image1.png","rb").read()).decode()
css = """
.reveal .slides{background:url(data:image/png;base64,BGDATA) 0 0/960px 720px no-repeat}
.reveal .slides>section.deck header{padding-left:190px;min-height:100px;display:flex;flex-direction:column;justify-content:center}
.pie img,.escudo{display:none!important}
.cadena .mueve svg{width:46px}

:root{--tarjeta:#fff;--linea:#CFE3EE}
.reveal .slides>section.deck{padding:36px 56px 0}
.reveal footer.pie{left:56px;right:56px;bottom:20px}
.pie img{height:26px!important;width:auto!important;border-radius:0!important}
.reveal h2{font-size:27px;margin:0 0 4px;font-weight:700}
.sub{font-size:16px;color:var(--tenue);margin-bottom:10px}
.card{box-shadow:0 2px 10px rgba(0,120,170,.12);padding:12px 16px;font-size:15px;line-height:1.35}
.card h3{font-size:16px;margin-bottom:4px}.card p{margin:2px 0}.card ul{margin:4px 0 0 18px;padding:0;font-size:14px}.card li{margin:2px 0}
.tag{font-size:13px;font-style:italic;margin-bottom:4px}
.reveal output{display:inline}
.escudo{animation:none;box-shadow:none}
.inst{font-size:14px;font-weight:700;line-height:1.35;margin-top:14px;color:var(--texto)}
.portada h1.tesis{font-size:26px;color:var(--acento);margin:22px 30px 6px;line-height:1.25}
.portada .firma{font-size:14px;letter-spacing:.04em}
.pregunta{margin:50px auto 0;width:760px;font-size:30px;line-height:1.4;text-align:center;border:0;box-shadow:none}
.pregunta p{margin:0}
.cuatro{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:10px}
.cuatro .card{padding-top:34px;position:relative}.cuatro .num-c{position:absolute;top:-14px;left:12px;width:34px;height:34px;font-size:16px}
.general{margin-top:6px;text-align:center;font-weight:700}.general small{display:block;color:var(--acento);letter-spacing:.1em;font-size:12px}.eti{text-align:center;color:var(--acento);font-weight:800;letter-spacing:.12em;font-size:12px;margin:14px 0 8px}
.seis{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:6px}.mini{font-size:13px}.mini h3{font-size:14px}
.cuatro2{display:grid;grid-template-columns:1fr 1fr;gap:14px}.cuatro2 .card{min-height:178px}
.metodo{display:flex;flex-direction:column;gap:6px;margin-top:20px}.metodo .card,.estrategia .card,.items .card{display:grid;grid-template-columns:46px 1fr;gap:12px;align-items:start}
.metodo strong{display:block;font-size:17px}
.subordina{display:flex;align-items:center;gap:10px;justify-content:center;color:var(--tenue);font-size:15px}.subordina svg{width:26px;height:44px}.subordina path{stroke:var(--acento);stroke-width:3;fill:none;stroke-linecap:round}
.estrategia{display:grid;grid-template-columns:230px 1fr;gap:20px;align-items:center;margin-top:10px}.centro-e{text-align:center;font-weight:800;color:var(--acento)}.tres-c{display:flex;flex-direction:column;gap:10px}
.etica{display:grid;grid-template-columns:150px 1fr;gap:20px;align-items:center;margin-top:6px}.eje{background:var(--acento);color:#fff;border-radius:50%;width:132px;height:132px;display:grid;place-items:center;text-align:center;font-weight:800;font-size:15px}.items{display:flex;flex-direction:column;gap:8px}.items .card{padding:8px 14px;font-size:13px}.items h3{font-size:13px}
.red{margin:0;text-align:center}.red img{max-width:100%;max-height:560px;margin:0;box-shadow:0 2px 12px rgba(0,0,0,.12)}
.bloques{display:flex;flex-direction:column;gap:12px;margin-top:8px}.bloques .card strong{font-size:17px}.bloques .card p{font-size:14px;line-height:1.4}
.estrategia .centro-e{display:block!important;padding:18px 10px}
.cadena .card{min-height:0;text-align:left}.cadena .card h3{text-align:left}
.prop strong{font-size:19px}
"""
cfg = {
 "titulo": "Constructo teórico para una hermenéutica existencial de la resiliencia organizacional",
 "descripcion": "Defensa de tesis doctoral · Pedro Mogollón · UNESR 2026",
 "locale": "es-VE", "fuente": "Segoe UI", "fuente_titulos": "Segoe UI Semibold",
 "ancho": 960, "alto": 720, "logo": "logo_crop.png", "inventario": "inv/inventario.json",
 "colores": {"fondo": "#FFFFFF", "fondo_2": "#EAF6FC", "fondo_3": "#FFFFFF", "texto": "#323232", "tenue": "#5E6B75",
   "acento": "#0A8FC4", "alerta": "#D98200", "positivo": "#1E9E6A", "peligro": "#D6453D", "info": "#2F6FD8",
   "cierre_1": "#FFFFFF", "cierre_2": "#DDF1FA", "cierre_texto": "#323232"},
 "css_extra": css}
cfg["css_extra"]=cfg["css_extra"].replace("BGDATA",bg)
json.dump(cfg, open('config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
cfg["css_extra"] += """
.red-s,.red-m{margin-top:6px;background:#fff;border:1px solid #DCE6F0;border-radius:10px;padding:12px 10px}
.r-main{width:330px;margin:0 auto 14px;background:#1E2761;color:#fff;font-weight:800;text-align:center;border-radius:8px;padding:12px;font-size:21px}
.r-cols{display:grid;grid-template-columns:1fr 86px 1fr 86px 1fr;align-items:start}
.r-col{display:flex;flex-direction:column;gap:11px}
.r-sub{background:#B9CFF2;border:1.5px solid #1E2761;color:#1E2761;font-weight:800;text-align:center;border-radius:7px;padding:10px 6px;font-size:16px;min-height:74px;display:grid;place-items:center}
.r-cita{background:#ECECEC;border:1px solid #9E9E9E;color:#3A3A3A;text-align:center;border-radius:6px;padding:10px 6px;font-size:15px}
.r-cita.vivo{background:#F7E0E3;border-color:#990011;color:#7A1F2B;font-style:italic}
.r-rel{margin-top:22px;color:#1E2761;font-size:12px;font-weight:800;white-space:nowrap}.r-rel svg{width:70px}.r-rel path{stroke:#1E2761}
.r-rel.contra{color:#990011}.r-rel.contra path{stroke:#990011;stroke-dasharray:8 6}
.red-m{padding:80px 10px}.m-fila{display:grid;grid-template-columns:1fr 34px 1fr 34px 1fr 34px 1fr 34px 1fr;align-items:center}
.m-cat{background:#1E2761;color:#fff;font-weight:800;text-align:center;border-radius:7px;padding:16px 4px;font-size:12.5px;min-height:110px;display:grid;place-items:center}
.m-fl svg{width:32px}.m-fl path{stroke:#1E2761}
.m-asoc{text-align:center;color:#9AA5B5;font-weight:700;margin:26px 0 10px;font-size:14px}
.m-hub{width:640px;margin:0 auto;background:#1E2761;border:3px solid #C9A227;color:#fff;font-weight:800;text-align:center;border-radius:10px;padding:16px;font-size:19px}
"""
json.dump(cfg, open('config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

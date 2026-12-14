# Trampas aprendidas (sesión del 2026-09-13 y construcción del skill)

1. **Título largo se parte en 3 líneas y pisa el subtítulo** (C6, 59 caracteres). Solución: `wrap:false, shrinkText:true` en el título. Solo reduce si hace falta; los títulos cortos no cambian.
2. **Etiqueta "es causa de"/"contradice" cortada a mitad de palabra** cuando el hueco entre cajas es estrecho. Con 3 columnas (hueco 0,5") cabe con `shrinkText`; con 5 cajas (meta-red) no cabe → se quitan las etiquetas y se confía en la flecha + leyenda. No pongas texto navy sobre cajas navy.
3. **`shrinkText` en pptxgenjs** se aplica al abrir en PowerPoint, no al generar; no confíes en él para huecos de <0,5".
4. **Archivo abierto en PowerPoint → EBUSY** al regenerar con node. Cierra la ventana antes.
5. **Colores hex sin `#` en pptxgenjs** (con `#` corrompe el archivo). En Lucid sí llevan `#`.
6. **No hay LibreOffice** en el equipo de Pedro: `scripts/office/soffice.py` del skill pptx falla (usa `socket.AF_UNIX`). La QA visual se hace abriendo en PowerPoint con `computer-use` (pedir acceso a "PowerPoint"; para clic en barra de tareas haría falta "File Explorer"). `Start-Process archivo.pptx` abre el archivo; `open_application` solo trae la app.
7. **Lucid – línea con etiqueta pegada a la caja**: el preflight avisa `line-label-span` (necesita ~137 px libres para "es causa de"). Con `use_assisted_layout=true` los avisos de posición no cuentan, pero ese sí sobrevive. Separar subcategorías ≥170 px.
8. **Lucid – no hay herramienta para borrar documentos ni crear carpetas** (403). Si se crea un duplicado, renombrarlo "DUPLICADO - eliminar" con `lucid_update_document` y avisar a Pedro. Acierta a la primera: valida con `lucid_validate_diagram_specification` o exporta PNG antes de crear el resto.
9. Lucid reordena con su layout automático (p. ej. en la meta-red pone C6 en una segunda fila bajo C2–C4); es aceptable, solo avisar.
10. Las rutas de Descargas pueden vaciarse entre sesiones: si el JSON ya no está, pedirlo de nuevo.
11. **Redes que ya están como imagen dentro de una presentación (2026-11-02, tesis 4:3).** No se rehace la lámina: se genera la red en modo zona (`node json_a_pptx.js red.json red.pptx opciones.json` con `{"lienzo":[10,7.5],"zona":[0.25,1.55,9.5,5.55],"sinTitulo":true,"fondoBlanco":true}`) y se trasplanta con `scripts/trasplantar_red.py deck.pptx salida.pptx 14=red_C1.pptx ...`. Conserva título, pie y fondo de la plantilla; borra las imágenes que quedan sin uso (el validador las marca como corrupción).
12. **Hueco entre subcategorías en modo zona:** con 0,55" la etiqueta "es causa de" quedaba tapada por las cajas; con 0,85" cabe entera.
13. **Meta-red en 4:3:** con cinco cajas de ~1,6" la palabra "Institucionalización" se partía a mitad. La letra de esas cajas se calcula ahora a partir de la palabra más larga.
14. **Texto cortado en el JSON frente a la lámina:** si la lámina muestra el rótulo completo ("6B · Angustia como oportunidad ontológica", "1A · Modelo comunicacional"), manda la lámina; el JSON puede venir truncado de ATLAS.ti.
15. **Nombres de forma** ("Red · sub 1A", "Red · cita 1A 2", "Red · relacion 1A-1B", "Red · cat C1", "Red · hub C6"...): permiten armar la animación por partes con presentacion-animada (ver `presentacion-animada/ejemplo/tesis/gen_plan_redes.py`).

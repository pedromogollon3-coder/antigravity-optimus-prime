# Ejemplo completo: Instructivo Nº 21 (ONAPRE, edición 2027)

Generador probado (20 formularios, 20 verificaciones, todas CUADRA en Excel).

    python -I build_i21.py cuenta2127.json ../clasificador_2025.json "con ejemplo.xlsx" "en blanco.xlsx"
    python -I ../../scripts/verificar_excel.py "con ejemplo.xlsx" --hoja GUIA --guardar "final.xlsx"

- `cuenta2127.json`: 507 líneas de la forma 2127 sacadas del PDF con `extraer_lineas_codigo.py` (páginas 134-146).
- `../clasificador_2025.json`: clasificador oficial completo; alimenta las hojas CATALOGO (egresos) y RAMOS (recursos).
- Secciones del generador, en orden: 2100, 2101, 2102 (ingresos con jerarquía), 2103 (índice + numeraciones), CATALOGO,
  DISTRIBUCION (captura del gasto), 2104-2106 (resúmenes), 2107-2108 (3 años + conciliación), 2109-2110 (listas automáticas),
  2111-2112, 2115 (selector), 2119-2121 (matrices desde el catálogo), 2124, 2126, CONVERSION y 2127 (cuenta económica), GUIA.
Es autónomo (no importa la biblioteca); la biblioteca `scripts/onapre_xlsx_lib.py` contiene las mismas piezas para reutilizar.

La hoja CONVERSION sale de `../clasif_economico_2026.json` mediante `../../scripts/conversion_oficial.py` (Clasificador Económico de los Egresos ONAPRE 2026).

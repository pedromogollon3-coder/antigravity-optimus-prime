# Ejemplo completo: Instructivo Nº 4 (ONAPRE, 2027) - entes descentralizados sin fines empresariales

Generador probado: formularios 0401 a 0422 (sin 0423-0430, sólo para entes financieros), 28 verificaciones, todas CUADRA en Excel,
también la versión en blanco. Importa la biblioteca `scripts/onapre_xlsx_lib.py`.

    python -I build_i04.py <carpeta con los .json y clasificador_2025.json> "con ejemplo.xlsx" "en blanco.xlsx"
    python -I ../../scripts/verificar_excel.py "con ejemplo.xlsx" --hoja GUIA --guardar "final.xlsx"

(`clasificador_2025.json` está en `../`; cópielo a la misma carpeta.)

Datos sacados del PDF:
- `c0420.json`: 614 líneas de la cuenta ahorro-inversión (`extraer_lineas_codigo.py`, páginas 91 a 103).
- `balance.json`, `resultados.json`, `caja.json`, `inversiones.json`: cuentas de las formas 0418, 0416, 0417 y 0415, sacadas con `listas.py` (parser con códigos contables, presupuestarios y económicos, y rótulos sin código).

Lo nuevo frente al Instructivo 21:
- **7 fuentes**: ingresos propios, República (endeudamiento / otras), entes descentralizados, Distrito Capital / Territorio Insular, otras y fuentes financieras.
- **Estructuras**: P (proyecto, código Sipes) o AC (acción centralizada 01, 02, 03, 07…), en la hoja CATEGORIAS.
- **Distribución trimestral**: % por fila en DISTRIBUCION (en blanco = 25 %); los recursos de 0409 se capturan por trimestre.
- **Años anteriores**: el año real y el último estimado por partida se escriben en CATALOGO (alimentan 0407 y 0410) y las conciliaciones de 0403 y 0404 cubren los tres años.
- **Estados proyectados** (0415 inversiones, 0416 resultados, 0417 caja, 0418 balance) calculados con el presupuesto; el balance cierra en los cuatro trimestres (ver patrones.md, sección 12).

La hoja CONVERSION sale de `../clasif_economico_2026.json` mediante `../../scripts/conversion_oficial.py` (Clasificador Económico de los Egresos ONAPRE 2026).

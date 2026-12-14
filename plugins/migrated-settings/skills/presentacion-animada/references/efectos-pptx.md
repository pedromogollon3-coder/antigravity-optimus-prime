# Guion de animación del PPTX (`plan.json`)

`scripts/animar_pptx.py original.pptx plan.json salida.pptx` lee este guion y escribe transiciones y
animaciones **nativas** (aparecen en el Panel de animación de PowerPoint y se pueden editar allí).
El modelo completo de tu presentación está en `ejemplo/plan.json`.

## Estructura

```json
{
  "2": {
    "transicion": "push-u",
    "velocidad": "med",
    "pasos": [
      {"auto": true, "grupos": [[{"id": 2, "efecto": "desvanecer", "ms": 400}],
                                 [{"id": 3, "efecto": "desde-izquierda", "ms": 600}]]},
      {"grupos": [[{"id": 4, "efecto": "zoom", "ms": 500}],
                  [{"id": 9, "efecto": "barrido-derecha", "ms": 500}],
                  [{"id": 10, "efecto": "zoom", "ms": 500}]]}
    ]
  }
}
```

- La clave es la **posición de la diapositiva en la presentación** (como texto), la misma que muestran
  PowerPoint, `inventario.py` y `verificar_pptx.py`. No es el número del archivo interno: tras insertar
  una lámina, `slide11.xml` puede estar en la posición 9. Las que falten conservan lo que ya tenían.
- **paso** = un clic. `"auto": true` lo hace arrancar solo al entrar (úsalo solo en el primer paso).
- **grupo** = lo que ocurre a la vez. Los grupos de un paso se encadenan ("después de la anterior").
- Dentro de un grupo, `"retardo"` (ms) escalona efectos simultáneos.
- `id` es el id de una forma **de primer nivel** del inventario. Lo que está dentro de un grupo
  se anima con su grupo: un grupo "barra + etiqueta" crece entero. El script se detiene si un id no existe.
- La misma forma puede tener entrada y después énfasis (por ejemplo `zoom` y luego `latido`).

## Transiciones (`transicion`)

`fade`, `fade-negro`, `push-u|d|l|r`, `wipe-r|l|u|d`, `cover-l|u|r|d`, `split`, `split-h`,
`circle`, `zoom`, `dissolve`. Velocidad: `slow`, `med` o `fast`.
Alterna entre diapositivas seguidas y usa `fade` lento en la portada y el cierre.

## Efectos (`efecto`)

| efecto | Tipo en PowerPoint | Úsalo para |
|---|---|---|
| `desvanecer` | Entrada · Desvanecer | rótulos, notas, pies |
| `desde-izquierda` / `desde-derecha` | Entrada · Desplazar hacia dentro | títulos, filas, tarjetas laterales |
| `subir` / `bajar` | Entrada · Desplazar (abajo/arriba) | frases de remate, cifras sobre barras |
| `zoom` | Entrada · Zoom | tarjetas, recuadros de cifra, escudo |
| `barrido-arriba` | Entrada · Barrido desde abajo | **barras** (se ven crecer), columnas |
| `barrido-derecha` | Entrada · Barrido desde la izquierda | **flechas**, líneas, ejes, cintas |
| `barrido-izquierda` / `barrido-abajo` | Entrada · Barrido | flechas hacia la izquierda o hacia abajo |
| `latido` | Énfasis · Aumentar/Reducir con autorreversa | cifra clave, alerta, frase final. Opción `"escala": 112` |
| `vaiven` | Trayectoria de movimiento en bucle | **flecha que empuja** después de entrar. Opciones `"dx": 0.025`, `"dy": 0`, `"bucle": true` o `"veces": 3` |

## Recetas

- **Encabezado** (sección + título): primer paso `auto` con `desvanecer` y luego `desde-izquierda`.
- **Gráfico de barras**: un clic que contiene un grupo por barra, cada uno con `barrido-arriba`
  y 600–700 ms. Así crecen una tras otra. Antes entran el eje (`barrido-derecha`) y la leyenda.
- **Comparación de dos barras**: un clic por barra. La mayor tarda más (1400 ms frente a 900 ms)
  y luego su cifra hace `subir`.
- **Flujo A → B → C**: un grupo por elemento, en orden: tarjeta `zoom`, flecha `barrido-derecha` y la tarjeta
  siguiente. En un flujo que muestra dependencia o presión, añade a la flecha un `vaiven` en el
  mismo grupo que la tarjeta destino.
- **Cifra clave**: `zoom` y luego `latido` en el grupo siguiente.
- **Listas o filas**: un clic por fila (`desde-izquierda` o `desde-derecha`).
- **Portada y cierre**: un solo paso `auto` en cascada.
- Deja fijos el logo y el número de página del pie.
- Entre 2 y 5 clics por diapositiva bastan; más clics cansan al expositor.

# Ejemplo de Uso — Video + Tramo Horario

## Entrada del usuario
> "Remasteriza `C:\Users\pedro\Downloads\pepe` del minuto 2:57 al 3:57 con opción B."

## 1. Inspección previa
```bash
python "C:\Users\pedro\.gemini\config\skills\remasterizar-video\scripts\inspeccionar_video.py" --entrada "C:\Users\pedro\Downloads\pepe"
```
Salida esperada: JSON con la ruta exacta del MP4 principal, duración (`00:29:27`), resolución (`1280x720`), `entrelazado: false`, FPS (`30.0`) y pista de audio (`aac`, `44100 Hz`).

## 2. Simulación (opcional)
```bash
python "C:\Users\pedro\.gemini\config\skills\remasterizar-video\scripts\remasterizar_video.py" --entrada "C:\Users\pedro\Downloads\pepe" --inicio "2:57" --fin "3:57" --preset B --simular
```

## 3. Ejecución real
```bash
python "C:\Users\pedro\.gemini\config\skills\remasterizar-video\scripts\remasterizar_video.py" --entrada "C:\Users\pedro\Downloads\pepe" --inicio "2:57" --fin "3:57" --preset B
```

## 4. Resultado devuelto por el script
Devuelve un JSON con `"estado": "ok"`, los metadatos de `"entrada"` y `"salida"` (verificados con `ffprobe`), y crea el archivo remasterizado junto al original sin modificar este último.

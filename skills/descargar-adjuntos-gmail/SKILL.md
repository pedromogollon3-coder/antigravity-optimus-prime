---
name: descargar-adjuntos-gmail
description: >-
  Descarga y organiza automáticamente archivos adjuntos de correos electrónicos de Gmail
  a partir de una captura de pantalla (screenshot), nombre del remitente o asunto del correo.
  Activa este skill cuando el usuario adjunte una imagen de un correo de Gmail o pida descargar
  los archivos adjuntos o expedientes recibidos por correo electrónico.
---

# Descargar Adjuntos de Gmail

Este skill permite al agente identificar correos electrónicos a partir de capturas de pantalla o descripciones textuales, buscar el mensaje exacto mediante la herramienta oficial de Gmail, descargar todos sus archivos adjuntos y organizarlos en el Escritorio.

## Regla de Oro de Comunicación (Cero Bucles)
- **Aviso Inmediato**: Si la herramienta o CLI no está autenticada, o produce un error de sesión/permisos, **NO intentar diagnósticos internos en bucle**. Notificar de inmediato al usuario mostrando la tarjeta del plugin o la instrucción de inicio de sesión requerida.

---

## Flujo de Trabajo

### Paso 1: Extracción de Datos del Correo

1. **Si el usuario proporciona una captura de pantalla:**
   - Leer visualmente la imagen para identificar:
     - **Remitente** (nombre visible o dirección de correo).
     - **Asunto** exacto del correo (`subject`).
     - **Fecha** o marca de tiempo visible (ej. `21 oct`, `12 abr 2026`).
     - Indicador o ícono de archivos adjuntos (clip de papel).
2. **Si el usuario proporciona texto:**
   - Extraer el nombre del remitente, palabras clave del asunto y período de fechas.

### Paso 2: Búsqueda y Obtención en Gmail (CLI Oficial `gmail`)

1. Asegurar que `gmail` esté en el PATH ejecutando una vez:
   ```powershell
   & "$env:USERPROFILE\.gemini\config\plugins\gmail\skills\gmail\scripts\gmail.cmd" --version
   ```
2. Buscar el mensaje por remitente y/o asunto:
   ```powershell
   gmail readonly search "from:<Remitente> subject:<Asunto>" --max 5
   ```
   *Si no está conectado o pide login, avisar al usuario inmediatamente.*
3. Obtener el detalle del mensaje y sus adjuntos en formato JSON:
   ```powershell
   gmail readonly get <MESSAGE_ID> --json
   ```
   Extraer los nombres de archivo (`filename`), tamaños (`size`) y tokens de adjunto (`attachmentId`).

### Paso 3: Preparación de la Carpeta en el Escritorio

1. **Nombre de la carpeta de destino:**
   - Si el usuario especificó un nombre de carpeta, usar ese.
   - De lo contrario, por defecto usar el **asunto del correo** sanitizado:
     `$env:USERPROFILE\Desktop\<Asunto>`
   - Sanitizar caracteres no permitidos en rutas de Windows (`\ / : * ? " < > |`).
2. **Crear el directorio:**
   ```powershell
   $targetDir = Join-Path $env:USERPROFILE "Desktop\<Asunto>"
   New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
   ```

### Paso 4: Descarga de Archivos Adjuntos

1. Para cada archivo adjunto, descargarlo usando el CLI oficial:
   ```powershell
   gmail readonly download-attachment <MESSAGE_ID> <ATTACHMENT_ID> "<RutaDestino>"
   ```
2. Si ya existe un archivo con el mismo nombre, renombrarlo agregando sufijo `(1)`, `(2)`, etc.

### Paso 5: Verificación y Reporte al Usuario

1. Verificar que los archivos se hayan escrito correctamente en disco:
   ```powershell
   Get-ChildItem -Path "$targetDir" | Select-Object Name, @{N='Tamaño (MB)';E={[math]::Round($_.Length/1MB,2)}}
   ```
2. Responder al usuario con un resumen estructurado:
   - Remitente, Asunto y Fecha del correo encontrado.
   - Ruta completa de la carpeta creada.
   - Tabla con los nombres de archivos descargados y sus tamaños.

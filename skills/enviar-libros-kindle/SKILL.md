---
name: enviar-libros-kindle
description: >-
  Transfiere libros electrónicos (EPUB, PDF, MOBI, etc.) de forma inalámbrica vía Wi-Fi
  a un dispositivo Kindle con KOReader mediante SSH/SFTP (Dropbear en puerto 2222).
  Activa este skill cuando el usuario pida enviar, pasar o transferir un libro o documento a su Kindle.
---

# Enviar Libros a Kindle (KOReader Wi-Fi)

Transfiere automáticamente archivos de libros al Kindle del usuario cuando tiene KOReader ejecutándose con el servidor SSH activo.

## Parámetros de Conexión Conocidos
- **IP habitual**: `192.168.0.104` (probar siempre esta IP primero; si no responde o cambió por DHCP, consultar al usuario o probar la nueva IP).
- **Puerto SSH**: `2222`
- **Usuario**: `root`
- **Contraseña**: vacía (`''`) (el usuario tiene activado "Iniciar sesión sin contraseña").
- **Directorio de destino en el Kindle**: `/mnt/us/documents/`

## Flujo de Trabajo

1. **Verificar el archivo del libro**:
   - Confirmar la ruta local del archivo (`.epub`, `.pdf`, `.mobi`, `.azw3`, etc.).
   - Asegurarse de que el nombre del archivo sea limpio y descriptivo (ej. `Titulo_Autor.epub`).

2. **Probar conectividad al puerto 2222**:
   - Verificar si el puerto 2222 en `192.168.0.104` está accesible.
   - Si no responde: recordar al usuario amablemente que active el **Servidor SSH** en KOReader (Menú superior -> icono Wi-Fi/Red -> Servidor SSH) o que verifique si la IP cambió.

3. **Subir el archivo vía SFTP**:
   - Ejecutar la transferencia con un script Python usando `uv run --with paramiko python`:
     ```python
     import paramiko, os
     local_path = r"<RUTA_DEL_LIBRO>"
     filename = os.path.basename(local_path)
     remote_path = f"/mnt/us/documents/{filename}"

     client = paramiko.SSHClient()
     client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
     client.connect("192.168.0.104", port=2222, username="root", password="", timeout=5, look_for_keys=False, allow_agent=False)

     sftp = client.open_sftp()
     sftp.put(local_path, remote_path)
     stat = sftp.stat(remote_path)
     sftp.close()
     client.close()
     ```

4. **Confirmar al usuario**:
   - Confirmar nombre del libro transferido, tamaño y ubicación en `/mnt/us/documents/`.

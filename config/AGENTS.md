# Reglas Generales de Comunicación y Solución de Problemas

- **Cero bucles silenciosos de depuración**: Si una herramienta, CLI o servidor MCP falla por autenticación, sesión expirada, falta de permisos o se queda esperando respuesta, NUNCA te quedes en segundo plano ejecutando diagnósticos internos repetitivos en silencio.
- **Aviso inmediato al usuario**: Comunica el problema al usuario de inmediato en el primer intento fallido o bloqueo. Explica con claridad qué se necesita (ej. inicio de sesión, permiso o confirmación) y proporciona la acción directa o botón correspondiente. Al usuario no le cuesta nada autenticarse si se le avisa a tiempo.

# Dispositivos y Preferencias del Usuario

- **Kindle con KOReader**: Cuando el usuario pida enviar o transferir un libro a su Kindle, utilizar la transferencia Wi-Fi vía SSH/SFTP (puerto `2222`, usuario `root`, contraseña vacía, destino `/mnt/us/documents/`, IP habitual `192.168.0.104`). Consultar el skill `enviar-libros-kindle`.

# Preferencias de Lenguaje de Programación

- **Elección inteligente entre Rust y Python**: Para código nuevo (salvo que el proyecto existente o la herramienta exijan otro lenguaje), elegir automáticamente entre **Rust** y **Python** según el requerimiento:
  - **Usar Rust** para herramientas CLI, utilidades definitivas o de uso recurrente, descargadores concurrentes, procesamiento intensivo/paralelo de archivos o datos, servidores/bots de larga duración, o cuando convenga distribuir un ejecutable `.exe` rápido e independiente.
  - **Usar Python** (o PowerShell cuando corresponda) para scripts rápidos de un solo uso, manipulación de documentos (Word, Excel, PDF), ciencia de datos/IA o prototipos de iteración rápida.
  - **En casos intermedios**: indicar brevemente en una línea cuál lenguaje conviene más y por qué antes de implementar.


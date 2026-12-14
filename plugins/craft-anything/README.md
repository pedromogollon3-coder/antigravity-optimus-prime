# Craft Anything — Plugin de Equipo para Antigravity

Este plugin integra **Craft Anything v0.7.0** (de [ArtCraft](https://getartcraft.com/apps/craft-anything)) directamente dentro de **Antigravity** para trabajar como un solo equipo en ciclos **Study → Build → Check → Refine**.

## Qué incluye

- **Servidor MCP (`mcp_config.json`)**: ejecuta `craft-anything-cli.exe mcp --all-tools` (117 herramientas en modo Clean Room por defecto; 334 herramientas al activar Deep Mode).
- **Skill (`skills/craft-anything/SKILL.md`)**: guía operativa para Antigravity (estudio con evidencia, Clean Room vs Deep, memoria `.cany`, convivencia con REA y comandos en Windows).
- **Reglas de equipo (`rules/AGENTS.md`)**: protocolo activo mientras el plugin esté habilitado.

## Rutas instaladas en Windows

- **App de escritorio (GUI)**: `C:\Users\pedro\AppData\Local\Programs\Craft Anything\craft-anything.exe` (también en el Menú Inicio como **Craft Anything**).
- **CLI / MCP**: `C:\Users\pedro\AppData\Local\Programs\Craft Anything\craft-anything-cli.exe` (agregado al `PATH` del usuario).
- **Configuración compartida**: `C:\Users\pedro\AppData\Local\Programs\Craft Anything\CraftAnythingData`.

## Cambiar entre Clean Room y Deep Mode

- **Desde la app de escritorio**: usa el interruptor **Clean room / Deep** en la barra superior o en Settings.
- **Desde PowerShell**:
  ```powershell
  craft-anything-cli settings-set --key deep_mode --value true   # Activa Deep Mode (334 herramientas)
  craft-anything-cli settings-set --key deep_mode --value false  # Vuelve a Clean Room (117 herramientas)
  ```
  Tras cambiar el modo, reconecta el servidor MCP (o inicia una nueva conversación) para que Antigravity cargue el conjunto actualizado de herramientas.

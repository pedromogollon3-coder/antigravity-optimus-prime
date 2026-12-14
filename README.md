# Antigravity Optimus Prime — Respaldo y Kit Replicable

Respaldo completo, limpio (sin secretos ni credenciales) y portable de la configuración de **Antigravity** para replicarla en cualquier PC con Windows.

## Qué incluye este kit

| Carpeta / Archivo | Contenido |
| :--- | :--- |
| `plugins/craft-anything/` | Plugin de equipo **Antigravity + Craft Anything v0.7.0** (MCP `--all-tools`, skill *Study → Build → Check → Refine*, reglas de equipo y convivencia con REA). |
| `plugins/hermes-bridge/` | Puente MCP + skill para delegar tareas a **Hermes Agent**. |
| `plugins/opencode-bridge/` | Puente MCP + skill para delegar tareas y segundas opiniones a **OpenCode**. |
| `plugins/migrated-settings/` | Configuración migrada con **REA (`reverse-engineer-anything`)** (MCP + skill) y skills migrados. |
| `skills/` | Colección completa de **47 skills personalizados** (Derecho administrativo/ordenanzas, LaTeX editorial, Kindle KOReader, Remotion, HyperFrames, Three.js, Plan Olimpo, `rea-video`, etc.). |
| `config/AGENTS.md` | Reglas globales de comportamiento y preferencias (Rust vs Python, cero bucles silenciosos, Kindle KOReader). |
| `config/mcp_config.template.json` | Plantilla portable de servidores MCP globales (`chrome-devtools-mcp`, `google-workspace`, `notebooklm`, `flow`). |
| `manifests/marketplace-plugins.json` | Lista de los **18 plugins del Marketplace** instalados (Canva, Google Workspace, Chemistry, Genomics, Scientific Literature, Structural Biology, Android CLI, Firebase, Gemini API, etc.). |
| `install.ps1` | Instalador automático para Windows: instala **Craft Anything v0.7.0** (SHA-256 verificado), copia plugins/skills/reglas, resuelve rutas del nuevo usuario y ejecuta un diagnóstico del entorno. |
| `sync-from-local.ps1` | Script para volver a sincronizar cambios desde `~/.gemini/config/` hacia este repo sin filtrar rutas locales ni secretos. |

## Cómo replicarlo en otra PC (Windows)

1. Instala **Antigravity**, **Git**, **Node.js LTS** y **Python 3.11+**.
2. Clona este repositorio y ejecuta el instalador en PowerShell:

```powershell
git clone https://github.com/pedromogollon3-coder/antigravity-optimus-prime.git
cd antigravity-optimus-prime
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

> Puedes probar primero sin modificar nada con: `.\install.ps1 -DryRun`

3. Instala los prerequisitos opcionales según los puentes que vayas a usar:
   - Para `hermes-bridge` y `opencode-bridge`: `python -m pip install mcp`
   - Para OpenCode: `npm install -g @opencode/cli`
   - Para Hermes Agent: instala `hermes` en `%LOCALAPPDATA%\hermes\bin\hermes.exe`
   - Para REA: corre automáticamente vía `npx -y rea-agents@6.5.0 mcp` (requiere Node.js).
4. Abre **Antigravity**, inicia sesión en tu cuenta y activa los plugins del Marketplace listados en `manifests/marketplace-plugins.json` desde **Customizations / Marketplace**.
5. *(Opcional)* Si deseas usar **Craft Anything** en **Deep Mode** (334 herramientas en lugar de las 117 de Clean Room):
   ```powershell
   craft-anything-cli settings-set --key deep_mode --value true
   ```
   O cambia el interruptor **Clean room / Deep** en la app de escritorio **Craft Anything** (Menú Inicio).

## Cómo actualizar el respaldo desde esta PC

Cada vez que crees o actualices skills o plugins:

```powershell
cd C:\Users\pedro\antigravity-optimus-prime
.\sync-from-local.ps1
git status
git add -A
git commit -m "chore: sync Antigravity Optimus Prime setup"
git push
```

## Qué NO se respalda por seguridad

Este repositorio excluye intencionalmente cualquier dato sensible o específico de máquina:
- `oauth_creds.json`, `google_accounts.json`, `installation_id`, `config.json` (permisos y sesiones locales)
- Archivos `.env`, claves privadas (`.pem`, `.key`) y tokens de API
- `node_modules/`, `.venv/`, `__pycache__/` y cachés temporales
- `CraftAnythingData/` (bases de sesiones y capturas locales)

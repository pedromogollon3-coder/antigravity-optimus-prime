# OpenCode Bridge Plugin for Antigravity

Integrates the local OpenCode CLI (`@opencode/cli`) into Antigravity via:

- **MCP Server (`mcp_config.json` + `scripts/opencode_mcp.py`)**: exposes `opencode_run`, `opencode_list_models`, `opencode_list_sessions`, and `opencode_export_session`.
- **Skill (`skills/opencode-bridge/SKILL.md`)**: guides Antigravity on when and how to delegate tasks to OpenCode.

## Windows Fixes Built In

1. Calls `opencode.exe` directly with `stdin=DEVNULL` (avoiding the `opencode.ps1` stdin hang).
2. Strips `.exe` entries from `PATH` before spawning `opencode.exe` (preventing `EACCES: lstat '...WindowsApps\python.exe\pwsh.exe'`).

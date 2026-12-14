# Hermes Bridge Plugin for Antigravity

Integrates the local **Hermes Agent** CLI (`hermes.exe`) into Antigravity via:

- **MCP Server (`mcp_config.json` + `scripts/hermes_mcp.py`)**: exposes `hermes_run`, `hermes_list_models`, `hermes_list_sessions`, and `hermes_status`.
- **Skill (`skills/hermes-bridge/SKILL.md`)**: guides Antigravity on when and how to delegate tasks to Hermes.

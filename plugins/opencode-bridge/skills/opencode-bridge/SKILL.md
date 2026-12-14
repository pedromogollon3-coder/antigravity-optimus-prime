---
name: opencode-bridge
description: >-
  Delegates coding tasks, second-opinion reviews, or model-specific prompts from
  Antigravity to the local OpenCode CLI via the `opencode-bridge` MCP server (or
  direct CLI fallback). Activate when the user asks to run, delegate, compare,
  or execute something with OpenCode, DeepSeek/OpenRouter/OpenCode models via
  OpenCode, or inspect OpenCode sessions.
---

# OpenCode Bridge

Use this skill whenever the user wants Antigravity to invoke **OpenCode** (`opencode.exe`) for a coding task, code review, second opinion from another provider/model (DeepSeek, OpenRouter, Google AI Studio, or OpenCode free models), or session inspection.

## 1. Preferred Path: MCP Tools (`opencode-bridge`)

When the `opencode-bridge` MCP server is active, prefer calling its tools instead of spawning shells manually:

1. **`opencode_list_models(provider_filter?)`**
   - Call this first if the user did not specify an exact `provider/model` ID or if a configured model returns a 404/deprecation error.
2. **`opencode_run(...)`**
   - `prompt`: Clear, self-contained instruction for OpenCode.
   - `directory`: Workspace/repository path where OpenCode should operate.
   - `model`: Optional `provider/model` (e.g. `deepseek/deepseek-chat`, `opencode/flint-40b-free`, `google/gemini-3.8-flash`).
   - `worktree`: Set `true` when asking OpenCode to make experimental edits in an isolated git worktree.
   - `auto_approve`: Set `true` only when non-interactive edits/commands are explicitly requested by the user.
   - `session_id` / `continue_last`: Reuse a prior session returned in `session_id`.
3. **`opencode_list_sessions(directory?, limit?)`** & **`opencode_export_session(session_id, directory?)`**
   - Inspect or retrieve previous OpenCode runs.

## 2. CLI Fallback (When MCP Tools Are Unavailable)

If the MCP tools are not loaded in the current session, invoke the MCP helper functions or `opencode.exe` directly via Python (do **not** use the `.ps1` wrapper without closing stdin, and always strip `.exe` entries from `PATH` to avoid Windows `WindowsApps\python.exe\pwsh.exe` `EACCES` errors):

```python
import os, subprocess
env = os.environ.copy()
env["PATH"] = os.pathsep.join(
    p for p in env.get("PATH", "").split(os.pathsep)
    if p and not p.lower().endswith(".exe") and os.path.isdir(p)
)
subprocess.run(
    [
        r"C:\Users\pedro\AppData\Roaming\npm\node_modules\@opencode\cli\bin\opencode.exe",
        "run", "--format", "json", "--archived",
        "-m", "opencode/flint-40b-free",
        "Your prompt here",
    ],
    env=env,
    stdin=subprocess.DEVNULL,
    check=False,
)
```

## 3. Guardrails & Troubleshooting

- **Do not pass `--standalone` by default**: it can significantly slow down or stall certain provider calls; the MCP wrapper omits `--standalone` so OpenCode uses its normal runtime.
- **Deprecated models in `opencode.json`**: `google/gemini-2.5-flash` may return HTTP 404 for new API keys; check `opencode_list_models` and prefer active IDs such as `google/gemini-3.8-flash` or `deepseek/deepseek-chat`.
- **Keep edits coordinated**: When `opencode_run` modifies files in the active workspace (`worktree=False`), inspect `git diff` or read modified files before making conflicting edits from Antigravity.

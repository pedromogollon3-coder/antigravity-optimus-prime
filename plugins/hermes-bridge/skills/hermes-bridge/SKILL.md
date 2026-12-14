---
name: hermes-bridge
description: >-
  Delegates tasks, queries, or model-specific runs from Antigravity to the local
  Hermes Agent CLI via the `hermes-bridge` MCP server (or CLI fallback). Activate
  when the user asks to run, consult, delegate, or check status/sessions/models
  in Hermes Agent (including Qwen Cloud, Alibaba, DeepSeek, or Hermes memory and
  skills).
---

# Hermes Bridge

Use this skill whenever the user wants Antigravity to call **Hermes Agent** (`hermes.exe`) so they can leverage Hermes's configured providers (Qwen Cloud `qwen4-max`, Alibaba, DeepSeek, Google AI Studio, OpenRouter), Hermes memory/skills, or inspect Hermes sessions.

## 1. Preferred Path: MCP Tools (`hermes-bridge`)

When the `hermes-bridge` MCP server is loaded, call its tools directly:

1. **`hermes_status()`** & **`hermes_list_models(provider_filter?)`**
   - Use to check the active model/provider, gateway status, or cached model IDs before picking a custom `-m` / `--provider`.
2. **`hermes_run(...)`**
   - `prompt`: Clear, self-contained task or question (sent safely via stdin `--query-file -`).
   - `directory`: Optional workspace directory (`--in`).
   - `model` / `provider` / `reasoning`: Optional overrides (defaults to Hermes's active `config.yaml` model, e.g. `qwen4-max`).
   - `skills`: Optional comma-separated Hermes skill names (`-s`).
   - `worktree`: Set `true` for isolated git worktree edits.
   - `session_id` / `continue_session`: Resume an existing Hermes session.
   - `source`: Defaults to `"tool"` so delegated calls stay tagged separately from interactive CLI/Telegram chats.
3. **`hermes_list_sessions(limit?, source?, workspace?)`**
   - Inspect recent Hermes sessions (CLI, Telegram, or tool runs).

## 2. CLI Fallback (When MCP Tools Are Unavailable)

If the MCP tools are not yet loaded in the current session, invoke `hermes.exe` directly with `--query-file - --oneshot --format stream-json --source tool` and pass the prompt via `stdin`:

```python
import subprocess

subprocess.run(
    [
        r"C:\Users\pedro\AppData\Local\hermes\bin\hermes.exe",
        "chat", "--query-file", "-", "--oneshot", "--format", "stream-json", "--source", "tool",
    ],
    input="Your prompt here",
    text=True,
    encoding="utf-8",
    check=False,
)
```

## 3. Guardrails

- Request concise output from Hermes when delegating large analyses so Antigravity's context window stays lean.
- Do not pass `--yolo` unless the user explicitly asks for unprompted execution of risky commands.
- Note that Hermes prints `Session: local-...` to `stderr` even on normal runs; parse the JSONL `result` event rather than treating stderr presence alone as failure.

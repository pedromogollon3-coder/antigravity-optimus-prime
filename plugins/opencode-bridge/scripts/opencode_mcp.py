#!/usr/bin/env python3
"""MCP server bridging Antigravity to the local OpenCode CLI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("opencode-bridge")


def _resolve_opencode_exe() -> str:
    """Resolve the native opencode.exe binary path on Windows (or PATH fallback)."""
    env_override = os.environ.get("OPENCODE_EXE")
    if env_override and os.path.isfile(env_override):
        return env_override

    appdata = os.environ.get("APPDATA", "")
    if appdata:
        npm_bin = os.path.join(
            appdata, "npm", "node_modules", "@opencode", "cli", "bin", "opencode.exe"
        )
        if os.path.isfile(npm_bin):
            return npm_bin

    for candidate in ("opencode.exe", "opencode"):
        found = shutil.which(candidate)
        if found:
            return found

    raise FileNotFoundError(
        "Could not locate opencode.exe. Set OPENCODE_EXE or ensure @opencode/cli is installed."
    )


def _sanitized_env() -> dict[str, str]:
    """Return process env with PATH cleaned of .exe file entries that cause Bun EACCES."""
    env = os.environ.copy()
    raw_path = env.get("PATH", "")
    clean_entries = [
        entry
        for entry in raw_path.split(os.pathsep)
        if entry and not entry.lower().endswith(".exe") and os.path.isdir(entry)
    ]
    env["PATH"] = os.pathsep.join(clean_entries)
    return env


def _parse_run_ndjson(stdout: str) -> dict[str, Any]:
    """Parse newline-delimited JSON events produced by `opencode run --format json`."""
    session_id: str | None = None
    texts: list[str] = []
    tools_used: list[dict[str, Any]] = []
    errors: list[str] = []
    tokens: dict[str, Any] | None = None
    cost: float | None = None
    finish_reason: str | None = None
    unparsed_lines: list[str] = []

    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            unparsed_lines.append(line)
            continue

        if not isinstance(event, dict):
            continue

        if not session_id and isinstance(event.get("sessionID"), str):
            session_id = event["sessionID"]

        etype = event.get("type")
        part = event.get("part") if isinstance(event.get("part"), dict) else {}

        if etype == "text":
            text_val = part.get("text")
            if isinstance(text_val, str) and text_val:
                texts.append(text_val)
        elif etype in ("tool_use", "tool"):
            tools_used.append(
                {
                    "tool": part.get("tool") or part.get("name"),
                    "state": part.get("state"),
                }
            )
        elif etype == "step_finish":
            if part.get("reason") is not None:
                finish_reason = part.get("reason")
            if isinstance(part.get("tokens"), dict):
                tokens = part["tokens"]
            if part.get("cost") is not None:
                cost = part["cost"]
        elif etype == "error":
            err_obj = event.get("error")
            if isinstance(err_obj, dict):
                msg = err_obj.get("message") or json.dumps(err_obj, ensure_ascii=False)
                errors.append(str(msg))
            else:
                errors.append(str(err_obj or event))

    return {
        "session_id": session_id,
        "response": "".join(texts).strip(),
        "finish_reason": finish_reason,
        "tools_used": tools_used,
        "tokens": tokens,
        "cost": cost,
        "errors": errors,
        "unparsed_lines": unparsed_lines[:10],
    }


def _run_cli(
    args: list[str],
    cwd: str | None = None,
    timeout_seconds: int = 120,
) -> subprocess.CompletedProcess[str]:
    """Execute opencode.exe synchronously with sanitized environment and closed stdin."""
    exe = _resolve_opencode_exe()
    if cwd is not None and not os.path.isdir(cwd):
        raise ValueError(f"Directory does not exist: {cwd}")

    return subprocess.run(
        [exe, *args],
        cwd=cwd,
        env=_sanitized_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
    )


@mcp.tool()
def opencode_run(
    prompt: str,
    directory: str | None = None,
    model: str | None = None,
    agent: str | None = None,
    session_id: str | None = None,
    continue_last: bool = False,
    worktree: bool = False,
    auto_approve: bool = False,
    archived: bool = True,
    files: list[str] | None = None,
    timeout_seconds: int = 180,
) -> str:
    """Run a prompt or coding task through the local OpenCode CLI and return structured JSON.

    Args:
        prompt: Instruction or question to send to OpenCode.
        directory: Optional working directory / repository path for OpenCode.
        model: Optional model in `provider/model` format (e.g. `opencode/flint-40b-free`, `deepseek/deepseek-chat`).
        agent: Optional OpenCode agent name to invoke.
        session_id: Optional existing session ID to continue (`--session`).
        continue_last: Continue the most recent OpenCode session (`--continue`).
        worktree: Isolate changes in a new git worktree (`--worktree`).
        auto_approve: Pass `--auto` to auto-approve permissions not explicitly denied.
        archived: Archive ephemeral runs (`--archived`) unless continuing an interactive session.
        files: Optional list of file paths to attach (`--file`).
        timeout_seconds: Execution timeout in seconds (10 to 600).
    """
    if not prompt or not prompt.strip():
        return json.dumps({"ok": False, "error": "Prompt cannot be empty."}, ensure_ascii=False)

    timeout_clamped = max(10, min(int(timeout_seconds), 600))
    cmd: list[str] = ["run", "--format", "json"]

    if model:
        cmd.extend(["--model", model])
    if agent:
        cmd.extend(["--agent", agent])
    if session_id:
        cmd.extend(["--session", session_id])
    elif continue_last:
        cmd.append("--continue")
    if worktree:
        cmd.append("--worktree")
    if auto_approve:
        cmd.append("--auto")
    if archived and not session_id and not continue_last:
        cmd.append("--archived")
    if files:
        for file_path in files:
            cmd.extend(["--file", file_path])

    cmd.append(prompt)

    try:
        proc = _run_cli(cmd, cwd=directory, timeout_seconds=timeout_clamped)
    except subprocess.TimeoutExpired:
        return json.dumps(
            {
                "ok": False,
                "error": f"OpenCode timed out after {timeout_clamped}s.",
            },
            ensure_ascii=False,
        )
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    parsed = _parse_run_ndjson(proc.stdout)
    ok = proc.returncode == 0 and not parsed["errors"]
    result: dict[str, Any] = {
        "ok": ok,
        "returncode": proc.returncode,
        **parsed,
    }
    if proc.stderr.strip():
        result["stderr"] = proc.stderr.strip()[:2000]
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool()
def opencode_list_models(provider_filter: str | None = None) -> str:
    """List models available in the local OpenCode configuration.

    Args:
        provider_filter: Optional case-insensitive substring to filter models (e.g. 'deepseek', 'google', 'free').
    """
    try:
        proc = _run_cli(["models"], timeout_seconds=30)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    if proc.returncode != 0:
        return json.dumps(
            {
                "ok": False,
                "returncode": proc.returncode,
                "error": proc.stderr.strip() or proc.stdout.strip(),
            },
            ensure_ascii=False,
        )

    models = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    if provider_filter:
        needle = provider_filter.lower()
        models = [m for m in models if needle in m.lower()]

    return json.dumps({"ok": True, "count": len(models), "models": models}, ensure_ascii=False, indent=2)


@mcp.tool()
def opencode_list_sessions(directory: str | None = None, limit: int = 20) -> str:
    """List recent OpenCode sessions for a project directory.

    Args:
        directory: Optional project directory path.
        limit: Maximum number of sessions to return (1 to 100).
    """
    n = max(1, min(int(limit), 100))
    try:
        proc = _run_cli(["session", "list", "--format", "json", "-n", str(n)], cwd=directory, timeout_seconds=30)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    if proc.returncode != 0:
        return json.dumps(
            {
                "ok": False,
                "returncode": proc.returncode,
                "error": proc.stderr.strip() or proc.stdout.strip(),
            },
            ensure_ascii=False,
        )

    try:
        sessions = json.loads(proc.stdout or "[]")
    except json.JSONDecodeError:
        sessions = proc.stdout.strip()

    return json.dumps({"ok": True, "sessions": sessions}, ensure_ascii=False, indent=2)


@mcp.tool()
def opencode_export_session(session_id: str, directory: str | None = None) -> str:
    """Export an OpenCode session's messages and metadata as JSON.

    Args:
        session_id: The OpenCode session ID (e.g. `ses_...`).
        directory: Optional project directory path.
    """
    if not session_id or not session_id.strip():
        return json.dumps({"ok": False, "error": "session_id is required."}, ensure_ascii=False)

    try:
        proc = _run_cli(["session", "export", session_id.strip()], cwd=directory, timeout_seconds=30)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    if proc.returncode != 0:
        return json.dumps(
            {
                "ok": False,
                "returncode": proc.returncode,
                "error": proc.stderr.strip() or proc.stdout.strip(),
            },
            ensure_ascii=False,
        )

    return proc.stdout.strip()


if __name__ == "__main__":
    mcp.run(transport="stdio")

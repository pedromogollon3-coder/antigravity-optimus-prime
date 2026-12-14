#!/usr/bin/env python3
"""MCP server bridging Antigravity to the local Hermes Agent CLI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("hermes-bridge")


def _resolve_hermes_exe() -> str:
    """Resolve the local hermes.exe binary path on Windows (or PATH fallback)."""
    env_override = os.environ.get("HERMES_EXE")
    if env_override and os.path.isfile(env_override):
        return env_override

    local_appdata = os.environ.get("LOCALAPPDATA", "")
    if local_appdata:
        candidate = os.path.join(local_appdata, "hermes", "bin", "hermes.exe")
        if os.path.isfile(candidate):
            return candidate

    for name in ("hermes.exe", "hermes"):
        found = shutil.which(name)
        if found:
            return found

    raise FileNotFoundError(
        "Could not locate hermes.exe. Set HERMES_EXE or ensure Hermes Agent is installed."
    )


def _hermes_home() -> str:
    """Return the Hermes home directory."""
    env_home = os.environ.get("HERMES_HOME")
    if env_home and os.path.isdir(env_home):
        return env_home
    local_appdata = os.environ.get("LOCALAPPDATA", "")
    return os.path.join(local_appdata, "hermes") if local_appdata else os.path.expanduser("~/.hermes")


def _parse_stream_json(stdout: str) -> dict[str, Any]:
    """Parse JSONL events emitted by `hermes chat --format stream-json`."""
    session_id: str | None = None
    chunks: list[str] = []
    final_text: str | None = None
    exit_code: int | None = None
    tokens: dict[str, Any] | None = None
    duration_ms: int | None = None
    tool_events: list[dict[str, Any]] = []
    errors: list[str] = []

    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("session_id:"):
            sid = line.split(":", 1)[1].strip()
            if sid and not session_id:
                session_id = sid
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue

        if not isinstance(event, dict):
            continue

        if not session_id and isinstance(event.get("session_id"), str) and event["session_id"]:
            session_id = event["session_id"]

        etype = event.get("type")
        if etype == "text":
            t = event.get("text")
            if isinstance(t, str):
                chunks.append(t)
        elif etype in ("tool_call", "tool_result", "tool_use"):
            tool_events.append(
                {
                    "type": etype,
                    "name": event.get("name") or event.get("tool"),
                }
            )
        elif etype == "error":
            errors.append(str(event.get("message") or event.get("error") or event))
        elif etype == "result":
            if isinstance(event.get("text"), str):
                final_text = event["text"]
            if event.get("exit_code") is not None:
                exit_code = event["exit_code"]
            if isinstance(event.get("tokens"), dict):
                tokens = event["tokens"]
            if event.get("duration_ms") is not None:
                duration_ms = event["duration_ms"]

    response_text = final_text if final_text is not None else "".join(chunks).strip()
    return {
        "session_id": session_id,
        "response": response_text,
        "exit_code": exit_code,
        "tokens": tokens,
        "duration_ms": duration_ms,
        "tool_events": tool_events,
        "errors": errors,
    }


def _run_hermes(
    args: list[str],
    stdin_text: str | None = None,
    cwd: str | None = None,
    timeout_seconds: int = 120,
) -> subprocess.CompletedProcess[str]:
    """Run hermes.exe with UTF-8 encoding and safe stdio handling."""
    exe = _resolve_hermes_exe()
    if cwd is not None and not os.path.isdir(cwd):
        raise ValueError(f"Directory does not exist: {cwd}")

    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")

    return subprocess.run(
        [exe, *args],
        input=stdin_text,
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL if stdin_text is None else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
    )


@mcp.tool()
def hermes_run(
    prompt: str,
    directory: str | None = None,
    model: str | None = None,
    provider: str | None = None,
    reasoning: str | None = None,
    skills: str | None = None,
    toolsets: str | None = None,
    session_id: str | None = None,
    continue_session: str | None = None,
    create_if_missing: bool = False,
    worktree: bool = False,
    yolo: bool = False,
    max_turns: int | None = None,
    run_budget_seconds: int | None = None,
    image: str | None = None,
    ignore_rules: bool = False,
    source: str = "tool",
    timeout_seconds: int = 240,
) -> str:
    """Run a prompt or task through the local Hermes Agent CLI and return structured JSON.

    Args:
        prompt: Instruction or question for Hermes Agent.
        directory: Optional workspace directory (`--in`).
        model: Optional model override (e.g. `qwen4-max`, `deepseek-v4-pro`, `gemini-3.8-flash`).
        provider: Optional provider override (e.g. `alibaba`, `alibaba-coding-plan`, `deepseek`, `gemini`, `openrouter`).
        reasoning: Optional reasoning effort (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `ultra`).
        skills: Optional comma-separated Hermes skill names to preload (`-s`).
        toolsets: Optional comma-separated toolsets to enable (`-t`).
        session_id: Optional session ID to resume (`--resume`), or `'latest'`.
        continue_session: Optional session name to continue (`--continue`).
        create_if_missing: With `continue_session`, create the named session if absent.
        worktree: Run in an isolated git worktree (`--worktree`).
        yolo: Bypass dangerous command approval prompts (`--yolo`, use carefully).
        max_turns: Optional max tool-calling iterations (`--max-turns`).
        run_budget_seconds: Optional wall-clock budget for the run (`--run-budget`).
        image: Optional local image path to attach (`--image`).
        ignore_rules: Skip AGENTS.md/SOUL.md/memory injection (`--ignore-rules`).
        source: Session source tag (defaults to `'tool'` so runs stay out of CLI clutter).
        timeout_seconds: Subprocess timeout in seconds (10 to 600).
    """
    if not prompt or not prompt.strip():
        return json.dumps({"ok": False, "error": "Prompt cannot be empty."}, ensure_ascii=False)

    timeout_clamped = max(10, min(int(timeout_seconds), 600))
    cmd: list[str] = ["chat", "--query-file", "-", "--oneshot", "--format", "stream-json"]

    if source:
        cmd.extend(["--source", source])
    if directory:
        if not os.path.isdir(directory):
            return json.dumps({"ok": False, "error": f"Directory does not exist: {directory}"}, ensure_ascii=False)
        cmd.extend(["--in", directory])
    if model:
        cmd.extend(["-m", model])
    if provider:
        cmd.extend(["--provider", provider])
    if reasoning:
        cmd.extend(["--reasoning", reasoning])
    if skills:
        cmd.extend(["-s", skills])
    if toolsets:
        cmd.extend(["-t", toolsets])
    if session_id:
        cmd.extend(["--resume", session_id])
    elif continue_session is not None:
        cmd.append("--continue")
        if continue_session:
            cmd.append(continue_session)
        if create_if_missing:
            cmd.append("--create-if-missing")
    if worktree:
        cmd.append("--worktree")
    if yolo:
        cmd.append("--yolo")
    if max_turns is not None:
        cmd.extend(["--max-turns", str(int(max_turns))])
    if run_budget_seconds is not None:
        cmd.extend(["--run-budget", str(int(run_budget_seconds))])
    if image:
        cmd.extend(["--image", image])
    if ignore_rules:
        cmd.append("--ignore-rules")

    try:
        proc = _run_hermes(cmd, stdin_text=prompt, cwd=directory, timeout_seconds=timeout_clamped)
    except subprocess.TimeoutExpired:
        return json.dumps(
            {"ok": False, "error": f"Hermes timed out after {timeout_clamped}s."},
            ensure_ascii=False,
        )
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    parsed = _parse_stream_json(proc.stdout)
    ok = proc.returncode == 0 and (parsed["exit_code"] in (None, 0)) and not parsed["errors"]
    result: dict[str, Any] = {
        "ok": ok,
        "returncode": proc.returncode,
        **parsed,
    }
    stderr_clean = proc.stderr.strip()
    if stderr_clean and not ok:
        result["stderr"] = stderr_clean[:2000]
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool()
def hermes_list_models(provider_filter: str | None = None) -> str:
    """List cached providers and models configured in the local Hermes installation.

    Args:
        provider_filter: Optional case-insensitive substring to filter by provider or model ID.
    """
    home = _hermes_home()
    cache_path = os.path.join(home, "provider_models_cache.json")
    custom_path = os.path.join(home, "models.json")

    providers: dict[str, list[str]] = {}
    if os.path.isfile(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                raw_cache = json.load(f)
            if isinstance(raw_cache, dict):
                for prov, payload in raw_cache.items():
                    label = prov.split("#", 1)[0] if prov.startswith("custom:") else prov
                    models = payload.get("models", []) if isinstance(payload, dict) else []
                    if isinstance(models, list):
                        providers[label] = [str(m) for m in models]
        except Exception as exc:
            return json.dumps({"ok": False, "error": f"Failed reading cache: {exc}"}, ensure_ascii=False)

    saved_presets: list[dict[str, Any]] = []
    if os.path.isfile(custom_path):
        try:
            with open(custom_path, "r", encoding="utf-8") as f:
                raw_presets = json.load(f)
            if isinstance(raw_presets, list):
                for item in raw_presets:
                    if isinstance(item, dict):
                        saved_presets.append(
                            {
                                "name": item.get("name"),
                                "provider": item.get("provider"),
                                "model": item.get("model"),
                            }
                        )
        except Exception:
            pass

    if provider_filter:
        needle = provider_filter.lower()
        filtered: dict[str, list[str]] = {}
        for prov, models in providers.items():
            if needle in prov.lower():
                filtered[prov] = models
            else:
                hits = [m for m in models if needle in m.lower()]
                if hits:
                    filtered[prov] = hits
        providers = filtered
        saved_presets = [
            p
            for p in saved_presets
            if needle in str(p.get("provider", "")).lower()
            or needle in str(p.get("model", "")).lower()
            or needle in str(p.get("name", "")).lower()
        ]

    total_models = sum(len(v) for v in providers.values())
    return json.dumps(
        {
            "ok": True,
            "provider_count": len(providers),
            "total_models": total_models,
            "providers": providers,
            "saved_presets": saved_presets,
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def hermes_list_sessions(
    limit: int = 15,
    source: str | None = None,
    workspace: str | None = None,
) -> str:
    """List recent Hermes Agent sessions.

    Args:
        limit: Max sessions to return (1 to 100).
        source: Optional source filter (e.g. `cli`, `telegram`, `tool`).
        workspace: Optional workspace substring filter.
    """
    n = max(1, min(int(limit), 100))
    cmd = ["sessions", "list", "--limit", str(n)]
    if source:
        cmd.extend(["--source", source])
    if workspace:
        cmd.extend(["--workspace", workspace])

    try:
        proc = _run_hermes(cmd, timeout_seconds=30)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    return json.dumps(
        {
            "ok": proc.returncode == 0,
            "output": proc.stdout.strip(),
            "stderr": proc.stderr.strip()[:1000] if proc.returncode != 0 else "",
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def hermes_status() -> str:
    """Return the current Hermes Agent status (active model, providers, gateway, platforms)."""
    try:
        proc = _run_hermes(["status"], timeout_seconds=30)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    return json.dumps(
        {
            "ok": proc.returncode == 0,
            "status": proc.stdout.strip(),
            "stderr": proc.stderr.strip()[:1000] if proc.returncode != 0 else "",
        },
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")

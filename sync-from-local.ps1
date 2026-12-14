<#
.SYNOPSIS
    Sincroniza los cambios actuales de ~/.gemini/config/ hacia este repositorio de respaldo,
    limpiando caches/secretos y convirtiendo las rutas locales en plantillas portables.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$GeminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$PythonExe = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $PythonExe -or $PythonExe -match "WindowsApps\\python\.exe$") {
    $PythonExe = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $PythonExe) { throw "No se encontro Python para ejecutar la sincronizacion." }

$pyScript = @"
import json, os, pathlib, re, shutil

src_cfg = pathlib.Path(r"$GeminiConfig")
repo = pathlib.Path(r"$RepoRoot")
userprofile = os.environ["USERPROFILE"]
user_re = re.escape(userprofile.replace("\\", "\\\\"))
user_posix_re = re.escape(userprofile.replace("\\", "/"))

custom_plugins = ["craft-anything", "hermes-bridge", "opencode-bridge", "migrated-settings"]
skip_dirs = {"node_modules", ".git", "__pycache__", ".venv", "venv", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
skip_exts = {".pyc", ".pyo", ".log", ".tmp", ".pem", ".key", ".p12", ".pfx", ".kdbx"}
skip_names = {".DS_Store", "Thumbs.db", ".env", ".env.local", ".env.production"}

def clean_copy(src: pathlib.Path, dst: pathlib.Path) -> int:
    if dst.exists():
        shutil.rmtree(dst)
    n = 0
    for dp, dns, fns in os.walk(src):
        dns[:] = [d for d in dns if d not in skip_dirs]
        rel = pathlib.Path(dp).relative_to(src)
        (dst / rel).mkdir(parents=True, exist_ok=True)
        for fn in fns:
            if fn in skip_names or fn.startswith(".env."):
                continue
            sf = pathlib.Path(dp) / fn
            if sf.suffix.lower() in skip_exts:
                continue
            shutil.copy2(sf, dst / rel / fn)
            n += 1
    return n

def templatize(p: pathlib.Path) -> None:
    t = p.read_text(encoding="utf-8")
    t = re.sub(user_re + r"\\\\AppData\\\\Local\\\\Programs\\\\Python\\\\Python[0-9]+\\\\python\.exe", "{{PYTHON_EXE}}", t, flags=re.I)
    t = re.sub(user_re + r"\\\\AppData\\\\Local\\\\Programs\\\\Craft Anything\\\\craft-anything-cli\.exe", "{{CRAFT_ANYTHING_CLI}}", t, flags=re.I)
    t = re.sub(user_re, "{{USERPROFILE}}", t, flags=re.I)
    t = re.sub(user_posix_re, "{{USERPROFILE_POSIX}}", t, flags=re.I)
    p.write_text(t, encoding="utf-8", newline="\n")

(repo / "config").mkdir(exist_ok=True)
if (src_cfg / "AGENTS.md").exists():
    shutil.copy2(src_cfg / "AGENTS.md", repo / "config" / "AGENTS.md")
if (src_cfg / "mcp_config.json").exists():
    dst_mcp = repo / "config" / "mcp_config.template.json"
    shutil.copy2(src_cfg / "mcp_config.json", dst_mcp)
    templatize(dst_mcp)

for pname in custom_plugins:
    sp = src_cfg / "plugins" / pname
    if sp.exists():
        dp = repo / "plugins" / pname
        c = clean_copy(sp, dp)
        if (dp / "mcp_config.json").exists():
            templatize(dp / "mcp_config.json")
        print(f"Synced plugin {pname}: {c} files")

if (src_cfg / "skills").exists():
    c = clean_copy(src_cfg / "skills", repo / "skills")
    print(f"Synced skills: {c} files")

manifest = {"marketplace_plugins": [], "custom_plugins_included": custom_plugins}
for pdir in sorted((src_cfg / "plugins").iterdir()):
    if not pdir.is_dir() or pdir.name in custom_plugins:
        continue
    meta = {}
    pj = pdir / "plugin.json"
    if pj.exists():
        try: meta = json.loads(pj.read_text(encoding="utf-8"))
        except Exception: pass
    manifest["marketplace_plugins"].append({
        "dir": pdir.name,
        "name": meta.get("name", pdir.name),
        "displayName": meta.get("displayName", meta.get("name", pdir.name)),
        "version": meta.get("version", ""),
        "description": meta.get("description", ""),
    })
(repo / "manifests").mkdir(exist_ok=True)
(repo / "manifests" / "marketplace-plugins.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("Updated manifests/marketplace-plugins.json")
"@

& $PythonExe -c $pyScript
Write-Host "`nSincronizacion lista. Revisa 'git status' y haz commit + push." -ForegroundColor Green

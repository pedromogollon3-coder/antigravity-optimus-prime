<#
.SYNOPSIS
    Instala y replica el kit "Antigravity Optimus Prime" en cualquier PC con Windows.
.DESCRIPTION
    1. Instala Craft Anything (app de escritorio + CLI + PATH + acceso directo) con verificación SHA-256.
    2. Copia AGENTS.md, plugins propios (craft-anything, hermes-bridge, opencode-bridge, migrated-settings/REA)
       y todos los skills a ~/.gemini/config/, resolviendo automáticamente las rutas del equipo destino.
    3. Instala o fusiona ~/.gemini/config/mcp_config.json sin sobrescribir servidores existentes.
    4. Ejecuta un diagnóstico de prerequisitos (Python, mcp, Node/npx, OpenCode, Hermes, Claude, etc.).
#>
[CmdletBinding()]
param(
    [string]$CraftVersion = "0.7.0",
    [switch]$SkipCraftAnything,
    [switch]$SkipMcpConfig,
    [switch]$ForceOverwriteMcp,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$GeminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$CraftDir = Join-Path $env:LOCALAPPDATA "Programs\Craft Anything"
$CraftCli = Join-Path $CraftDir "craft-anything-cli.exe"
$CraftGui = Join-Path $CraftDir "craft-anything.exe"

function Write-Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }
function Write-Ok($msg)   { Write-Host "  [OK] $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "  [WARN] $msg" -ForegroundColor Yellow }

function Resolve-PythonExe {
    $candidates = @()
    $cmdPy = Get-Command python -ErrorAction SilentlyContinue
    if ($cmdPy -and $cmdPy.Source -notmatch "WindowsApps\\python\.exe$") {
        $candidates += $cmdPy.Source
    }
    $localPy = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -ExpandProperty FullName
    if ($localPy) { $candidates += $localPy }
    if ($candidates.Count -gt 0) { return $candidates[0] }
    return "python"
}

function Escape-JsonPath([string]$p) {
    return ($p -replace '\\', '\\')
}

function Render-TemplateFile([string]$SrcPath, [string]$DstPath, [string]$PythonExe, [string]$CraftCliPath) {
    $content = Get-Content $SrcPath -Raw -Encoding UTF8
    $userEsc = Escape-JsonPath $env:USERPROFILE
    $userPosix = ($env:USERPROFILE -replace '\\', '/')
    $pyEsc = Escape-JsonPath $PythonExe
    $craftEsc = Escape-JsonPath $CraftCliPath

    $content = $content.Replace("{{PYTHON_EXE}}", $pyEsc)
    $content = $content.Replace("{{CRAFT_ANYTHING_CLI}}", $craftEsc)
    $content = $content.Replace("{{USERPROFILE}}", $userEsc)
    $content = $content.Replace("{{USERPROFILE_POSIX}}", $userPosix)

    if ($DryRun) {
        Write-Host "  [DRY-RUN] Renderizar: $DstPath"
    } else {
        $parent = Split-Path -Parent $DstPath
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
        [System.IO.File]::WriteAllText($DstPath, $content, (New-Object System.Text.UTF8Encoding($false)))
    }
}

function Backup-IfExists([string]$Path) {
    if ((Test-Path $Path) -and (-not $DryRun)) {
        $ts = Get-Date -Format "yyyyMMdd-HHmmss"
        $bak = "$Path.bak.$ts"
        Copy-Item $Path $bak -Force
        Write-Ok "Respaldo previo creado: $bak"
    }
}

Write-Host "==========================================================" -ForegroundColor Magenta
Write-Host "  Antigravity Optimus Prime - Instalador / Replicador" -ForegroundColor Magenta
Write-Host "==========================================================" -ForegroundColor Magenta

$PythonExe = Resolve-PythonExe
Write-Ok "Usuario destino: $env:USERPROFILE"
Write-Ok "Python detectado: $PythonExe"

# 1. Instalar Craft Anything
if (-not $SkipCraftAnything) {
    Write-Step "1/5 Instalando Craft Anything v$CraftVersion (Windows x64 portable)"
    $needInstall = $true
    if (Test-Path $CraftCli) {
        $verOut = (& $CraftCli --version 2>&1) -join " "
        if ($verOut -match [regex]::Escape($CraftVersion)) {
            Write-Ok "Craft Anything $CraftVersion ya esta instalado en $CraftDir"
            $needInstall = $false
        }
    }

    if ($needInstall) {
        if ($DryRun) {
            Write-Host "  [DRY-RUN] Descargaria Craft Anything v$CraftVersion a $CraftDir"
        } else {
            $tmpDir = Join-Path $env:TEMP "craft-anything-install-$CraftVersion"
            New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
            $asset = "craft-anything-$CraftVersion-windows-x64-portable.zip"
            $baseUrl = "https://github.com/storytold/craft-anything/releases/download/v$CraftVersion"
            $zipFile = Join-Path $tmpDir $asset
            $sumsFile = Join-Path $tmpDir "SHA256SUMS.txt"

            $ProgressPreference = "SilentlyContinue"
            Write-Host "  Descargando SHA256SUMS.txt y $asset ..."
            Invoke-WebRequest -Uri "$baseUrl/SHA256SUMS.txt" -OutFile $sumsFile -UseBasicParsing
            Invoke-WebRequest -Uri "$baseUrl/$asset" -OutFile $zipFile -UseBasicParsing

            $expected = (Get-Content $sumsFile | Where-Object { $_ -match ([regex]::Escape($asset) + "$") }) -split '\s+' | Select-Object -First 1
            $actual = (Get-FileHash -Path $zipFile -Algorithm SHA256).Hash.ToLower()
            if ($expected.ToLower() -ne $actual) {
                throw "SHA-256 mismatch para $asset (esperado: $expected, actual: $actual)"
            }
            Write-Ok "Checksum SHA-256 verificado."

            $extractDir = Join-Path $tmpDir "extract"
            if (Test-Path $extractDir) { Remove-Item -Recurse -Force $extractDir }
            Expand-Archive -Path $zipFile -DestinationPath $extractDir -Force

            $top = Get-ChildItem $extractDir
            $srcDir = if ($top.Count -eq 1 -and $top[0].PSIsContainer) { $top[0].FullName } else { $extractDir }
            New-Item -ItemType Directory -Force -Path $CraftDir | Out-Null
            Copy-Item -Path (Join-Path $srcDir "*") -Destination $CraftDir -Recurse -Force

            # PATH del usuario
            $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
            $parts = @($userPath -split ';' | Where-Object { $_ -ne '' })
            if ($parts -notcontains $CraftDir) {
                [Environment]::SetEnvironmentVariable("Path", (($parts + $CraftDir) -join ';'), "User")
                Write-Ok "Agregado al PATH del usuario: $CraftDir"
            }

            # Acceso directo Menú Inicio
            if (Test-Path $CraftGui) {
                $lnk = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Craft Anything.lnk"
                $wsh = New-Object -ComObject WScript.Shell
                $sc = $wsh.CreateShortcut($lnk)
                $sc.TargetPath = $CraftGui
                $sc.WorkingDirectory = $CraftDir
                $sc.Description = "Craft Anything - ArtCraft clean-room inspection and rebuild workbench"
                $sc.Save()
                Write-Ok "Acceso directo creado en el Menu Inicio."
            }

            Remove-Item -Recurse -Force $tmpDir -ErrorAction SilentlyContinue
        }
    }
} else {
    Write-Step "1/5 Craft Anything omitido (-SkipCraftAnything)"
}

# 2. Copiar AGENTS.md global
Write-Step "2/5 Instalando reglas globales (AGENTS.md)"
$agentsSrc = Join-Path $RepoRoot "config\AGENTS.md"
$agentsDst = Join-Path $GeminiConfig "AGENTS.md"
if (-not $DryRun) {
    New-Item -ItemType Directory -Force -Path $GeminiConfig | Out-Null
    Backup-IfExists $agentsDst
    Copy-Item $agentsSrc $agentsDst -Force
    Write-Ok "Instalado: $agentsDst"
} else {
    Write-Host "  [DRY-RUN] Copiaria $agentsSrc -> $agentsDst"
}

# 3. Instalar plugins propios con rutas portables
Write-Step "3/5 Instalando plugins de equipo (craft-anything, hermes-bridge, opencode-bridge, migrated-settings)"
$pluginsSrcRoot = Join-Path $RepoRoot "plugins"
$pluginsDstRoot = Join-Path $GeminiConfig "plugins"
Get-ChildItem $pluginsSrcRoot -Directory | ForEach-Object {
    $pname = $_.Name
    $srcP = $_.FullName
    $dstP = Join-Path $pluginsDstRoot $pname
    if ($DryRun) {
        Write-Host "  [DRY-RUN] Plugin: $pname -> $dstP"
    } else {
        New-Item -ItemType Directory -Force -Path $dstP | Out-Null
        Copy-Item -Path (Join-Path $srcP "*") -Destination $dstP -Recurse -Force
        $mcpFile = Join-Path $dstP "mcp_config.json"
        if (Test-Path $mcpFile) {
            Render-TemplateFile -SrcPath (Join-Path $srcP "mcp_config.json") -DstPath $mcpFile -PythonExe $PythonExe -CraftCliPath $CraftCli
        }
        Write-Ok "Plugin instalado: $pname"
    }
}

# 4. Instalar skills de usuario
Write-Step "4/5 Instalando skills de usuario (~/.gemini/config/skills)"
$skillsSrcRoot = Join-Path $RepoRoot "skills"
$skillsDstRoot = Join-Path $GeminiConfig "skills"
$skillDirs = Get-ChildItem $skillsSrcRoot -Directory
if ($DryRun) {
    Write-Host "  [DRY-RUN] Copiaria $($skillDirs.Count) skills a $skillsDstRoot"
} else {
    New-Item -ItemType Directory -Force -Path $skillsDstRoot | Out-Null
    foreach ($sd in $skillDirs) {
        $dstS = Join-Path $skillsDstRoot $sd.Name
        New-Item -ItemType Directory -Force -Path $dstS | Out-Null
        Copy-Item -Path (Join-Path $sd.FullName "*") -Destination $dstS -Recurse -Force
    }
    Write-Ok "Instalados $($skillDirs.Count) skills en $skillsDstRoot"
}

# 5. Instalar o fusionar mcp_config.json global
if (-not $SkipMcpConfig) {
    Write-Step "5/5 Configurando ~/.gemini/config/mcp_config.json"
    $tplPath = Join-Path $RepoRoot "config\mcp_config.template.json"
    $dstMcp = Join-Path $GeminiConfig "mcp_config.json"
    $tmpRendered = Join-Path $env:TEMP "antigravity-mcp-rendered.json"
    Render-TemplateFile -SrcPath $tplPath -DstPath $tmpRendered -PythonExe $PythonExe -CraftCliPath $CraftCli

    if (-not $DryRun) {
        if ((Test-Path $dstMcp) -and (-not $ForceOverwriteMcp)) {
            Backup-IfExists $dstMcp
            $existing = Get-Content $dstMcp -Raw -Encoding UTF8 | ConvertFrom-Json
            $incoming = Get-Content $tmpRendered -Raw -Encoding UTF8 | ConvertFrom-Json
            if (-not $existing.mcpServers) {
                $existing | Add-Member -MemberType NoteProperty -Name "mcpServers" -Value ([PSCustomObject]@{})
            }
            $added = @()
            foreach ($prop in $incoming.mcpServers.PSObject.Properties) {
                if (-not ($existing.mcpServers.PSObject.Properties.Name -contains $prop.Name)) {
                    $existing.mcpServers | Add-Member -MemberType NoteProperty -Name $prop.Name -Value $prop.Value
                    $added += $prop.Name
                }
            }
            $jsonOut = $existing | ConvertTo-Json -Depth 10
            [System.IO.File]::WriteAllText($dstMcp, $jsonOut, (New-Object System.Text.UTF8Encoding($false)))
            Write-Ok "mcp_config.json fusionado. Servidores nuevos agregados: $(if ($added.Count) { $added -join ', ' } else { '(ninguno; ya existian)' })"
        } else {
            Backup-IfExists $dstMcp
            Copy-Item $tmpRendered $dstMcp -Force
            Write-Ok "mcp_config.json instalado en $dstMcp"
        }
        Remove-Item $tmpRendered -Force -ErrorAction SilentlyContinue
    }
} else {
    Write-Step "5/5 mcp_config.json omitido (-SkipMcpConfig)"
}

# Diagnóstico final de prerequisitos
Write-Step "Diagnostico de entorno en esta PC"
$checks = @(
    @{ Name = "craft-anything-cli"; Ok = (Test-Path $CraftCli); Hint = "Vuelve a ejecutar sin -SkipCraftAnything" },
    @{ Name = "node"; Ok = [bool](Get-Command node -ErrorAction SilentlyContinue); Hint = "Instala Node.js LTS (necesario para REA y MCP Node)" },
    @{ Name = "npx"; Ok = [bool](Get-Command npx -ErrorAction SilentlyContinue); Hint = "Viene con Node.js LTS" },
    @{ Name = "python"; Ok = ($PythonExe -ne "python" -or [bool](Get-Command python -ErrorAction SilentlyContinue)); Hint = "Instala Python 3.11+ y luego: pip install mcp" },
    @{ Name = "opencode"; Ok = [bool](Get-Command opencode -ErrorAction SilentlyContinue); Hint = "npm install -g @opencode/cli" },
    @{ Name = "hermes"; Ok = [bool](Get-Command hermes -ErrorAction SilentlyContinue); Hint = "Instala Hermes Agent si usaras hermes-bridge" },
    @{ Name = "claude"; Ok = [bool](Get-Command claude -ErrorAction SilentlyContinue); Hint = "Opcional: npm install -g @anthropic-ai/claude-code" },
    @{ Name = "uv"; Ok = [bool](Get-Command uv -ErrorAction SilentlyContinue); Hint = "Opcional para skills de ciencia/Python" }
)
foreach ($c in $checks) {
    if ($c.Ok) { Write-Ok "$($c.Name) listo" }
    else       { Write-Warn "$($c.Name) no encontrado -> $($c.Hint)" }
}

if ($PythonExe -ne "python" -or (Get-Command python -ErrorAction SilentlyContinue)) {
    & $PythonExe -c "import mcp" 2>$null
    if ($LASTEXITCODE -eq 0) { Write-Ok "Paquete Python 'mcp' instalado (hermes-bridge / opencode-bridge listos)" }
    else { Write-Warn "Falta el paquete Python 'mcp' para hermes-bridge/opencode-bridge -> ejecuta: `"$PythonExe`" -m pip install mcp" }
}

$manifestPath = Join-Path $RepoRoot "manifests\marketplace-plugins.json"
if (Test-Path $manifestPath) {
    $mf = Get-Content $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    Write-Host "`nPlugins del Marketplace registrados ($($mf.marketplace_plugins.Count)) para instalar desde Antigravity:" -ForegroundColor Cyan
    $mf.marketplace_plugins | ForEach-Object { Write-Host "  - $($_.displayName) ($($_.name))" }
}

Write-Host "`nListo. Reinicia Antigravity (o abre una nueva conversacion) para cargar los plugins y MCP." -ForegroundColor Green

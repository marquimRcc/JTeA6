<#
.SYNOPSIS
Provisiona de forma 100% isolada o runtime VGLALALA/vodka-rdna (v1.4.2-pre.2) para AMD RX 6750 XT no Windows.
.DESCRIPTION
- Valida o SHA-256 oficial do pacote vodka-rdna-win64.zip antes de extrair.
- Instala apenas os runtimes necessarios para AMD (Shaders, D3D12, FSR, XeSS, SDL3).
- Configura modo portatil (launcher-config.json) com data/ e cache/ dentro de InstallRoot,
  garantindo zero escrita em %APPDATA% (disco C:) e zero modificacao na pasta do jogo ou em instalacoes existentes.
- Cria scripts 1-clique (2K/Series-X, 1080p/Series-S e Launcher GUI) e atalho na Area de Trabalho.
#>
[CmdletBinding()]
param(
    [Parameter()]
    [ValidateNotNullOrEmpty()]
    [string]$InstallRoot = 'E:\outros\GTA6\vodka-rdna-1.4.2-pre.2',

    [Parameter()]
    [ValidateNotNullOrEmpty()]
    [string]$GameDir = 'E:\outros\GTA6\GTA6.Xbox.v1.0.2.1-CYBERLEEK',

    [Parameter()]
    [string[]]$ProtectedDirs = @(
        'E:\outros\GTA6\larp-amd',
        'E:\outros\GTA6\vodka-rdna-1.4.1-pre.4'
    ),

    [Parameter()]
    [string]$IconPath = 'E:\outros\GTA6\gta-6-original.ico',

    [Parameter()]
    [string]$ShortcutName = 'GTA6 - RX6750XT (Vodka-RDNA 1.4.2-pre2).lnk'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$ReleaseTag = 'v1.4.2-pre.2'
$ExpectedZipSha256 = 'da62e80220da6c3b6f1e3f709c777f9711fb2e9e846a7786b8edd4370b700e9f'
$BaseReleaseUrl = "https://github.com/VGLALALA/vodka-rdna/releases/download/$ReleaseTag"

$normInstall = [System.IO.Path]::GetFullPath($InstallRoot).TrimEnd('\')
$normGame    = [System.IO.Path]::GetFullPath($GameDir).TrimEnd('\')

foreach ($p in @($ProtectedDirs + @($normGame))) {
    $normProtected = [System.IO.Path]::GetFullPath($p).TrimEnd('\')
    if ($normInstall -ieq $normProtected -or
        $normInstall.StartsWith("$normProtected\", [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Recusado por seguranca: InstallRoot ($normInstall) nao pode coincidir nem ficar dentro de '$normProtected'."
    }
}

$resolvedGameExe = Join-Path $normGame 'game_scarlett_master.exe'
if (-not (Test-Path -LiteralPath $resolvedGameExe -PathType Leaf)) {
    throw "Executavel do titulo nao encontrado em: $resolvedGameExe"
}

$dataDir      = Join-Path $normInstall 'data'
$titleDataDir = Join-Path $dataDir '7952987A'
$cacheDir     = Join-Path $normInstall 'cache'
$logsDir      = Join-Path $normInstall 'logs'
New-Item -ItemType Directory -Force -Path $InstallRoot, $titleDataDir, $cacheDir, $logsDir | Out-Null

$zipPath = Join-Path $normInstall 'vodka-rdna-win64.zip'
$shaPath = Join-Path $normInstall 'SHA256SUMS.txt'

if (-not (Test-Path -LiteralPath (Join-Path $normInstall 'vodka.exe') -PathType Leaf)) {
    Invoke-WebRequest -Uri "$BaseReleaseUrl/SHA256SUMS.txt" -OutFile $shaPath -UseBasicParsing
    Invoke-WebRequest -Uri "$BaseReleaseUrl/vodka-rdna-win64.zip" -OutFile $zipPath -UseBasicParsing

    $actualHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
    if ($actualHash -ne $ExpectedZipSha256) {
        Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
        throw "Falha de integridade SHA-256! Esperado: $ExpectedZipSha256 | Obtido: $actualHash"
    }
    Expand-Archive -LiteralPath $zipPath -DestinationPath $normInstall -Force
}

$runtimeScript = Join-Path $normInstall 'scripts\get-runtimes.ps1'
try {
    Set-StrictMode -Off
    & $runtimeScript -Destination $normInstall -Components @('Shaders', 'D3D12', 'FSR', 'XeSS', 'SDL3')
} finally {
    Set-StrictMode -Version Latest
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

[System.IO.File]::WriteAllText((Join-Path $normInstall 'play.txt'), $resolvedGameExe, $utf8NoBom)

$launcherCfg = [ordered]@{
    paths = [ordered]@{
        gameDir       = $normGame
        larpExe       = (Join-Path $normInstall 'vodka.exe')
        dataDir       = $dataDir
        cacheDir      = $cacheDir
        bindings      = (Join-Path $normInstall 'bindings.ini')
        shaderReplace = (Join-Path $normInstall 'shader-replace')
    }
    launch = [ordered]@{
        console            = 'series-x'
        resolution         = '2560x1440'
        skipIntro          = $true
        streamBudget       = $null
        cardBudget         = $null
        keptMipsMb         = $null
        ultimateEdition    = $false
        viceCityPack       = $false
        dlssPreset         = 'default'
        dlssInt8           = 'off'
        rt                 = 'hardware'
        mipBias            = $null
        subrenderWorkers   = 8
        pipelineWorkers    = $null
        lazyPipelines      = $true
        perfOverlay        = $true
        hidePipelineBanner = $false
        autoMinimize       = $true
        gameLanguage       = 'pt-BR'
        overlayLanguage    = 'auto'
        ultrawide          = $false
        allowTearing       = $true
        vsync              = $false
        asyncCompute       = $true
        weatherFix         = $false
        dsTriggers         = $true
        dsTriggerStrength  = 'strong'
        dsLightbar         = 'dynamic'
        dsHaptics          = $true
        dstorageCacheGb    = $null
        useMfgUnlocker     = $false
        mfgUnlocker        = ''
        diagnosticMode     = $false
        graphicsPreset     = 'high'
        graphicsOverride   = $true
        customEnv          = [ordered]@{
            LARP_THIN_BOOST        = 'highest'
            LARP_DSTORAGE_YIELD_MS = '4'
        }
    }
    theme = [ordered]@{
        preset = 'ember'
        colors = [ordered]@{}
    }
    mods = [ordered]@{
        enabled     = $true
        scriptHooks = @()
    }
    language = 'pt-BR'
}
[System.IO.File]::WriteAllText(
    (Join-Path $normInstall 'launcher-config.json'),
    ($launcherCfg | ConvertTo-Json -Depth 6),
    $utf8NoBom
)

$settingsPath = Join-Path $titleDataDir 'settings.ini'
if (-not (Test-Path -LiteralPath $settingsPath -PathType Leaf)) {
    $settingsIni = @(
        'first_person = off'
        'frame_rate = 60'
        'upscaler = fsr'
        'upscaler_mode = balanced'
        'frame_generation = 2x'
        'frame_generator = default'
        'anti_lag = off'
        'reflex = off'
        'motion_blur = off'
        'texture_detail = default'
    ) -join "`r`n"
    [System.IO.File]::WriteAllText($settingsPath, ($settingsIni + "`r`n"), $utf8NoBom)
}

function New-VodkaLaunchCmd {
    param([string]$Resolution, [string]$ConsoleProfile, [string]$Label)
    @"
@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

set "LARP_GAME_DIR=$normGame"
set "LARP_DATA_DIR=%ROOT%\data"
set "LARP_CACHE_DIR=%ROOT%\cache"
set "LARP_SHADER_REPLACE=%ROOT%\shader-replace"
set "LARP_FSR_PATH=%ROOT%\fsr"
set "LARP_XESS_PATH=%ROOT%\xess"
set "LARP_CRASH_LOG=%ROOT%\data\7952987A\crashes.log"

set "LARP_RESOLUTION=$Resolution"
set "LARP_FRAME_RATE=60"
set "LARP_GAME_LANGUAGE=pt-BR"
set "LARP_PERF_OVERLAY=1"
set "LARP_LAZY_PIPELINES=1"
set "LARP_SUBRENDER_WORKERS=8"
set "LARP_NO_TEARING=1"
set "LARP_ASYNC_COMPUTE=1"

rem AMD RDNA 2 + i5-12400F anti-hitch tuning (v1.4.2-pre.2 gerencia threads por CPU e VRAM <17 GiB nativamente)
set "LARP_THIN_BOOST=highest"
set "LARP_DSTORAGE_YIELD_MS=4"

if not exist "%LARP_GAME_DIR%\game_scarlett_master.exe" (
  echo [ERRO] game_scarlett_master.exe nao encontrado em "%LARP_GAME_DIR%" 1>&2
  pause
  exit /b 2
)

echo ============================================================================
echo  VODKA-RDNA $ReleaseTag - $Label
echo  Saves/Settings : %LARP_DATA_DIR%
echo  Shader Cache   : %LARP_CACHE_DIR% (packfiles cache-v06)
echo ============================================================================

"%ROOT%\vodka.exe" run "%LARP_GAME_DIR%\game_scarlett_master.exe" --console $ConsoleProfile --execute %*
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
  echo.
  echo [AVISO] vodka.exe encerrou com codigo %EXIT_CODE%.
  pause
)
exit /b %EXIT_CODE%
"@
}

[System.IO.File]::WriteAllText(
    (Join-Path $normInstall 'Play-VodkaRDNA-RX6750XT.cmd'),
    (New-VodkaLaunchCmd -Resolution '2560x1440' -ConsoleProfile 'series-x' -Label 'Perfil Isolado AMD RX 6750 XT (2560x1440 / Series-X / XeSS FG)'),
    [System.Text.Encoding]::ASCII
)

[System.IO.File]::WriteAllText(
    (Join-Path $normInstall 'Play-VodkaRDNA-RX6750XT-1080p-Perf.cmd'),
    (New-VodkaLaunchCmd -Resolution '1920x1080' -ConsoleProfile 'series-s' -Label 'Perfil Desempenho AMD RX 6750 XT (1920x1080 / Series-S / XeSS FG)'),
    [System.Text.Encoding]::ASCII
)

$launcherCmd = @"
@echo off
setlocal
set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "LARP_GAME_DIR=$normGame"
set "LARP_DATA_DIR=%ROOT%\data"
set "LARP_CACHE_DIR=%ROOT%\cache"
start "" "%ROOT%\vodka-launcher.exe"
"@
[System.IO.File]::WriteAllText((Join-Path $normInstall 'Launcher-VodkaRDNA-RX6750XT.cmd'), $launcherCmd, [System.Text.Encoding]::ASCII)

$desktop = [Environment]::GetFolderPath('Desktop')
$lnkPath = Join-Path $desktop $ShortcutName
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut($lnkPath)
$sc.TargetPath = Join-Path $normInstall 'Play-VodkaRDNA-RX6750XT.cmd'
$sc.WorkingDirectory = $normInstall
if (Test-Path -LiteralPath $IconPath -PathType Leaf) {
    $sc.IconLocation = "$IconPath,0"
}
$sc.Description = 'VODKA-RDNA v1.4.2-pre.2 Isolado (RX 6750 XT - 2K - XeSS FG)'
$sc.Save()

Write-Output "Provisionamento concluido em: $normInstall"
Write-Output "Atalho criado em: $lnkPath"

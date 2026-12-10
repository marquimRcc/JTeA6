[CmdletBinding()]
param(
  [int]$Repeats = 3,
  [int]$SecondsPerRun = 180,
  [string]$OutputRoot = ""
)

$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if ([string]::IsNullOrWhiteSpace($OutputRoot)) {
  $OutputRoot = Join-Path $Repo ("bench-rx6750xt-windows\{0}" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
}
New-Item -ItemType Directory -Force -Path $OutputRoot | Out-Null

function Write-Log([string]$Message) {
  Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $Message)
}

$launcher = Join-Path $Repo 'Play-VIctory.cmd'
if (-not (Test-Path $launcher)) { throw "Play-VIctory.cmd não encontrado em $Repo" }

$hardware = Join-Path $OutputRoot 'hardware.txt'
@(
  "Data: $(Get-Date -Format o)"
  "OS: $((Get-CimInstance Win32_OperatingSystem).Caption)"
  "CPU: $((Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name))"
  "RAM_GB: $([math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 2))"
  "GPU: $((Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name + ' | VRAM=' + $_.AdapterRAM }))"
  "Driver: $((Get-CimInstance Win32_VideoController | ForEach-Object { $_.DriverVersion }))"
  "PowerShell: $($PSVersionTable.PSVersion)"
) | Set-Content -LiteralPath $hardware -Encoding UTF8

function Invoke-Case([string]$Fsr, [int]$RunNumber) {
  $name = "1080p-fsr-$Fsr-run$RunNumber"
  $caseDir = Join-Path $OutputRoot $name
  $logDir = Join-Path $caseDir 'logs'
  New-Item -ItemType Directory -Force -Path $logDir | Out-Null
  $stdout = Join-Path $caseDir 'launcher.log'
  Write-Log "Executando $name por $SecondsPerRun segundos"

  $psi = [System.Diagnostics.ProcessStartInfo]::new()
  $psi.FileName = 'cmd.exe'
  $psi.Arguments = "/d /c `"$launcher`""
  $psi.WorkingDirectory = $Repo
  $psi.UseShellExecute = $false
  $psi.RedirectStandardOutput = $true
  $psi.RedirectStandardError = $true
  $psi.CreateNoWindow = $true
  $psi.Environment['VICTORY_OUTPUT'] = '1920x1080'
  $psi.Environment['VICTORY_FSR'] = $Fsr
  $psi.Environment['VICTORY_BVH_BUILDER'] = '0'
  $psi.Environment['VICTORY_FIDELITYFX_FRAMEGEN'] = '0'
  $psi.Environment['VICTORY_CARD_PULL'] = '0'
  if ($env:VICTORY_GAME_DIR) { $psi.Environment['VICTORY_GAME_DIR'] = $env:VICTORY_GAME_DIR }
  $psi.Environment['VICTORY_LOG_DIR'] = $logDir

  $process = [System.Diagnostics.Process]::new()
  $process.StartInfo = $psi
  [void]$process.Start()
  $outTask = $process.StandardOutput.ReadToEndAsync()
  $errTask = $process.StandardError.ReadToEndAsync()
  if (-not $process.WaitForExit($SecondsPerRun * 1000)) {
    Write-Log "Tempo atingido; encerrando processo e filhos"
    & taskkill.exe /PID $process.Id /T /F 2>$null | Out-Null
    $process.WaitForExit()
  }
  [System.IO.File]::WriteAllText($stdout, ($outTask.Result + "`r`n" + $errTask.Result), [Text.UTF8Encoding]::new($false))
  Copy-Item -LiteralPath (Join-Path $Repo 'logs\*') -Destination $logDir -Force -ErrorAction SilentlyContinue
}

foreach ($fsr in @('performance', 'quality')) {
  foreach ($run in 1..$Repeats) { Invoke-Case $fsr $run }
}

$summary = Join-Path $OutputRoot 'summary.txt'
@(
  'RX 6750 XT Windows benchmark'
  "Output: 1920x1080 | Repetições: $Repeats | Segundos por execução: $SecondsPerRun"
  "Repo: $Repo"
  ''
  'Os FPS/frametimes dependem do log do runner e do overlay do próprio build.'
  'Arquivos coletados:'
  (Get-ChildItem -LiteralPath $OutputRoot -Recurse -File | ForEach-Object FullName)
) | Set-Content -LiteralPath $summary -Encoding UTF8
Write-Log "Concluído. Relatório: $summary"

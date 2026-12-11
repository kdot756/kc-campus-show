# Runs Blender headless and waits for it to finish.
#   pwsh -File run-blender.ps1 -Script build.py [-Blend file.blend] [-Args "--shot 3"] [-TimeoutMin 120]
# Linux (Grok kit): runs `blender` from PATH (or $env:BLENDER_BIN) under `timeout`.
# Windows (Kendal's PC): uses the Microsoft Store launcher alias, exactly like the original script.
param([Parameter(Mandatory)][string]$Script, [string]$Blend = "", [string]$Args = "", [int]$TimeoutMin = 180, [ValidateSet("","vulkan","opengl")][string]$Backend = "opengl")

if (-not $IsWindows) {
  $blender = if ($env:BLENDER_BIN) { $env:BLENDER_BIN } else { 'blender' }
  $a = @('-b')
  if ($Blend) { $a += $Blend } else { $a += '--factory-startup' }
  if ($Backend) { $a += @('--gpu-backend', $Backend) }
  $a += @('-P', $Script)
  if ($Args) { $a += '--'; $a += ($Args -split ' ' | Where-Object { $_ -ne '' }) }
  $log = Join-Path $PSScriptRoot ("renders/blender-" + [IO.Path]::GetFileNameWithoutExtension($Script) + ".log")
  New-Item -ItemType Directory -Force -Path (Split-Path $log) | Out-Null
  & timeout ("{0}m" -f $TimeoutMin) $blender @a *> $log
  $code = $LASTEXITCODE
  if ($code -eq 124) { Write-Output "TIMEOUT after $TimeoutMin min (log: $log)"; exit 1 }
  if ($code -ne 0) { Write-Output "blender exited with code $code (log: $log)"; exit 1 }
  Write-Output "blender finished (log: $log)"; exit 0
}

$launcher = "$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe"
$before = @(Get-Process blender -ErrorAction SilentlyContinue | ForEach-Object Id)
$a = @('-b')
if ($Blend) { $a += "`"$Blend`"" } else { $a += '--factory-startup' }
if ($Backend) { $a += @('--gpu-backend', $Backend) }
$a += @('-P', "`"$Script`"")
if ($Args) { $a += '--'; $a += $Args }
Start-Process -FilePath $launcher -ArgumentList $a -WindowStyle Hidden | Out-Null
$deadline = (Get-Date).AddMinutes($TimeoutMin)
$mine = @()
for ($i = 0; $i -lt 60 -and -not $mine; $i++) {
  Start-Sleep -Milliseconds 500
  $mine = @(Get-Process blender -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.Id } | ForEach-Object Id)
}
if (-not $mine) { Write-Output "blender did not start (or finished instantly)"; exit 0 }
while ((Get-Date) -lt $deadline) {
  $alive = @($mine | Where-Object { Get-Process -Id $_ -ErrorAction SilentlyContinue })
  if (-not $alive) { Write-Output "blender finished"; exit 0 }
  Start-Sleep -Seconds 2
}
Write-Output "TIMEOUT after $TimeoutMin min"; $mine | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }; exit 1

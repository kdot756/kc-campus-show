# Runs Blender headless through the Microsoft Store launcher alias (blender.exe inside WindowsApps can't be started
# directly) and waits until every blender.exe it spawned has exited.
#   powershell -File run-blender.ps1 -Script build.py [-Blend file.blend] [-Args "--shot 3"] [-TimeoutMin 120]
param([Parameter(Mandatory)][string]$Script, [string]$Blend = "", [string]$Args = "", [int]$TimeoutMin = 180, [ValidateSet("","vulkan","opengl")][string]$Backend = "")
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

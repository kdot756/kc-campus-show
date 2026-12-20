# After the first PC range finishes, render EP19 frames 1361-1500 on this PC.
$b = "C:\Users\kenda\Desktop\Side Hussle\Youtube\Shorts Rebrand\KC Campus Show\production\blender"
Set-Location $b
[Environment]::CurrentDirectory = $b
$log = "$b\renders\EP19\pc-render.log"
while (-not ((Test-Path $log) -and (Select-String -Path $log -Pattern '^DONE$' -Quiet))) { Start-Sleep 30 }
for ($first = 1361; $first -le 1500; $first += 120) {
  $last = [Math]::Min($first + 119, 1500)
  & powershell -NoProfile -ExecutionPolicy Bypass -File "$b\run-blender.ps1" -Blend "ep19.blend" -Script "render_ep06.py" -Args "frames $first $last" -TimeoutMin 90
  "$(Get-Date -Format o) batch $first-$last" | Add-Content $log
}
"DONE2" | Add-Content $log
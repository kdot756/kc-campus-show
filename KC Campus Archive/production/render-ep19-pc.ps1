# Render EP19 frames 1501-2187 on this PC in resumable batches (the cloud takes 1-1500).
$b = "C:\Users\kenda\Desktop\Side Hussle\Youtube\Shorts Rebrand\KC Campus Show\production\blender"
Set-Location $b
[Environment]::CurrentDirectory = $b
$log = "$b\renders\EP19\pc-render.log"
for ($first = 1501; $first -le 2187; $first += 120) {
  $last = [Math]::Min($first + 119, 2187)
  & powershell -NoProfile -ExecutionPolicy Bypass -File "$b\run-blender.ps1" -Blend "ep19.blend" -Script "render_ep06.py" -Args "frames $first $last" -TimeoutMin 90
  "$(Get-Date -Format o) batch $first-$last" | Add-Content $log
}
"DONE" | Add-Content $log
$b = "C:\Users\kenda\Desktop\Side Hussle\Youtube\Shorts Rebrand\KC Campus Show\production\blender"
Set-Location $b
[Environment]::CurrentDirectory = $b
$log = "$b\renders\EP19\ending-render.log"
foreach ($r in @(@(2031,2165),@(2166,2300))) {
  & powershell -NoProfile -ExecutionPolicy Bypass -File "$b\run-blender.ps1" -Blend "ep19.blend" -Script "render_ep06.py" -Args "frames $($r[0]) $($r[1])" -TimeoutMin 90
  "$(Get-Date -Format o) batch $($r[0])-$($r[1])" | Add-Content $log
}
"DONE" | Add-Content $log
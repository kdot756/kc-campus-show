# Local EEVEE batches for Carol's Ninja Ambush. Prints only on failure or when every frame is saved.
$root = '/opt/kc/Youtube/Shorts Rebrand/KC Campus Show/production/blender'
$ps1 = Join-Path $root 'run-blender.ps1'
$blend = Join-Path $root 'ep22_carol.blend'
$script = Join-Path $root 'render_ep22_carol.py'
$rev = (Get-FileHash -Algorithm SHA256 -LiteralPath $blend).Hash.ToLower().Substring(0, 12)
$frames = Join-Path $root ('frames_ep22_carol_' + $rev)
$log = Join-Path $root 'renders\EP22\batches.log'
$end = 2037
New-Item -ItemType Directory -Force -Path (Split-Path $log) | Out-Null
if (Get-Process blender -ErrorAction SilentlyContinue) {
    Write-Output 'FAILED blender already running'
    exit 1
}
for ($start = 1; $start -le $end; $start += 100) {
    $stop = [Math]::Min($start + 99, $end)
    $stamp = Get-Date -Format 'HH:mm:ss'
    Add-Content -Path $log -Value "$stamp batch $start-$stop"
    & powershell -NoProfile -File $ps1 -Blend $blend -Script $script -Args "batch $start $stop" -Backend vulkan -TimeoutMin 40
    $bad = @()
    foreach ($frame in $start..$stop) {
        $path = Join-Path $frames ('f{0:d4}.jpg' -f $frame)
        if (-not (Test-Path -LiteralPath $path) -or (Get-Item -LiteralPath $path).Length -lt 1000) { $bad += $frame }
    }
    if ($bad.Count -gt 0) {
        Write-Output ("FAILED batch {0}-{1} missing {2}" -f $start, $stop, ($bad[0..([Math]::Min(4, $bad.Count - 1))] -join ','))
        exit 1
    }
}
Write-Output "DONE frames 1-$end"

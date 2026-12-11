param([int]$First = 1, [int]$Last = 1984, [int]$Chunk = 320, [int]$Resolution = 67)
$ErrorActionPreference = 'Stop'
$Work = $PSScriptRoot
$Blender = Join-Path $Work 'blender'
$Launcher = 'C:/Users/kenda/AppData/Local/Microsoft/WindowsApps/blender-launcher.exe'
$Scene = Join-Path $Blender 'ep04.blend'
$Render = Join-Path $Blender 'render_ep04.py'
$FrameDir = Join-Path $Blender 'frames_ep04'
$Logs = Join-Path $Blender 'renders'
$Trace = Join-Path $Logs 'ep04_supervisor.log'

function Write-Trace([string]$Message) {
    Add-Content -LiteralPath $Trace -Value ("{0:HH:mm:ss} {1}" -f (Get-Date), $Message)
}

function Test-Frame([string]$File) {
    if (!(Test-Path -LiteralPath $File)) { return $false }
    $stream = [System.IO.File]::OpenRead($File)
    try {
        if ($stream.Length -lt 1000) { return $false }
        $null = $stream.Seek(-2, 'End')
        return (($stream.ReadByte() -eq 255) -and ($stream.ReadByte() -eq 217))
    } finally {
        $stream.Dispose()
    }
}

for ($start = $First; $start -le $Last; $start += $Chunk) {
    $end = [Math]::Min($Last, $start + $Chunk - 1)
    for ($attempt = 1; $attempt -le 7; $attempt++) {
        if (Test-Frame (Join-Path $FrameDir ('f{0:D4}.jpg' -f $end))) { break }
        $before = @(Get-Process blender -ErrorAction SilentlyContinue | ForEach-Object Id)
        $argsList = @('-b', ('"' + $Scene + '"'), '-t', '4', '-P', ('"' + $Render + '"'),
            '--', 'frames', "$start", "$end", "$Resolution")
        Write-Trace "Rendering $start-$end (pass $attempt)"
        Start-Process -FilePath $Launcher -ArgumentList $argsList -WindowStyle Hidden -WorkingDirectory $Blender | Out-Null
        $worker = @()
        for ($i = 0; $i -lt 80 -and !$worker; $i++) {
            Start-Sleep -Milliseconds 250
            $worker = @(Get-Process blender -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.Id })
        }
        if ($worker) {
            Wait-Process -Id $worker.Id -ErrorAction SilentlyContinue
        }
        if (Test-Frame (Join-Path $FrameDir ('f{0:D4}.jpg' -f $end))) { break }
        Write-Trace "Render worker stopped before $end. Restarting from the last completed frame."
        if ($attempt -eq 7) { throw "Blender did not complete frames $start-$end after seven passes." }
    }
    Write-Trace "Completed through $end"
}
for ($f = $First; $f -le $Last; $f++) {
    if (!(Test-Frame (Join-Path $FrameDir ('f{0:D4}.jpg' -f $f)))) {
        throw "Episode render is missing frame $f"
    }
}
Write-Trace "Verified every rendered frame through $Last"

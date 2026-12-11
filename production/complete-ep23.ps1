param([switch]$Benchmark)
$ErrorActionPreference='Stop'
$Engine = Join-Path $PSScriptRoot 'blender'
$Scene = Join-Path $Engine 'ep23.blend'
$Report = Join-Path $Engine 'renders/EP23'
$Python = '/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$Log = Join-Path $Report 'render-service.log'
$Mutex = [System.Threading.Mutex]::new($false,'Local\KCCampusEP23AllDayCreator')
$Held = $false
function Write-Status([string]$Message) {
    "$(Get-Date -Format o) $Message" | Tee-Object -FilePath $Log -Append
}
function Test-Frame([int]$Frame) {
    $Path = Join-Path $Frames ('f{0:0000}.jpg' -f $Frame)
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    $Info = Get-Item -LiteralPath $Path
    if ($Info.Length -lt 20000 -or $Info.LastWriteTimeUtc -lt $Stamp) { return $false }
    $Stream = [IO.File]::OpenRead($Path)
    try {
        [void]$Stream.Seek(-2,[IO.SeekOrigin]::End)
        return $Stream.ReadByte() -eq 255 -and $Stream.ReadByte() -eq 217
    } finally { $Stream.Dispose() }
}

try {
    try { $Held = $Mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $Held=$true }
    if (!$Held) {throw 'The EP23 render is already running.'}
    $Audit = Get-Content -Raw -LiteralPath (Join-Path $Report 'continuity.json') | ConvertFrom-Json
    $Digest = (Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant()
    if (!$Audit.passed -or $Digest -ne $Audit.scene_sha256) { throw 'The current scene must pass its continuity audit.' }
    $Approved = (Get-Content -Raw -LiteralPath (Join-Path $Report 'picture-reviewed-sha256.txt')).Trim()
    if ($Approved -ne $Digest) { throw 'The current scene must pass its visual review.' }
    $Stamp = (Get-Item -LiteralPath $Scene).LastWriteTimeUtc
    $Frames = Join-Path $Engine ('frames_ep23_'+$Digest.Substring(0,12))
    $Total = [int]$Audit.frames
    $MaxFrame = if ($Benchmark) {8} else {$Total}
    Push-Location -LiteralPath $Engine
    try {
        for ($Start=1; $Start -le $MaxFrame; $Start+=90) {
            $Stop=[Math]::Min($Start+90,$MaxFrame+1)
            $Range=@($Start..($Stop-1))
            $Missing=@($Range | Where-Object { !(Test-Frame $_) })
            for ($Attempt=1; $Missing.Count -and $Attempt -le 3; $Attempt++) {
                if ((Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant() -ne $Digest) { throw 'Scene changed during render.' }
                Write-Status "OpenGL render $Start through $($Stop-1) of $Total, attempt $Attempt"
                & powershell.exe -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend ep23.blend -Script check_ep23.py -Args "frames $Start $Stop" -Backend opengl -TimeoutMin 45
                $Missing=@($Range | Where-Object { !(Test-Frame $_) })
            }
            if ($Missing.Count) { throw "Frame $($Missing[0]) did not finish." }
            Write-Status "Verified frame files through $($Stop-1) of $Total."
        }
    } finally { Pop-Location }
    if (!$Benchmark) {
        & $Python (Join-Path $PSScriptRoot 'finish-ep23.py')
        if ($LASTEXITCODE -ne 0) {throw 'EP23 encoding or verification failed.'}
        Write-Status 'Verified EP23 MP4 and production package on the PC.'
    }
} catch {
    Write-Status $_.Exception.Message
    throw
} finally {
    if ($Held) {$Mutex.ReleaseMutex()}
    $Mutex.Dispose()
}

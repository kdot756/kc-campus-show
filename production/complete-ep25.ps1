param(
    [ValidateSet('Audit','Cover','Benchmark','Render')]
    [string]$Stage = 'Render',
    [ValidateSet('opengl','vulkan')]
    [string]$Backend = 'opengl'
)

$ErrorActionPreference = 'Stop'
$Engine = Join-Path $PSScriptRoot 'blender'
$Report = Join-Path $Engine 'renders/EP25'
$Scene = Join-Path $Engine 'ep25.blend'
$VoicePython = '/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$Log = Join-Path $Report 'render-service.log'
$Mutex = [Threading.Mutex]::new($false,'LocalKCCampusEP25Blackwood')
$Held = $false

function Write-Status([string]$Message) {
    "$(Get-Date -Format o) $Message" | Tee-Object -FilePath $Log -Append
}

function Invoke-Blender([string]$Arguments, [int]$Timeout) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend ep25.blend -Script check_ep25.py -Args $Arguments -Backend $Backend -TimeoutMin $Timeout
    if ($LASTEXITCODE -ne 0) { throw "Blender timed out during $Arguments." }
}

function Test-Frame([int]$Frame) {
    $Path = Join-Path $Frames ('f{0:0000}.jpg' -f $Frame)
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    $File = Get-Item -LiteralPath $Path
    if ($File.Length -lt 3000) { return $false }
    $Stream = [IO.File]::OpenRead($Path)
    try {
        [void]$Stream.Seek(-2,[IO.SeekOrigin]::End)
        return $Stream.ReadByte() -eq 255 -and $Stream.ReadByte() -eq 217
    } finally { $Stream.Dispose() }
}

try {
    try { $Held = $Mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $Held=$true }
    if (!$Held) { throw 'Episode 25 already has a Blender worker.' }
    $Digest = (Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant()
    $Frames = Join-Path $Engine ('frames_ep25_'+$Digest.Substring(0,12))
    Push-Location -LiteralPath $Engine
    try {
        if ($Stage -eq 'Audit') {
            Invoke-Blender 'audit' 12
        }
        if ($Stage -in @('Audit','Render','Benchmark')) {
            $Audit = Get-Content -Raw -LiteralPath (Join-Path $Report 'continuity.json') | ConvertFrom-Json
            if (!$Audit.passed -or $Audit.scene_sha256 -ne $Digest) {
                throw 'The current scene needs a passing continuity audit.'
            }
        }
        if ($Stage -eq 'Cover') {
            Invoke-Blender 'cover' 8
            & $VoicePython (Join-Path $PSScriptRoot 'finish-ep25.py') covers
            if ($LASTEXITCODE -ne 0) { throw 'Cover composition failed.' }
        }
        if ($Stage -in @('Render','Benchmark')) {
            $Begin = if ($Stage -eq 'Benchmark' -and $Backend -eq 'vulkan') { 13 } else { 1 }
            $Count = if ($Stage -eq 'Benchmark') { $Begin+11 } else { [int]$Audit.picture_frames }
            for ($First=$Begin; $First -le $Count; $First+=120) {
                $Last = [Math]::Min($First+119,$Count)
                $Missing = @($First..$Last | Where-Object { !(Test-Frame $_) })
                for ($Attempt=1; $Attempt -le 3 -and $Missing.Count; $Attempt++) {
                    if ((Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant() -ne $Digest) {
                        throw 'The Blender file changed during frame rendering.'
                    }
                    Write-Status "$Backend rendering $First through $Last of $Count, attempt $Attempt"
                    Invoke-Blender "frames $First $($Last+1)" 30
                    $Missing = @($First..$Last | Where-Object { !(Test-Frame $_) })
                }
                if ($Missing.Count) { throw "Blender stopped at missing frame $($Missing[0])." }
                Write-Status "Verified rendered frames through $Last of $Count."
            }
        }
    } finally { Pop-Location }
    if ($Stage -eq 'Render') {
        & $VoicePython (Join-Path $PSScriptRoot 'finish-ep25.py') assemble
        if ($LASTEXITCODE -ne 0) { throw 'Encoding or master verification failed.' }
        Write-Status 'Verified the Episode 25 upload master.'
    }
} catch {
    Write-Status $_.Exception.Message
    throw
} finally {
    if ($Held) { $Mutex.ReleaseMutex() }
    $Mutex.Dispose()
}

param(
    [ValidateSet('Audit','Cover','Benchmark','Render')]
    [string]$Stage = 'Render',
    [ValidateSet('opengl','vulkan')]
    [string]$Backend = 'opengl',
    [switch]$FightFirst
)

$ErrorActionPreference = 'Stop'
$Engine = Join-Path $PSScriptRoot 'blender'
$Report = Join-Path $Engine 'renders/EP26'
$Scene = Join-Path $Engine 'ep26.blend'
$VoicePython = '/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$Log = Join-Path $Report 'render-service.log'
$Mutex = [Threading.Mutex]::new($false,'LocalKCCampusEP26Library')
$Held = $false

function Write-Status([string]$Message) {
    $Line = "$(Get-Date -Format o) $Message"
    [IO.File]::AppendAllText($Log,$Line+[Environment]::NewLine,[Text.UTF8Encoding]::new($false))
    Write-Output $Line
}

function Invoke-Blender([string]$Arguments, [int]$Timeout, [string]$Check = 'check_ep26.py') {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend ep26.blend -Script $Check -Args $Arguments -Backend $Backend -TimeoutMin $Timeout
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
    if (!$Held) { throw 'Episode 26 already has a Blender worker.' }
    $Digest = (Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant()
    $Frames = Join-Path $Engine ('frames_ep26_'+$Digest.Substring(0,12))
    Push-Location -LiteralPath $Engine
    try {
        if ($Stage -eq 'Audit') {
            Invoke-Blender 'audit' 15 'validate_ep26.py'
        }
        if ($Stage -in @('Audit','Render','Benchmark')) {
            $Audit = Get-Content -Raw -LiteralPath (Join-Path $Report 'continuity.json') | ConvertFrom-Json
            if (!$Audit.passed -or $Audit.scene_sha256 -ne $Digest) {
                throw 'The current scene needs a passing continuity audit.'
            }
            if ($Audit.picture_source_sha256) {
                $Frames=Join-Path $Engine ('frames_ep26_'+$Audit.picture_source_sha256.Substring(0,12))
            }
            $Contacts = Get-Content -Raw -LiteralPath (Join-Path $Report 'body-contacts.json') | ConvertFrom-Json
            if (!$Contacts.passed -or $Contacts.scene_sha256 -ne $Digest -or $Contacts.sampling_step -ne 1) {
                throw 'The current scene needs a passing complete body and prop collision review.'
            }
        }
        if ($Stage -eq 'Cover') {
            Invoke-Blender 'cover' 8
            & $VoicePython (Join-Path $PSScriptRoot 'finish-ep26.py') covers
            if ($LASTEXITCODE -ne 0) { throw 'Cover composition failed.' }
        }
        if ($Stage -in @('Render','Benchmark')) {
            $Begin = if ($Stage -eq 'Benchmark' -and $Backend -eq 'vulkan') { 13 } else { 1 }
            $Count = if ($Stage -eq 'Benchmark') { $Begin+11 } else { [int]$Audit.picture_frames }
            $Starts = @(); for ($First=$Begin; $First -le $Count; $First+=40) { $Starts += $First }
            if ($FightFirst -and $Stage -eq 'Render') {
                $Plan = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '../Audio/EP26/timeline.json') | ConvertFrom-Json
                $Priority = @($Starts | Where-Object { $_ -lt $Plan.beats.wayne_back -and $_+40 -gt $Plan.beats.fight })
                $Starts = $Priority + @($Starts | Where-Object { $_ -notin $Priority })
            }
            foreach ($First in $Starts) {
                $Last = [Math]::Min($First+39,$Count)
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
                Write-Status "Verified rendered range $First-$Last of $Count."
            }
        }
    } finally { Pop-Location }
    if ($Stage -eq 'Render') {
        & $VoicePython (Join-Path $PSScriptRoot 'finish-ep26.py') assemble
        if ($LASTEXITCODE -ne 0) { throw 'Encoding or master verification failed.' }
        Write-Status 'Verified the Episode 26 upload master.'
    }
} catch {
    Write-Status $_.Exception.Message
    throw
} finally {
    if ($Held) { $Mutex.ReleaseMutex() }
    $Mutex.Dispose()
}

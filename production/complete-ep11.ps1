param([ValidateSet("Validate", "Render")][string]$Stage = "Render")

$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$blender = Join-Path $PSScriptRoot "blender"
$reports = Join-Path $blender "renders/EP11"
$frames = Join-Path $blender "frames_ep11"
$audio = Join-Path $project "Audio/EP11"
$video = Join-Path $project "Videos/EP11"
$voicePython = "/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$plan = Get-Content -LiteralPath (Join-Path $audio "timeline.json") -Raw | ConvertFrom-Json
$frameCount = [int][math]::Round($plan.duration * $plan.fps)
$sourceTime = (Get-Item -LiteralPath (Join-Path $blender "ep11.blend")).LastWriteTimeUtc

function Invoke-EpisodeBlender {
    param([string]$Script, [string]$Options = "", [int]$Timeout = 23)
    $blenderArgs = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "run-blender.ps1", "-Blend", "ep11.blend",
                     "-Script", $Script, "-TimeoutMin", $Timeout)
    if ($Options) { $blenderArgs += @("-Args", $Options) }
    Push-Location -LiteralPath $blender
    try {
        & powershell @blenderArgs
        if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE for $Script $Options." }
    } finally { Pop-Location }
}

function Write-Status {
    param([string]$Message)
    "$(Get-Date -Format HH:mm:ss) $Message" | Tee-Object -FilePath (Join-Path $reports "supervisor.log") -Append
}

function Assert-Animation {
    $paths = @("clearance.txt", "shots.txt", "motion-check.txt") | ForEach-Object { Join-Path $reports $_ }
    foreach ($path in $paths) {
        if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $sourceTime) { throw "$path needs a current check." }
    }
    $clearance, $shots, $moves = $paths | ForEach-Object { Get-Content -LiteralPath $_ -Raw }
    if ($clearance -notmatch '(?m)^0 frames exceeded four visible characters\.' -or
        $clearance -notmatch '(?m)^0 intersecting mesh pairs\. Sample step 1\.' -or
        $shots -notmatch '(?m)^0 shots with framing issues\.' -or
        $moves -notmatch '(?m)^0 motion continuity issues\.') { throw "Review Episode 11's animation reports." }
}

if ($Stage -eq "Validate") {
    Invoke-EpisodeBlender "check_ep06.py" "1"
    Invoke-EpisodeBlender "ep11_motion_check.py"
    Assert-Animation
    Write-Status "Episode 11 passed the frame-by-frame animation checks"
    exit 0
}

function Test-Frame {
    param([int]$Number)
    $path = Join-Path $frames ("f{0:0000}.jpg" -f $Number)
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { return $false }
    $item = Get-Item -LiteralPath $path
    if ($item.LastWriteTimeUtc -lt $sourceTime) {
        Remove-Item -LiteralPath $path
        return $false
    }
    if ($item.Length -lt 1000) { return $false }
    $stream = [System.IO.File]::OpenRead($path)
    try {
        [void]$stream.Seek(-2, [System.IO.SeekOrigin]::End)
        return $stream.ReadByte() -eq 255 -and $stream.ReadByte() -eq 217
    } finally { $stream.Dispose() }
}

Assert-Animation
New-Item -ItemType Directory -Path $frames -Force | Out-Null
for ($first = 1; $first -le $frameCount; $first += 240) {
    $last = [math]::Min($first + 239, $frameCount)
    for ($attempt = 1; $attempt -le 4; $attempt++) {
        $pending = @($first..$last | Where-Object { !(Test-Frame $_) })
        if (!$pending.Count) { break }
        Write-Status "Rendering $($pending[0]) through $last"
        try { Invoke-EpisodeBlender "render_ep06.py" "frames $($pending[0]) $last" }
        catch { Write-Status $_.Exception.Message }
    }
    $missing = $first..$last | Where-Object { !(Test-Frame $_) } | Select-Object -First 1
    if ($missing) { throw "Frame $missing remains incomplete." }
    Write-Status "Verified $last of $frameCount frames"
}

if (!(Test-Path -LiteralPath (Join-Path $video "cover/Short-cover.png") -PathType Leaf)) {
    Invoke-EpisodeBlender "render_ep06.py" "cover"
    & $voicePython (Join-Path $PSScriptRoot "cover-ep11.py")
    if ($LASTEXITCODE -ne 0) { throw "Episode 11 cover assembly failed." }
}
Write-Status "Encoding the Episode 11 upload master"
& $voicePython (Join-Path $PSScriptRoot "assemble-ep05.py") --episode EP11 --frames $frames --upload-only
if ($LASTEXITCODE -ne 0) { throw "Episode 11 assembly failed." }
Copy-Item -LiteralPath (Join-Path $audio "captions.srt") -Destination (Join-Path $video "EP11-captions.srt") -Force
Invoke-EpisodeBlender "render_ep06.py" "package"
$packed = Join-Path $video "Rizz Bootcamp.blend"
if (!(Test-Path -LiteralPath $packed -PathType Leaf) -or (Get-Item -LiteralPath $packed).LastWriteTimeUtc -lt $sourceTime) {
    throw "The editable Blender project is missing."
}
Write-Status "Episode 11 finished and packaged"

param([ValidateSet("Validate", "Render")][string]$Stage = "Render")

$ErrorActionPreference = "Stop"
$blender = Join-Path $PSScriptRoot "blender"
$project = Split-Path -Parent $PSScriptRoot
$reports = Join-Path $blender "renders/EP10"
$source = Join-Path $blender "ep10.blend"
$audio = Join-Path $project "Audio/EP10"
$video = Join-Path $project "Videos/EP10"
$frames = Join-Path $blender "frames_ep10"
$voicePython = "/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$plan = Get-Content -LiteralPath (Join-Path $audio "timeline.json") -Raw | ConvertFrom-Json
$count = [int][math]::Round($plan.duration * $plan.fps)
$sourceTime = (Get-Item -LiteralPath $source).LastWriteTimeUtc

function Blender {
    param([string]$Script, [string]$Options = "", [int]$Timeout = 22)
    $blenderArgs = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "run-blender.ps1",
                     "-Blend", "ep10.blend", "-Script", $Script, "-TimeoutMin", $Timeout)
    if ($Options) { $blenderArgs += @("-Args", $Options) }
    Push-Location -LiteralPath $blender
    try {
        & powershell @blenderArgs
        if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE while running $Script $Options." }
    } finally {
        Pop-Location
    }
}

function Status {
    param([string]$Message)
    "$(Get-Date -Format HH:mm:ss) $Message" | Tee-Object -FilePath (Join-Path $reports "supervisor.log") -Append
}

function Assert-Validated {
    $paths = @("clearance.txt", "shots.txt", "motion-check.txt") | ForEach-Object { Join-Path $reports $_ }
    foreach ($path in $paths) {
        if ((Get-Item -LiteralPath $path).LastWriteTimeUtc -lt $sourceTime) {
            throw "$path was written before the current Blender project."
        }
    }
    $clearance, $shots, $motion = $paths | ForEach-Object { Get-Content -LiteralPath $_ -Raw }
    if ($clearance -notmatch '(?m)^0 frames exceeded five visible characters\.' -or
        $clearance -notmatch '(?m)^0 intersecting mesh pairs\. Sample step 1\.' -or
        $shots -notmatch '(?m)^0 shots with framing issues\.' -or
        $motion -notmatch '(?m)^0 motion continuity issues\.') {
        throw "Review the Episode 10 framing, clearance and motion reports."
    }
}

if ($Stage -eq "Validate") {
    Blender "check_ep06.py" "1"
    Blender "ep10_motion_check.py"
    Assert-Validated
    Status "Episode 10 passed frame-by-frame clearance and motion checks"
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
    $file = [System.IO.File]::OpenRead($path)
    try {
        [void]$file.Seek(-2, [System.IO.SeekOrigin]::End)
        return $file.ReadByte() -eq 255 -and $file.ReadByte() -eq 217
    } finally {
        $file.Dispose()
    }
}

Assert-Validated
New-Item -ItemType Directory -Path $frames -Force | Out-Null
for ($first = 1; $first -le $count; $first += 220) {
    $last = [math]::Min($first + 219, $count)
    for ($attempt = 1; $attempt -le 4; $attempt++) {
        $open = @($first..$last | Where-Object { !(Test-Frame $_) })
        if ($open.Count -eq 0) { break }
        Status "Rendering $($open[0]) through $last"
        try {
            Blender "render_ep06.py" "frames $($open[0]) $last"
        } catch {
            Status $_.Exception.Message
        }
    }
    $missing = $first..$last | Where-Object { !(Test-Frame $_) } | Select-Object -First 1
    if ($missing) { throw "Frame $missing remains incomplete after four attempts." }
    Status "Verified $last of $count frames"
}

if (!(Test-Path -LiteralPath (Join-Path $video "cover/Short-cover.png") -PathType Leaf)) {
    Blender "render_ep06.py" "cover"
    & $voicePython (Join-Path $PSScriptRoot "cover-ep10.py")
    if ($LASTEXITCODE -ne 0) { throw "Episode 10 cover assembly failed." }
}
Status "Encoding the upload master and phone preview"
& $voicePython (Join-Path $PSScriptRoot "assemble-ep05.py") --episode EP10 --frames $frames
if ($LASTEXITCODE -ne 0) { throw "Episode 10 assembly failed." }
Copy-Item -LiteralPath (Join-Path $audio "captions.srt") -Destination (Join-Path $video "EP10-captions.srt") -Force
Blender "render_ep06.py" "package"
$packed = Join-Path $video "The Confidence Chip.blend"
if (!(Test-Path -LiteralPath $packed -PathType Leaf) -or (Get-Item -LiteralPath $packed).LastWriteTimeUtc -lt $sourceTime) {
    throw "The editable Blender project was not written."
}
Status "Episode 10 encoded and packaged"

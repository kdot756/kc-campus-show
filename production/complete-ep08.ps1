param(
    [ValidateSet("Check", "Render")][string]$Stage = "Render"
)
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$blender = Join-Path $PSScriptRoot "blender"
$audio = Join-Path $project "Audio/EP08"
$video = Join-Path $project "Videos/EP08"
$report = Join-Path $blender "renders/EP08"
$frames = Join-Path $blender "frames_ep08"
$voicePython = "/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$plan = Get-Content -LiteralPath (Join-Path $audio "timeline.json") -Raw | ConvertFrom-Json
$frameCount = [int][math]::Round($plan.duration * $plan.fps)

function Run-Blender {
    param([string]$File, [string]$Options = "", [int]$TimeoutMin = 16, [switch]$Build)
    $parameters = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "run-blender.ps1",
                    "-Script", $File, "-TimeoutMin", $TimeoutMin)
    if (!$Build) { $parameters += @("-Blend", "ep08.blend") }
    if ($Options) { $parameters += @("-Args", $Options) }
    Push-Location -LiteralPath $blender
    try {
        & powershell @parameters
        if ($LASTEXITCODE -ne 0) { throw "Blender returned $LASTEXITCODE for $File $Options" }
    } finally {
        Pop-Location
    }
}

if ($Stage -eq "Check") {
    Run-Blender -File "ep08.py" -Build
    $build = Get-Content -LiteralPath (Join-Path $report "build.log") -Raw
    if ($build.Trim() -ne "OK, $frameCount frames") { throw $build }
    Run-Blender -File "check_ep06.py" -Options "1"
    $clearance = Get-Content -LiteralPath (Join-Path $report "clearance.txt") -Raw
    $shots = Get-Content -LiteralPath (Join-Path $report "shots.txt") -Raw
    Write-Output $clearance
    Write-Output $shots
    if ($clearance -notmatch "0 frames exceeded five visible characters\." -or
        $clearance -notmatch "(?m)^0 intersecting mesh pairs\." -or
        $shots -notmatch "(?m)^0 shots with framing issues\.") {
        throw "Review the reported intersections and camera framing before rendering."
    }
    Run-Blender -File "render_ep06.py" -Options "cover"
    & $voicePython (Join-Path $PSScriptRoot "cover-ep08.py")
    if ($LASTEXITCODE -ne 0) { throw "Cover compositing failed." }
    return
}

function Write-Status {
    param([string]$Message)
    $line = "$(Get-Date -Format HH:mm:ss) $Message"
    $line | Add-Content -LiteralPath (Join-Path $report "supervisor.log")
    Write-Output $line
}

function Test-Jpeg {
    param([string]$Path)
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    $file = [System.IO.File]::OpenRead($Path)
    try {
        if ($file.Length -lt 1000) { return $false }
        [void]$file.Seek(-2, [System.IO.SeekOrigin]::End)
        return $file.ReadByte() -eq 255 -and $file.ReadByte() -eq 217
    } finally {
        $file.Dispose()
    }
}

if (!(Test-Path -LiteralPath (Join-Path $video "cover/Short-cover.png"))) {
    throw "The cover must be rendered before assembly."
}
New-Item -ItemType Directory -Path $frames -Force | Out-Null
for ($first = 1; $first -le $frameCount; $first += 280) {
    $last = [math]::Min($first + 279, $frameCount)
    $done = $false
    for ($attempt = 1; $attempt -le 3 -and !$done; $attempt++) {
        $missing = $first..$last | Where-Object {
            !(Test-Jpeg -Path (Join-Path $frames ("f{0:0000}.jpg" -f $_)))
        } | Select-Object -First 1
        if (!$missing) { $done = $true; break }
        Write-Status "Rendering $missing through $last (attempt $attempt of 3)"
        try {
            Run-Blender -File "render_ep06.py" -Options "frames $missing $last"
        } catch {
            Write-Status $_.Exception.Message
        }
        $missing = $missing..$last | Where-Object {
            !(Test-Jpeg -Path (Join-Path $frames ("f{0:0000}.jpg" -f $_)))
        } | Select-Object -First 1
        $done = !$missing
    }
    if (!$done) { throw "Frame $missing could not be rendered after three attempts." }
    Write-Status "Verified $last of $frameCount frames"
}

Write-Status "Assembling the upload master and phone preview"
& $voicePython (Join-Path $PSScriptRoot "assemble-ep05.py") --episode EP08
if ($LASTEXITCODE -ne 0) { throw "Episode 8 assembly failed." }
Copy-Item -LiteralPath (Join-Path $audio "captions.srt") -Destination (Join-Path $video "EP08-captions.srt") -Force
Run-Blender -File "render_ep06.py" -Options "package"
$package = Join-Path $video "The Cursed Dorm Group Chat.blend"
if (!(Test-Path -LiteralPath $package -PathType Leaf)) { throw "The editable Blender package was not written." }
Write-Status "Episode 8 encoded and packaged"

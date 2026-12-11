param([ValidateSet("Validate", "Render")][string]$Stage = "Render")

$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$blender = Join-Path $PSScriptRoot "blender"
$audio = Join-Path $project "Audio/EP09"
$video = Join-Path $project "Videos/EP09"
$report = Join-Path $blender "renders/EP09"
$frames = Join-Path $blender "frames_ep09_revised"
$stagedVideo = Join-Path $report "revised-output"
$voicePython = "/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$plan = Get-Content -LiteralPath (Join-Path $audio "timeline.json") -Raw | ConvertFrom-Json
$frameCount = [int][math]::Round($plan.duration * $plan.fps)

function Run-Blender {
    param([string]$Script, [string]$Options, [int]$TimeoutMin = 18)
    $parameters = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "run-blender.ps1",
                    "-Blend", "ep09_revised.blend", "-Script", $Script, "-TimeoutMin", $TimeoutMin)
    if ($Options) { $parameters += @("-Args", $Options) }
    Push-Location -LiteralPath $blender
    try {
        & powershell @parameters
        if ($LASTEXITCODE -ne 0) { throw "Blender returned $LASTEXITCODE for $Script $Options." }
    } finally {
        Pop-Location
    }
}

function Write-Status {
    param([string]$Message)
    $line = "$(Get-Date -Format HH:mm:ss) $Message"
    $line | Add-Content -LiteralPath (Join-Path $report "supervisor-revised.log")
    Write-Output $line
}

function Assert-Clearance {
    $clearance = Get-Content -LiteralPath (Join-Path $report "clearance.txt") -Raw
    $shots = Get-Content -LiteralPath (Join-Path $report "shots.txt") -Raw
    $motion = Get-Content -LiteralPath (Join-Path $report "motion-check.txt") -Raw
    if ($clearance -notmatch '(?m)^0 frames exceeded five visible characters\.' -or
        $clearance -notmatch '(?m)^0 intersecting mesh pairs\. Sample step 1\.' -or
        $shots -notmatch '(?m)^0 shots with framing issues\.' -or
        $motion -notmatch '(?m)^0 motion continuity issues\.') {
        throw "Review the Episode 9 motion, framing and clearance reports."
    }
}

if ($Stage -eq "Validate") {
    Run-Blender -Script "check_ep06.py" -Options "1"
    Run-Blender -Script "ep09_motion_check.py"
    Assert-Clearance
    Write-Status "Revised choreography passed full motion and clearance checks"
    return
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

Assert-Clearance
if (!(Test-Path -LiteralPath (Join-Path $video "cover/Short-cover.png"))) {
    throw "The cover must be rendered before assembly."
}
New-Item -ItemType Directory -Path $frames -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $stagedVideo "cover") -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $video "cover/Short-cover.png") -Destination (Join-Path $stagedVideo "cover/Short-cover.png") -Force
for ($first = 1; $first -le $frameCount; $first += 250) {
    $last = [math]::Min($first + 249, $frameCount)
    $pending = $first
    for ($attempt = 1; $attempt -le 4; $attempt++) {
        $pending = $pending..$last | Where-Object {
            !(Test-Jpeg -Path (Join-Path $frames ("f{0:0000}.jpg" -f $_)))
        } | Select-Object -First 1
        if (!$pending) { break }
        Write-Status "Rendering $pending through $last (attempt $attempt of 4)"
        try {
            Run-Blender -Script "render_ep06.py" -Options "frames $pending $last"
        } catch {
            Write-Status $_.Exception.Message
        }
    }
    $missing = $first..$last | Where-Object {
        !(Test-Jpeg -Path (Join-Path $frames ("f{0:0000}.jpg" -f $_)))
    } | Select-Object -First 1
    if ($missing) { throw "Frame $missing could not be rendered after four attempts." }
    Write-Status "Verified $last of $frameCount frames"
}

Write-Status "Assembling the upload master and phone preview"
& $voicePython (Join-Path $PSScriptRoot "assemble-ep05.py") $stagedVideo --episode EP09 --frames $frames
if ($LASTEXITCODE -ne 0) { throw "Episode 9 assembly failed." }
Copy-Item -LiteralPath (Join-Path $audio "captions.srt") -Destination (Join-Path $stagedVideo "EP09-captions.srt") -Force
Run-Blender -Script "render_ep06.py" -Options "package"
if (!(Test-Path -LiteralPath (Join-Path $stagedVideo "The Off-Campus Energy Drink.blend") -PathType Leaf)) {
    throw "The editable Blender project was not written."
}
Write-Status "Episode 9 encoded and packaged"

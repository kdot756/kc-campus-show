param([ValidateSet("Validate","Render")][string]$Stage="Render",
      [ValidateSet("EP12","EP13","EP14","EP15","EP16","EP17","EP21")][string]$Episode="EP12")

$ErrorActionPreference="Stop"
$root=Split-Path -Parent $PSScriptRoot
$blender=Join-Path $PSScriptRoot "blender"
$lower=$Episode.ToLowerInvariant()
$episodeTitle=@{EP12="The Snow Day"; EP13="The Sub-Level Laundry Portal"; EP14="The 3 AM Dining Hall Cook-Off"; EP15="The 900Hz Rizz Chip"; EP16="The Ultrasonic Home Run Bat"; EP17="The Shadow League Controller"; EP21="The Midterm All-Nighter"}[$Episode]
$expectedLines=@{EP12=19; EP13=19; EP14=16; EP15=18; EP16=17; EP17=17; EP21=19}[$Episode]
$reports=Join-Path $blender "renders/$Episode"
$frames=Join-Path $blender "frames_$lower"
$audio=Join-Path $root "Audio/$Episode"
$video=Join-Path $root "Videos/$Episode"
$voicePython="/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$plan=Get-Content -LiteralPath (Join-Path $audio "timeline.json") -Raw | ConvertFrom-Json
$frameCount=[int]$plan.end-1
$blend=Get-Item -LiteralPath (Join-Path $blender "$lower.blend")

function Invoke-EpisodeBlender {
    param([string]$Script,[string]$Options,[int]$Timeout=24)
    Push-Location -LiteralPath $blender
    try {
        if ($Episode -eq "EP21") {
            & powershell -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend "$lower.blend" -Script $Script -Args $Options -TimeoutMin $Timeout -Backend vulkan
        } else {
            & powershell -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend "$lower.blend" -Script $Script -Args $Options -TimeoutMin $Timeout
        }
        if ($LASTEXITCODE -ne 0) { throw "Blender exited with code $LASTEXITCODE for $Script $Options." }
    } finally { Pop-Location }
}

function Write-Status([string]$Message) {
    "$(Get-Date -Format HH:mm:ss) $Message" | Tee-Object -FilePath (Join-Path $reports "supervisor.log") -Append
}

function Assert-Continuity {
    $report=Get-Item -LiteralPath (Join-Path $reports "continuity.json")
    if ($report.LastWriteTimeUtc -lt $blend.LastWriteTimeUtc) { throw "$Episode needs a current animation audit." }
    $audit=Get-Content -LiteralPath $report.FullName -Raw | ConvertFrom-Json
    if ($Episode -eq "EP21") {
        if (!$audit.passed -or $audit.frames -ne $frameCount -or $audit.audiocuts -ne $expectedLines -or
            $audit.peak_cast_with_sentinel -gt 5 -or $audit.mir_doorway_frames -le 4 -or
            $audit.sound_strips -ne ($expectedLines + 1) -or $audit.packed_textures -lt 1) {
            throw "Review EP21 frame coverage, contacts, and doorway clearance in continuity.json."
        }
        $sceneHash=(Get-FileHash -LiteralPath $blend.FullName -Algorithm SHA256).Hash
        if ($audit.blend_sha256 -ne $sceneHash) { throw "The EP21 continuity report belongs to an older scene." }
        return
    }
    if ($audit.sample_step -ne 1 -or $audit.line_cuts -ne $expectedLines -or $audit.program_frames -ne $frameCount) {
        throw "The whole-cut timing and cast audit is incomplete."
    }
    $castMax=[int](($audit.visible_rigs.PSObject.Properties.Name | ForEach-Object {[int]$_} | Measure-Object -Maximum).Maximum)
    if ($castMax -gt 5 -or $audit.intersections.Count -gt 0) {
        throw "Review the cast clearance in continuity.json."
    }
    if ($Episode -eq "EP12") {
        $lastExit=$audit.chloe_exit[-1]
        if ($lastExit[1] -le 1 -or @($audit.door_crossing | Where-Object opening -LT 90).Count -gt 0) {
            throw "The exit or open-door check did not pass."
        }
    } elseif ($Episode -eq "EP13") {
        $lastExit=$audit.maya_exit[-1]
        if ($lastExit[1] -le 1 -or $audit.washer_door_open_at_lift -lt 100 -or
            $audit.wrench_hand_gap -gt .09 -or $audit.wrench_valve_gap -gt .02) {
            throw "Review the exit, washer door, and wrench contact in continuity.json."
        }
    } elseif ($Episode -in @("EP14","EP15","EP16","EP17")) {
        $sceneHash=(Get-FileHash -LiteralPath $blend.FullName -Algorithm SHA256).Hash
        if ($audit.source_sha256 -ne $sceneHash) { throw "The $Episode continuity report was made from a different scene revision." }
        if (!$audit.contact_pass -or !$audit.exit_pass -or $audit.packed_sounds -ne ($expectedLines + 1)) {
            throw "Review the episode contacts, exits and packed audio in continuity.json."
        }
    }
}

if ($Stage -eq "Validate") {
    Invoke-EpisodeBlender "check_$lower.py" "1"
    Assert-Continuity
    Write-Status "Verified $expectedLines sound-strip cuts, cast clearance, and the action contacts"
    exit
}

Assert-Continuity
New-Item -ItemType Directory -Path $frames -Force | Out-Null

function Test-Frame([int]$Number) {
    $path=Join-Path $frames ("f{0:0000}.jpg" -f $Number)
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { return $false }
    $item=Get-Item -LiteralPath $path
    if ($item.LastWriteTimeUtc -lt $blend.LastWriteTimeUtc) {
        Remove-Item -LiteralPath $item.FullName
        return $false
    }
    if ($item.Length -lt 1000) { return $false }
    $stream=[System.IO.File]::OpenRead($path)
    try {
        [void]$stream.Seek(-2,[System.IO.SeekOrigin]::End)
        return $stream.ReadByte() -eq 255 -and $stream.ReadByte() -eq 217
    } finally { $stream.Dispose() }
}

$batchSize = if ($Episode -eq "EP21") { 100 } else { 180 }
for ($first=1;$first -le $frameCount;$first+=$batchSize) {
    $last=[math]::Min($first+$batchSize-1,$frameCount)
    for ($attempt=1;$attempt -le 4;$attempt++) {
        $pending=@($first..$last | Where-Object { !(Test-Frame $_) })
        if (!$pending.Count) { break }
        Write-Status "Rendering $($pending[0]) through $last"
        try { Invoke-EpisodeBlender "render_ep06.py" "frames $($pending[0]) $last" }
        catch { Write-Status $_.Exception.Message }
    }
    $missing=$first..$last | Where-Object { !(Test-Frame $_) } | Select-Object -First 1
    if ($missing) { throw "Frame $missing remains incomplete." }
    Write-Status "Verified $last of $frameCount frames"
}

$cover=Join-Path $video "cover/Short-cover.png"
if (!(Test-Path -LiteralPath $cover -PathType Leaf) -or (Get-Item -LiteralPath $cover).LastWriteTimeUtc -lt $blend.LastWriteTimeUtc) {
    Invoke-EpisodeBlender "render_ep06.py" "cover"
    & $voicePython (Join-Path $PSScriptRoot "cover-$lower.py")
    if ($LASTEXITCODE -ne 0) { throw "$episodeTitle cover assembly failed." }
}
if ($Episode -eq "EP21") {
    Assert-Continuity
    & $voicePython (Join-Path $PSScriptRoot "verify-ep21.py") --frames-only
    if ($LASTEXITCODE -ne 0) { throw "EP21 source frame and caption validation failed." }
}
Write-Status "Encoding the upload master"
& $voicePython (Join-Path $PSScriptRoot "assemble-ep05.py") --episode $Episode --frames $frames --upload-only
if ($LASTEXITCODE -ne 0) { throw "$Episode assembly failed." }
Copy-Item -LiteralPath (Join-Path $audio "captions.srt") -Destination (Join-Path $video "$Episode-captions.srt") -Force
Copy-Item -LiteralPath $blend.FullName -Destination (Join-Path $video "$episodeTitle.blend") -Force
if ($Episode -eq "EP21") {
    & $voicePython (Join-Path $PSScriptRoot "verify-ep21.py")
    if ($LASTEXITCODE -ne 0) { throw "EP21 final delivery validation failed." }
}
Write-Status "$episodeTitle is rendered and packaged"

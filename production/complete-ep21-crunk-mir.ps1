param([ValidateSet("Validate","Render")][string]$Stage="Render")
$ErrorActionPreference="Stop"
$p=Split-Path -Parent $PSScriptRoot
$b=Join-Path $PSScriptRoot "blender"
$report=Join-Path $b "renders/EP21/CrunkMir"
$frames=Join-Path $b "frames_ep21_crunk_mir"
$blend=Join-Path $b "ep21_crunk_mir.blend"
$video=Join-Path $p "Videos/EP21/Crunk Mir"
$python="/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$timeline=Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $p "Audio/EP21/CrunkMir/timeline.json") | ConvertFrom-Json
$expected=[int]$timeline.end-1

function Report([string]$message) {
    "$(Get-Date -Format o) $message" | Tee-Object -FilePath (Join-Path $report "supervisor.log") -Append
}

function RunBlender([string]$script,[string]$arguments,[int]$timeout=24) {
    Push-Location -LiteralPath $b
    try {
        [Environment]::CurrentDirectory=$b
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $b "run-blender.ps1") -Blend "ep21_crunk_mir.blend" -Script $script -Args $arguments -TimeoutMin $timeout -Backend vulkan
        if ($LASTEXITCODE -ne 0) { throw "Blender failed for $script $arguments" }
    } finally {
        Pop-Location
    }
}

function ValidateScene {
    $audit=Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $report "continuity.json") | ConvertFrom-Json
    $hash=(Get-FileHash -LiteralPath $blend).Hash
    if (!$audit.passed -or $audit.scene_sha256 -ne $hash -or $audit.frames -ne $expected -or
        $audit.sound_strips -ne 17 -or $audit.peak_visible_cast -gt 5 -or $expected+8 -gt 5100) {
        throw "The current Crunk Mir scene did not pass its frame, dialogue, cast, or runtime audit."
    }
}

if ($Stage -eq "Validate") {
    RunBlender "run_logged.py" "check_ep21_crunk_mir.py renders/EP21/CrunkMir/run-audit.log" 9
    ValidateScene
    Report "Validated the scene and its sixteen aligned dialogue lines."
    exit 0
}

ValidateScene
$stamp=(Get-Item -LiteralPath $blend).LastWriteTimeUtc
New-Item -ItemType Directory -Path $frames -Force | Out-Null
function TestFrame([int]$index) {
    $path=Join-Path $frames ("f{0:0000}.jpg" -f $index)
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { return $false }
    $item=Get-Item -LiteralPath $path
    if ($item.LastWriteTimeUtc -lt $stamp) {
        throw "A prior Crunk Mir scene wrote $path. Move those frames to an archive before this render."
    }
    if ($item.Length -lt 1000) { return $false }
    $stream=[IO.File]::OpenRead($path)
    try {
        [void]$stream.Seek(-2,[IO.SeekOrigin]::End)
        return $stream.ReadByte() -eq 255 -and $stream.ReadByte() -eq 217
    } finally {
        $stream.Dispose()
    }
}

for ($first=1;$first -le $expected;$first+=100) {
    $last=[math]::Min($first+99,$expected)
    for ($attempt=1;$attempt -le 4;$attempt++) {
        $remaining=@($first..$last | Where-Object { !(TestFrame $_) })
        if (!$remaining.Count) { break }
        Report "Rendering $($remaining[0]) to $last at 1080 x 1920."
        try { RunBlender "render_ep21_crunk_mir.py" "frames $($remaining[0]) $last" }
        catch { Report $_.Exception.Message }
    }
    $missing=$first..$last | Where-Object { !(TestFrame $_) } | Select-Object -First 1
    if ($missing) { throw "Frame $missing has not finished." }
    Report "Verified $last of $expected frames."
}
ValidateScene
$rawA=Join-Path $video "cover/raw-A.png"
$rawB=Join-Path $video "cover/raw-B.png"
if (!(Test-Path -LiteralPath $rawA) -or !(Test-Path -LiteralPath $rawB) -or
    (Get-Item -LiteralPath $rawA).LastWriteTimeUtc -lt $stamp -or
    (Get-Item -LiteralPath $rawB).LastWriteTimeUtc -lt $stamp) {
    RunBlender "render_ep21_crunk_mir.py" "cover" 12
}
Report "Encoding the full-size captioned master and verifying the eight-frame cover tail."
& $python (Join-Path $PSScriptRoot "finish-ep21-crunk-mir.py")
if ($LASTEXITCODE -ne 0) { throw "Final Crunk Mir verification or assembly failed." }
Report "EP21 Crunk Mir is rendered, verified and packaged."

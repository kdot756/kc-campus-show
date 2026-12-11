
# Resume the approved EP14 scene through the upload encode and file checks.
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$reports = Join-Path $PSScriptRoot "blender/renders/EP14"
$voicePython = "/opt/kc/Youtube/_voice-lab/.venv/bin/python"
$state = Join-Path $reports "delivery-state.json"
$utf8 = [Text.UTF8Encoding]::new($false)

function Save-State([string]$Stage, [string]$Detail) {
    $data = [ordered]@{
        stage = $Stage
        detail = $Detail
        startedAt = $started
        updatedAt = [DateTimeOffset]::Now.ToString("o")
    } | ConvertTo-Json
    $pending = $state + ".pending"
    [IO.File]::WriteAllText($pending, $data, $utf8)
    Move-Item -LiteralPath $pending -Destination $state -Force
}

$started = [DateTimeOffset]::Now.ToString("o")
Push-Location -LiteralPath $project
try {
    Save-State "rendering" "Checking the packed scene before resumable frame rendering."
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "complete-ep12.ps1") -Episode EP14 -Stage Render
    if ($LASTEXITCODE -ne 0) { throw "EP14 supervisor exited with code $LASTEXITCODE." }
    Save-State "verification" "Decoding the upload and checking the delivery files."
    & $voicePython (Join-Path $PSScriptRoot "verify-ep14.py")
    if ($LASTEXITCODE -ne 0) { throw "EP14 export verification exited with code $LASTEXITCODE." }
    Save-State "ready-for-readback" "The encoded master, packed scene, subtitles, covers, and reports passed the file checks."
} catch {
    Save-State "failed" $_.Exception.Message
    throw
} finally {
    Pop-Location
}

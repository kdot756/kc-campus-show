# Resume the reviewed EP15 scene through rendering, encoding, and the delivery checks.
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$reports = Join-Path $PSScriptRoot 'blender/renders/EP15'
$voicePython = '/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$state = Join-Path $reports 'delivery-state.json'
$utf8 = [Text.UTF8Encoding]::new($false)

function Save-State([string]$Stage, [string]$Detail) {
    $value = [ordered]@{
        stage = $Stage
        detail = $Detail
        startedAt = $started
        updatedAt = [DateTimeOffset]::Now.ToString('o')
    } | ConvertTo-Json
    $pending = $state + '.pending'
    [IO.File]::WriteAllText($pending, $value, $utf8)
    Move-Item -LiteralPath $pending -Destination $state -Force
}

$started = [DateTimeOffset]::Now.ToString('o')
$jobLock = [IO.File]::Open((Join-Path $reports 'delivery.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
Push-Location -LiteralPath $project
try {
    Save-State 'rendering' 'Rendering current scene frames and assembling the 1080 x 1920 upload master.'
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'complete-ep12.ps1') -Episode EP15 -Stage Render
    if ($LASTEXITCODE -ne 0) { throw "EP15 render supervisor exited with code $LASTEXITCODE." }
    Save-State 'verification' 'Decoding the upload master and checking its audio, timing, and assets.'
    & $voicePython (Join-Path $PSScriptRoot 'verify-ep15.py')
    if ($LASTEXITCODE -ne 0) { throw "EP15 export verification exited with code $LASTEXITCODE." }
    Save-State 'ready-for-readback' 'The master, editable scene, subtitles, and covers passed automatic export checks.'
} catch {
    Save-State 'failed' $_.Exception.Message
    throw
} finally {
    Pop-Location
    $jobLock.Dispose()
}

# Resume the audited revision and deliver a checked master.
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$blender=Join-Path $PSScriptRoot 'blender'
$reports=Join-Path $blender 'renders/EP17/Revised'
$frames=Join-Path $blender 'frames_ep17_revised'
$python='/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$state=Join-Path $reports 'delivery-state.json'
$speech=Join-Path $root 'Audio/Revisions/EP17/timeline.json'
$lastFrame=[int](Get-Content -LiteralPath $speech -Raw | ConvertFrom-Json).end-1
$started=[DateTimeOffset]::Now.ToString('o')
$utf8=[Text.UTF8Encoding]::new($false)

function Save-State([string]$Stage,[string]$Detail) {
    $payload=[ordered]@{stage=$Stage; detail=$Detail; startedAt=$started; updatedAt=[DateTimeOffset]::Now.ToString('o')}|ConvertTo-Json
    $temp=$state+'.pending'
    [IO.File]::WriteAllText($temp,$payload,$utf8)
    Move-Item -LiteralPath $temp -Destination $state -Force
}

function Note([string]$Text) {
    "$(Get-Date -Format HH:mm:ss) $Text" | Tee-Object -FilePath (Join-Path $reports 'supervisor.log') -Append
}

function Complete-Frame([int]$Number) {
    $name=Join-Path $frames ("f{0:0000}.jpg" -f $Number)
    if (!(Test-Path -LiteralPath $name -PathType Leaf)) {return $false}
    $item=Get-Item -LiteralPath $name
    if ($item.Length -lt 1000) {return $false}
    $file=[IO.File]::OpenRead($name)
    try {
        [void]$file.Seek(-2,[IO.SeekOrigin]::End)
        return $file.ReadByte() -eq 255 -and $file.ReadByte() -eq 217
    } finally { $file.Dispose() }
}

$lock=[IO.File]::Open((Join-Path $reports 'delivery.lock'),'OpenOrCreate','ReadWrite','None')
try {
    Save-State 'preparing' 'Checking the revision and reusing identical frames.'
    & $python (Join-Path $PSScriptRoot 'finish-ep17-revision.py') prepare
    if ($LASTEXITCODE -ne 0) { throw 'The revised scene or render cache needs attention.' }
    Save-State 'rendering' 'Rendering changed shots and mouth animation.'
    Push-Location -LiteralPath $blender
    try {
        for ($first=1;$first -le $lastFrame;$first+=180) {
            $last=[math]::Min($first+179,$lastFrame)
            for ($attempt=1;$attempt -le 4;$attempt++) {
                $missing=@($first..$last | Where-Object { !(Complete-Frame $_) })
                if (!$missing.Count) {break}
                Note "Rendering $($missing[0]) through $last"
                & powershell.exe -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend ep17_revised.blend -Script render_ep06.py -Args "frames $($missing[0]) $last" -TimeoutMin 21
                if ($LASTEXITCODE -ne 0) { Note "Blender reported an incomplete batch at $($missing[0])." }
            }
            $left=$first..$last | Where-Object { !(Complete-Frame $_) } | Select-Object -First 1
            if ($left) { throw "Blender did not finish frame $left." }
            Note "Verified $last of $lastFrame revision frames"
        }
    } finally { Pop-Location }
    Save-State 'assembling' 'Adding the aligned captions, new mix, and cover.'
    & $python (Join-Path $PSScriptRoot 'finish-ep17-revision.py') export
    if ($LASTEXITCODE -ne 0) { throw 'EP17 revision encoding failed.' }
    Save-State 'verification' 'Reading the finished picture, audio, captions, and packed scene.'
    & $python (Join-Path $PSScriptRoot 'verify-ep17.py') --revised
    if ($LASTEXITCODE -ne 0) { throw 'The EP17 revision did not pass export verification.' }
    Save-State 'ready-for-readback' 'The revised picture, voices, captions, cover, and editable scene passed.'
} catch {
    Save-State 'failed' $_.Exception.Message
    throw
} finally {
    $lock.Dispose()
}

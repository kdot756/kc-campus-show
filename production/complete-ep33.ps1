param([ValidateSet('Build','Review','Audit','Render')][string]$Stage='Render')
$ErrorActionPreference='Stop'
$Project=Split-Path $PSScriptRoot
$Engine=Join-Path $PSScriptRoot 'blender'
$VoicePython='/opt/kc/Youtube/_voice-lab/.venv/bin/python'
function Invoke-EpisodeBlender([string]$Script,[string]$Arguments='',[switch]$Build) {
    $Options=@('-NoProfile','-ExecutionPolicy','Bypass','-File','run-blender.ps1','-Script',$Script,'-TimeoutMin','30')
    if (!$Build) { $Options+=@('-Blend','ep33.blend') }
    if ($Arguments) { $Options+=@('-Args',$Arguments) }
    & powershell.exe @Options
    if ($LASTEXITCODE -ne 0) { throw "Blender launch failed for $Script" }
}
Push-Location $Project
try {
    & $VoicePython -X utf8 production/qa/lint_script.py Scripts/ep33_santa_laser_shootout_KC.md
    if ($LASTEXITCODE -ne 0) { throw 'Script lint failed' }
    & $VoicePython -X utf8 production/qa/check_pacing.py Audio/EP33/timeline.json Scripts/ep33_santa_laser_shootout_KC.md
    if ($LASTEXITCODE -ne 0) { throw 'Pacing failed' }
    Push-Location $Engine
    try {
        if ($Stage -eq 'Build') { Invoke-EpisodeBlender ep33.py -Build; exit }
        if ($Stage -eq 'Review') { Invoke-EpisodeBlender review_ep33.py review; exit }
        if ($Stage -eq 'Audit') {
            Invoke-EpisodeBlender check_ep33_shots.py
            Invoke-EpisodeBlender check_clipping.py '1'
            Copy-Item renders/clipping_report.txt renders/EP33/clipping_report.txt
            Invoke-EpisodeBlender check_idle.py
            Invoke-EpisodeBlender check_look.py
            (Get-FileHash ep33.blend).Hash | Set-Content renders/EP33/audited-scene-sha256.txt
        }
        if ($Stage -eq 'Render') {
            $FrameFolder='frames_ep33_'+(Get-FileHash ep33.blend).Hash.ToLowerInvariant().Substring(0,12)
            if ((Get-Content renders/EP33/audited-scene-sha256.txt) -ne (Get-FileHash ep33.blend).Hash) { throw 'Scene changed after its audits' }
            foreach ($Check in @('shots_report.txt','clipping_report.txt','idle_report.txt','look_report.txt')) {
                $Result=Get-Content -Raw (Join-Path 'renders/EP33' $Check)
                if ($Result -match 'FAIL|Traceback|BAD' -or $Result -notmatch 'PASS|0 shot\(s\) need fixing|CLEAN: no intersections') { throw "$Check needs correction" }
            }
            $Plan=Get-Content -Raw ../../Audio/EP33/timeline.json | ConvertFrom-Json
            for ($First=1;$First -lt $Plan.end;$First+=60) {
                $Last=[Math]::Min($First+60,$Plan.end)
                $Missing=@($First..($Last-1) | Where-Object { !(Test-Path (Join-Path $FrameFolder ('f{0:0000}.jpg' -f $_))) })
                if (!$Missing.Count) { continue }
                for ($Attempt=1;$Attempt -le 3;$Attempt++) {
                    Invoke-EpisodeBlender review_ep33.py "frames $First $Last"
                    $Missing=@($First..($Last-1) | Where-Object { !(Test-Path (Join-Path $FrameFolder ('f{0:0000}.jpg' -f $_))) })
                    if (!$Missing.Count) { break }
                }
                if ($Missing.Count) { throw "Missing rendered frame $($Missing[0])" }
                Write-Output "Verified EP33 picture frames $First through $($Last-1) of $($Plan.end-1)"
            }
        }
    } finally { Pop-Location }
    if ($Stage -eq 'Render') {
        & $VoicePython (Join-Path $PSScriptRoot 'finish-ep33.py') covers
        if ($LASTEXITCODE -ne 0) { throw 'Cover composition failed' }
        & $VoicePython (Join-Path $PSScriptRoot 'finish-ep33.py') assemble
        if ($LASTEXITCODE -ne 0) { throw 'Encoding or master verification failed' }
    }
} finally { Pop-Location }

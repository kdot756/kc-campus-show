# Render the exact checked EP18 scene in recoverable batches, then encode and verify delivery.
param([ValidateSet('Validate','Render')][string]$Stage='Render')
$ErrorActionPreference='Stop'
$project=Split-Path -Parent $PSScriptRoot
$blender=Join-Path $PSScriptRoot 'blender'
$reports=Join-Path $blender 'renders/EP18'
$out=Join-Path $project 'Videos/EP18'
$state=Join-Path $reports 'render-state.json'
$scenePath=Join-Path $blender 'ep18.blend'
$frames=Join-Path $blender 'frames_ep18'
$python='/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$utf8=[Text.UTF8Encoding]::new($false)
$clock=[Diagnostics.Stopwatch]::StartNew()

function Save-State([string]$Status,[string]$Detail,[int]$Verified=0) {
    $data=[ordered]@{episode='EP18';stage=$Status;detail=$Detail;verifiedFrames=$Verified;programFrames=$script:last;sceneSha256=$script:sceneHash;at=[DateTimeOffset]::Now.ToString('o')}
    $temp=$state+'.pending'
    [IO.File]::WriteAllText($temp,($data | ConvertTo-Json),$utf8)
    Move-Item -LiteralPath $temp -Destination $state -Force
}

function Is-Complete([int]$Number) {
    $leaf=Join-Path $frames ('f{0:0000}.jpg' -f $Number)
    if (!(Test-Path -LiteralPath $leaf -PathType Leaf)) {return $false}
    $item=Get-Item -LiteralPath $leaf
    if ($item.Length -lt 1000 -or $item.LastWriteTimeUtc -lt $script:sceneTime) {return $false}
    $stream=[IO.File]::OpenRead($item.FullName)
    try {
        [void]$stream.Seek(-2,[IO.SeekOrigin]::End)
        return $stream.ReadByte() -eq 255 -and $stream.ReadByte() -eq 217
    } finally { $stream.Dispose() }
}

function Run-Blender([string]$Argument,[int]$Minutes) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File 'run-blender.ps1' -Blend 'ep18.blend' -Script 'render_ep06.py' -Args $Argument -TimeoutMin $Minutes
    if ($LASTEXITCODE -ne 0) {
        Write-Output ('Blender stopped during '+$Argument)
    }
}

$lock=[IO.File]::Open((Join-Path $reports 'delivery.lock'),'OpenOrCreate','ReadWrite','None')
try {
    $last=0
    $sceneHash=(Get-FileHash -LiteralPath $scenePath).Hash.ToLowerInvariant()
    $sceneTime=(Get-Item -LiteralPath $scenePath).LastWriteTimeUtc
    $qa=Get-Content -LiteralPath (Join-Path $reports 'continuity.json') -Raw -Encoding utf8 | ConvertFrom-Json
    $plan=Get-Content -LiteralPath (Join-Path $project 'Audio/EP18/timeline.json') -Raw -Encoding utf8 | ConvertFrom-Json
    $last=$plan.end-1
    if (!$qa.passed -or $qa.blend_sha256 -ne $sceneHash -or $last -ne $qa.frames -or $plan.lines.Count -ne 15) {
        throw 'The saved EP18 scene must match the passing 15-line audit.'
    }
    foreach ($note in @('UPLOAD - EP18 No Yelling on Game Night.md','EP18 No Yelling on Game Night - tag research.md')) {
        if (!(Test-Path -LiteralPath (Join-Path $out $note) -PathType Leaf)) { throw ('Missing EP18 delivery note '+$note) }
    }
    if ($Stage -eq 'Validate') {
        Write-Output ("EP18 is ready for picture review: $last frames and 15 original lines.")
        exit 0
    }
    [IO.Directory]::CreateDirectory($frames) | Out-Null
    $cacheStamp=Join-Path $frames 'scene.sha256'
    if ((Test-Path -LiteralPath $cacheStamp) -and ([IO.File]::ReadAllText($cacheStamp).Trim() -ne $sceneHash)) {
        $archive=Join-Path $reports ('frames-retained-'+[DateTimeOffset]::Now.ToString('yyyyMMdd-HHmmss'))
        [IO.Directory]::CreateDirectory($archive)|Out-Null
        foreach ($picture in (Get-ChildItem -LiteralPath $frames -Filter 'f*.jpg' -File)) {
            Move-Item -LiteralPath $picture.FullName -Destination (Join-Path $archive $picture.Name)
        }
    }
    [IO.File]::WriteAllText($cacheStamp,$sceneHash,$utf8)
    Save-State 'rendering' 'Rendering the audited EP18 scene.'
    Push-Location -LiteralPath $blender
    try {
        $batch=350
        for ($a=1;$a -le $last;$a+=$batch) {
            $z=[Math]::Min($a+$batch-1,$last)
            for ($try=1;$try -le 4;$try++) {
                $missing=@($a..$z | Where-Object { !(Is-Complete $_) })
                if (!$missing.Count) {break}
                foreach ($number in $missing) {
                    $leaf=Join-Path $frames ('f{0:0000}.jpg' -f $number)
                    if ((Test-Path -LiteralPath $leaf -PathType Leaf) -and (Get-Item -LiteralPath $leaf).LastWriteTimeUtc -lt $sceneTime) {
                        $archive=Join-Path $reports 'stale-frame-cache'
                        [IO.Directory]::CreateDirectory($archive)|Out-Null
                        Move-Item -LiteralPath $leaf -Destination (Join-Path $archive ('stale-'+$sceneHash.Substring(0,8)+'-'+(Split-Path -Leaf $leaf)))
                    }
                }
                Save-State 'rendering' ("Rendering frame "+$missing[0]+" through "+$z+".") ($a-1)
                Run-Blender ('frames '+$missing[0]+' '+$z) 18
            }
            $incomplete=$a..$z | Where-Object { !(Is-Complete $_) } | Select-Object -First 1
            if ($incomplete) {throw ('Still missing frame '+$incomplete)}
            Save-State 'rendering' ("Verified $z of $last frames.") $z
        }
        $after=(Get-FileHash -LiteralPath $scenePath).Hash.ToLowerInvariant()
        if ($after -ne $sceneHash) { throw 'The scene changed during rendering.' }
        Save-State 'covers' 'Rendering and laying out the two native-size covers.' $last
        $coverFolder=Join-Path $out 'cover'
        $coverCurrent=$true
        foreach ($leaf in @('raw-A.png','raw-B.png')) {
            $raw=Get-Item -LiteralPath (Join-Path $coverFolder $leaf) -ErrorAction SilentlyContinue
            if (!$raw -or $raw.LastWriteTimeUtc -lt $sceneTime) { $coverCurrent=$false }
        }
        if (!$coverCurrent) { Run-Blender 'cover' 7 }
        foreach ($leaf in @('raw-A.png','raw-B.png')) {
            if ((Get-Item -LiteralPath (Join-Path (Join-Path $out 'cover') $leaf)).LastWriteTimeUtc -lt $sceneTime) {
                throw ('Cover still '+$leaf+' precedes the current scene.')
            }
        }
    } finally { Pop-Location }
    & $python (Join-Path $PSScriptRoot 'cover-ep18.py')
    if ($LASTEXITCODE -ne 0) {throw 'The cover layout failed.'}
    Save-State 'assembling' 'Adding the word captions, mixed soundtrack, and eight-frame cover tail.' $last
    & $python (Join-Path $PSScriptRoot 'assemble-ep05.py') --episode EP18 --frames $frames --upload-only
    if ($LASTEXITCODE -ne 0) {throw 'The master encode needs attention.'}
    Save-State 'verification' 'Decoding the master and checking every dialogue offset, subtitles, and packed scene.' $last
    & $python (Join-Path $PSScriptRoot 'verify-ep18.py')
    if ($LASTEXITCODE -ne 0) {throw 'The exported file did not pass verification.'}
    Save-State 'ready-for-readback' ('Verified delivery. Elapsed minutes: '+[Math]::Round($clock.Elapsed.TotalMinutes,2)) $last
} catch {
    Save-State 'failed' $_.Exception.Message
    throw
} finally {
    $lock.Dispose()
}

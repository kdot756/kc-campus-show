param([string]$Output)
$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
if (!$Output) { $Output = Join-Path $Root 'Videos\EP04' }
$Render = Join-Path $PSScriptRoot 'blender\renders'
$FrameDir = Join-Path $PSScriptRoot 'blender\frames_ep04'
$Log = Join-Path $Render 'ep04_delivery.log'
$Py = 'C:/Users/kenda/AppData/Local/Programs/Python/Python313/python.exe'
$FFmpeg = 'ffmpeg'
$Audio = Join-Path $Root 'Audio\EP04'
$Timeline = Get-Content -LiteralPath (Join-Path $Audio 'timeline.json') -Raw | ConvertFrom-Json
$FrameCount = [Math]::Round($Timeline.duration * 30)
$Deadline = (Get-Date).AddHours(3)
Add-Content -LiteralPath $Log 'Waiting for the frame render.'
do {
    $ready = 0
    $files = @(Get-ChildItem -LiteralPath $FrameDir -Filter 'f*.jpg' -File -ErrorAction SilentlyContinue)
    if ($files.Count -ge $FrameCount) {
        for ($i = 1; $i -le $FrameCount; $i++) {
            $frame = Join-Path $FrameDir ('f{0:D4}.jpg' -f $i)
            if (!(Test-Path -LiteralPath $frame)) { break }
            $bytes = [System.IO.File]::ReadAllBytes($frame)
            if ($bytes.Length -lt 1000 -or $bytes[-2] -ne 255 -or $bytes[-1] -ne 217) { break }
            $ready++
        }
    }
    if ($ready -lt $FrameCount) {
        Start-Sleep -Seconds 20
    }
} while ($ready -lt $FrameCount -and (Get-Date) -lt $Deadline)
if ($ready -ne $FrameCount) { throw "Frame render did not produce all $FrameCount JPEGs" }
Add-Content -LiteralPath $Log "Validated $ready frames. Encoding EP04."
$env:PYTHONIOENCODING = 'utf-8'
$Assemble = Join-Path $PSScriptRoot 'assemble-ep04.py'
& $Py -B -u $Assemble $Output
if ($LASTEXITCODE) { throw "EP04 assembly failed with exit code $LASTEXITCODE" }
Add-Content -LiteralPath $Log 'Encoded and verified the upload, the master without a cover and the phone preview.'
$Stem = 'KC-Campus-Show-EP04-The-Roommate-Agreement'
$Mobile = Join-Path $Output 'EP04 phone preview.mp4'
$Final = Join-Path $Output "$Stem.mp4"
$ImageFolder = Join-Path $Root 'Videos\EP04\check'
New-Item -ItemType Directory -Path $ImageFolder -Force | Out-Null
foreach ($Second in @(0.6, 5.3, 9.3, 11.75, 17.01, 21.3, 26.7, 29.72, 31.4, 35.84, 42.3, 46.95, 54.7, 56.3, 59.45, 62.2, 64.3, 66.32)) {
    $Stamp = $Second.ToString('0.00',[cultureinfo]::InvariantCulture)
    $Image = Join-Path $ImageFolder "$Stamp.jpg"
    & $FFmpeg -hide_banner -loglevel error -y -ss $Stamp -i $Final -frames:v 1 -vf 'scale=360:640' $Image
    if ($LASTEXITCODE) { throw "Couldn't read frame at $Stamp seconds" }
}
& $FFmpeg -hide_banner -loglevel error -xerror -i $Mobile -f null NUL
if ($LASTEXITCODE) { throw 'The phone preview failed a full decode check' }
Add-Content -LiteralPath $Log 'Final stills and phone playback verified.'

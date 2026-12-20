param([ValidateSet('EP06','EP07')][string]$Episode = 'EP06')
$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
$Output = Join-Path $Root "Videos\$Episode"
$Audio = Join-Path $Root "Audio\$Episode"
$Python = 'C:\Users\kenda\AppData\Local\Programs\Python\Python313\python.exe'
$FFmpeg = 'C:\Users\kenda\AppData\Local\Programs\Stremio\ffmpeg.exe'
$Title = if ($Episode -eq 'EP07') { 'The-60-Second-Room-Check' } else { 'The-Mandatory-Hall-Meeting' }
$Stem = "KC-Campus-Show-$Episode-$Title"
$Timeline = Get-Content -LiteralPath (Join-Path $Audio 'timeline.json') -Raw | ConvertFrom-Json
$Cover = Join-Path $Output 'cover\Short-cover.png'
if (!(Test-Path -LiteralPath $Cover -PathType Leaf)) { throw "The $Episode cover image is missing." }

& $Python -B -u (Join-Path $PSScriptRoot 'assemble-ep05.py') --episode $Episode
if ($LASTEXITCODE -ne 0) { throw "$Episode assembly exited with code $LASTEXITCODE." }
Copy-Item -LiteralPath (Join-Path $Audio 'captions.srt') -Destination (Join-Path $Output "$Episode-captions.srt") -Force

$Final = Join-Path $Output "$Stem.mp4"
$Preview = Join-Path $Output "$Episode phone preview.mp4"
& $FFmpeg -hide_banner -loglevel error -xerror -i $Preview -f null NUL
if ($LASTEXITCODE -ne 0) { throw 'The phone preview did not pass its complete decode check.' }

$Check = Join-Path $Output 'check'
$null = [IO.Directory]::CreateDirectory($Check)
$Samples = if ($Episode -eq 'EP07') {
    @(0.69, 2.16, 4.76, 6.30, 9.95, 12.52, 15.37, 18.26, 19.05, 20.27, 21.97, 25.14, 27.58, 30.4, 33.52,
      34.73, 36.92, 38.05, 40.18, 41.44, 42.67, 43.5, 44.36, 45.32, 48.88, 51.81, 53.98, 57.54, 59.68,
      61.49, 64.80, 67.15, 68.80, ($Timeline.duration + .13))
} else {
    @(0.68, 2.95, 5.48, 7.30, 11.8, 14.71, 16.67, 19.2, 22.91, 24.45, 25.57, 26.99, 30.23,
      32.65, 35.23, 37.45, 40.84, 43.35, 46.58, 49.55, 51.8, 53.67, 54.55, 55.65, 58.85, 60.82,
      62.36, 63.42, 66.52, 68.79, ($Timeline.duration + .13))
}
foreach ($sample in $Samples) {
    $sec = ([double]$sample).ToString('00.00',[cultureinfo]::InvariantCulture)
    & $FFmpeg -hide_banner -loglevel error -y -ss $sec -i $Final -frames:v 1 -vf 'scale=360:640' (Join-Path $Check "$sec.jpg")
    if ($LASTEXITCODE -ne 0) { throw "Cannot decode $Episode at $sec seconds." }
}
Write-Output "The master and phone preview passed decoding. Sample frames are under Videos\$Episode\check."

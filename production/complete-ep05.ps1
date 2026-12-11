param([string]$Output, [string]$FrameDirectory)
$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
$Logs = Join-Path $PSScriptRoot 'blender\renders'
if (!$Output) { $Output = Join-Path $Root 'Videos\EP05' }
if (!$FrameDirectory) { $FrameDirectory = Join-Path $PSScriptRoot 'blender\frames_ep05' }
$Log = Join-Path $Logs 'ep05_delivery.log'
$Py = 'C:/Users/kenda/AppData/Local/Programs/Python/Python313/python.exe'
$FFmpeg = 'ffmpeg'
$Audio = Join-Path $Root 'Audio\EP05'
$Timeline = Get-Content -LiteralPath (Join-Path $Audio 'timeline.json') -Raw | ConvertFrom-Json
$FrameCount = [int][Math]::Round($Timeline.duration*30)
$Deadline = (Get-Date).AddHours(3)
$Stem = 'KC-Campus-Show-EP05-The-3-AM-Vending-Machine-Boss'

function Trace([string]$Message) {
    Add-Content -LiteralPath $Log -Value ("{0:HH:mm:ss} {1}" -f (Get-Date), $Message)
}

function AllFramesReady {
    $count = @(Get-ChildItem -LiteralPath $FrameDirectory -Filter 'f*.jpg' -File -ErrorAction SilentlyContinue).Count
    if ($count -ne $FrameCount) { return $false }
    for ($i = 1; $i -le $FrameCount; $i++) {
        $path = Join-Path $FrameDirectory ('f{0:D4}.jpg' -f $i)
        if (!(Test-Path -LiteralPath $path)) { return $false }
        try {
            $f = [IO.File]::OpenRead($path)
            try {
                if ($f.Length -lt 1000) { return $false }
                $null = $f.Seek(-2,'End')
                if ($f.ReadByte() -ne 255 -or $f.ReadByte() -ne 217) { return $false }
            } finally { $f.Dispose() }
        } catch [IO.IOException] { return $false }
    }
    return $true
}

Trace "Waiting for $FrameCount frames."
while (!(AllFramesReady)) {
    if ((Get-Date) -gt $Deadline) { throw "Render did not produce $FrameCount valid JPEGs." }
    Start-Sleep -Seconds 15
}
Trace "All $FrameCount source frames passed. Encoding."
$env:PYTHONIOENCODING = 'utf-8'
& $Py -B -u (Join-Path $PSScriptRoot 'assemble-ep05.py') $Output --frames $FrameDirectory
if ($LASTEXITCODE) { throw "Episode 5 assembly failed with exit code $LASTEXITCODE." }
Trace 'Verified the master, cover frames and integrated loudness.'

$Final = Join-Path $Output "$Stem.mp4"
$Preview = Join-Path $Output 'EP05 phone preview.mp4'
$Check = Join-Path $Root 'Videos\EP05\check'
New-Item -ItemType Directory -Path $Check -Force | Out-Null
foreach ($sample in @(0.68,1.21,5.95,8.80,12.10,15.22,16.80,19.11,20.37,23.80,25.56,28.58,29.03,32.61,34.24,
                     36.12,40.43,43.59,47.20,48.96,51.52,51.93,53.13,56.21,57.4,60.02,61.91,63.82,65,67.00)) {
    $s = $sample.ToString('00.00',[cultureinfo]::InvariantCulture)
    & $FFmpeg -hide_banner -loglevel error -y -ss $s -i $Final -frames:v 1 -vf 'scale=360:640' (Join-Path $Check "$s.jpg")
    if ($LASTEXITCODE) { throw "Could not decode frame at $s seconds." }
}
& $FFmpeg -hide_banner -loglevel error -xerror -i $Preview -f null NUL
if ($LASTEXITCODE) { throw 'The phone preview did not pass its complete decode check.' }
Trace 'Sample frames and phone playback verified.'

param([int]$First = 1, [int]$Last = 0, [int]$Chunk = 285, [ValidateSet('EP06','EP07')][string]$Episode = 'EP06')
$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
$Blender = Join-Path $PSScriptRoot 'blender'
$Slug = $Episode.ToLowerInvariant()
$Frames = Join-Path $Blender "frames_$Slug"
$Logs = Join-Path $Blender "renders\$Episode"
$Log = Join-Path $Logs 'supervisor.log'
$Timeline = Get-Content -LiteralPath (Join-Path $Root "Audio\$Episode\timeline.json") -Raw | ConvertFrom-Json
$FrameCount = [int][Math]::Round($Timeline.duration * 30)
if ($Last -eq 0) { $Last = $FrameCount }
if ($First -lt 1 -or $Last -gt $FrameCount -or $First -gt $Last -or $Chunk -lt 1) {
    throw "Invalid $Episode frame range: $First through $Last of $FrameCount."
}
$null = [IO.Directory]::CreateDirectory($Frames)
$null = [IO.Directory]::CreateDirectory($Logs)

function Trace([string]$Message) {
    $entry = '{0:HH:mm:ss} {1}' -f (Get-Date), $Message
    Add-Content -LiteralPath $Log -Value $entry
    Write-Output $entry
}

function Test-Frame([int]$Frame) {
    $path = Join-Path $Frames ('f{0:D4}.jpg' -f $Frame)
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { return $false }
    try {
        $file = [IO.File]::OpenRead($path)
        try {
            if ($file.Length -lt 1000) { return $false }
            $null = $file.Seek(-2, [IO.SeekOrigin]::End)
            return ($file.ReadByte() -eq 255) -and ($file.ReadByte() -eq 217)
        } finally {
            $file.Dispose()
        }
    } catch [IO.IOException] {
        return $false
    }
}

function Test-FrameRange([int]$From, [int]$Through) {
    for ($frame = $From; $frame -le $Through; $frame++) {
        if (!(Test-Frame $frame)) { return $false }
    }
    return $true
}

Push-Location -LiteralPath $Blender
try {
    for ($start = $First; $start -le $Last; $start += $Chunk) {
        $end = [Math]::Min($start + $Chunk - 1, $Last)
        for ($attempt = 1; $attempt -le 7; $attempt++) {
            if (Test-FrameRange $start $end) { break }
            Trace "Rendering $start-$end, attempt $attempt"
            $renderArgs = 'frames {0} {1}' -f $start, $end
            powershell -NoProfile -ExecutionPolicy Bypass -File './run-blender.ps1' -Blend "$Slug.blend" -Script 'render_ep06.py' -Args $renderArgs -TimeoutMin 45
            if (Test-FrameRange $start $end) { break }
            if ($attempt -eq 7) { throw "Blender stopped before completing frames $start-$end." }
        }
        Trace "Validated through frame $end of $Last."
    }
} finally {
    Pop-Location
}

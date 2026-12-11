param(
    [string]$FrameDirectory,
    [int]$First = 1,
    [int]$Last = 2005,
    [int]$Chunk = 290
)
$ErrorActionPreference = 'Stop'
$B = Join-Path $PSScriptRoot 'blender'
if (!$FrameDirectory) { $FrameDirectory = Join-Path $B 'frames_ep05' }
$FrameDirectory = [IO.Path]::GetFullPath($FrameDirectory)
$Launcher = 'C:/Users/kenda/AppData/Local/Microsoft/WindowsApps/blender-launcher.exe'
$Blend = Join-Path $B 'ep05.blend'
$Render = Join-Path $B 'render_ep05.py'
$Logs = Join-Path $B 'renders'
$Log = Join-Path $Logs 'ep05_supervisor.log'
[IO.Directory]::CreateDirectory($FrameDirectory) | Out-Null

function Trace([string]$Message) {
    Add-Content -LiteralPath $Log -Value ("{0:HH:mm:ss} {1}" -f (Get-Date), $Message)
}

function Is-FrameReady([int]$Frame) {
    $path = Join-Path $FrameDirectory ('f{0:D4}.jpg' -f $Frame)
    if (!(Test-Path -LiteralPath $path)) { return $false }
    $file = [IO.File]::OpenRead($path)
    try {
        if ($file.Length -lt 1000) { return $false }
        $null = $file.Seek(-2, [IO.SeekOrigin]::End)
        return ($file.ReadByte() -eq 255) -and ($file.ReadByte() -eq 217)
    } finally {
        $file.Dispose()
    }
}

for ($start = $First; $start -le $Last; $start += $Chunk) {
    $end = [Math]::Min($Last, $start+$Chunk-1)
    for ($attempt = 1; $attempt -le 7; $attempt++) {
        if (Is-FrameReady $end) { break }
        $before = @(Get-Process blender -ErrorAction SilentlyContinue | ForEach-Object Id)
        $argsList = @('-b',('"' + $Blend + '"'),'-t','4','-P',('"' + $Render + '"'),'--','frames',
                    ('"' + $FrameDirectory + '"'),"$start","$end",'67','6')
        Trace "Starting $start-$end (attempt $attempt)"
        Start-Process -FilePath $Launcher -ArgumentList $argsList -WorkingDirectory $B -WindowStyle Hidden | Out-Null
        $worker = @()
        for ($poll = 0; $poll -lt 100 -and !$worker; $poll++) {
            Start-Sleep -Milliseconds 250
            $worker = @(Get-Process blender -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.Id })
        }
        if ($worker) { Wait-Process -Id $worker.Id -ErrorAction SilentlyContinue }
        if (Is-FrameReady $end) { break }
        Trace "Blender stopped before frame $end. Resuming."
        if ($attempt -eq 7) { throw "The render stopped short of $end on seven attempts." }
    }
    Trace "Reached frame $end"
}
for ($frame = $First; $frame -le $Last; $frame++) {
    if (!(Is-FrameReady $frame)) { throw "Frame $frame is incomplete." }
}
Trace "Verified every frame through $Last."

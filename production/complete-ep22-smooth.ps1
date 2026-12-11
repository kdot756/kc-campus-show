param()
$ErrorActionPreference='Stop'
$Engine=Join-Path $PSScriptRoot 'blender'
$Report=Join-Path $Engine 'renders/EP22/smooth-review'
$Scene=Join-Path $Engine 'ep22_smooth.blend'
$Python='/opt/kc/Youtube/_voice-lab/.venv/bin/python'
$Digest=(Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant()
$Frames=Join-Path $Engine ('frames_ep22_smooth_'+$Digest.Substring(0,12))
$Log=Join-Path $Report 'render-service.log'
$Pause=Join-Path $Report 'pause.request'
function Check-Pause { if(Test-Path -LiteralPath $Pause){throw 'Paused at user request'} }
function Status($Message){$line="$(Get-Date -Format o) $Message";Add-Content -LiteralPath $Log -Value $line;Write-Output $line}
function Valid([int]$f){
 $p=Join-Path $Frames ('f{0:0000}.jpg' -f $f)
 if(!(Test-Path -LiteralPath $p)){return $false}
 if((Get-Item -LiteralPath $p).Length -lt 3000){return $false}
 $s=[IO.File]::OpenRead($p)
 try{[void]$s.Seek(-2,[IO.SeekOrigin]::End);return ($s.ReadByte() -eq 255 -and $s.ReadByte() -eq 217)}finally{$s.Dispose()}
}
try{
 $Audit=Get-Content -Raw (Join-Path $Report 'geometry-audit.json')|ConvertFrom-Json
 if($Audit.scene_sha256 -ne $Digest -or $Audit.step -ne 1){throw 'Current scene needs a full geometry scan'}
 foreach($field in @('body_static','floor','body_body','prop_static','prop_body')){
  if(@($Audit.$field.PSObject.Properties).Count){throw "Unresolved contacts: $field"}
 }
 $Plan=Get-Content -Raw (Join-Path $Report 'fixed-timeline.json')|ConvertFrom-Json
 Push-Location -LiteralPath $Engine
 try{
  Check-Pause
  for($first=1;$first -le $Plan.frames;$first+=40){
   Check-Pause
   $last=[Math]::Min($first+39,$Plan.frames)
   $missing=@($first..$last|Where-Object{!(Valid $_)})
   for($try=1;$try -le 3 -and $missing.Count;$try++){
    Check-Pause
    if((Get-FileHash -LiteralPath $Scene).Hash.ToLowerInvariant() -ne $Digest){throw 'Scene changed during rendering'}
    Status "Rendering native frames $first-$last of $($Plan.frames), attempt $try"
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File run-blender.ps1 -Blend ep22_smooth.blend -Script render_ep22_smooth.py -Backend opengl -TimeoutMin 30 -Args "frames $first $($last+1)"
    Check-Pause
    if($LASTEXITCODE -ne 0){throw 'Render timeout'}
    $missing=@($first..$last|Where-Object{!(Valid $_)})
   }
   if($missing.Count){throw "Missing frame $($missing[0])"}
   Status "Verified native frames $first-$last"
  }
 }finally{Pop-Location}
 Check-Pause
 & $Python (Join-Path $PSScriptRoot 'finish-ep22-smooth.py')
 if($LASTEXITCODE -ne 0){throw 'Encoding or validation requires attention'}
 Status 'Verified EP22 repaired master'
}catch{if(Test-Path -LiteralPath $Pause){Status 'Paused at user request';return};Status $_.Exception.Message;throw}

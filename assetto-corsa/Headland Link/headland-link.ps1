# Headland Link: passes your car's position from Assetto Corsa to the Headland FPV page on this same PC.
# It only reads the live data Assetto Corsa already shares for dashboards and apps. It changes nothing,
# opens nothing to the internet, and only answers the Headland page (ws://localhost:8787).
$ErrorActionPreference = 'Stop'
$port = 8787
$okOrigins = '^(https://mtnxmedia-hash\.github\.io|http://localhost(:\d+)?|http://127\.0\.0\.1(:\d+)?|file://.*|null)$'
$maps = @{}

function Read-Map([string]$name, [int]$size) {
  # Returns the bytes of one shared page, or $null while the game isn't running.
  try {
    if (-not $maps[$name]) {
      $file = [System.IO.MemoryMappedFiles.MemoryMappedFile]::OpenExisting("Local\$name", [System.IO.MemoryMappedFiles.MemoryMappedFileRights]::Read)
      $maps[$name] = @{ file = $file; view = $file.CreateViewAccessor(0, $size, [System.IO.MemoryMappedFiles.MemoryMappedFileAccess]::Read) }
    }
    $bytes = New-Object byte[] $size
    [void]$maps[$name].view.ReadArray(0, $bytes, 0, $size)
    return , $bytes
  } catch { return $null }
}
function Close-Maps { foreach ($m in $maps.Values) { $m.view.Dispose(); $m.file.Dispose() }; $maps.Clear() }
function Floats($bytes, [int]$at, [int]$count) {
  $out = New-Object double[] $count
  for ($i = 0; $i -lt $count; $i++) { $v = [double][BitConverter]::ToSingle($bytes, $at + $i * 4); if ([double]::IsNaN($v) -or [double]::IsInfinity($v)) { $v = 0 }; $out[$i] = [Math]::Round($v, 3) }
  return , $out
}
function Text($bytes, [int]$at, [int]$chars) { return ([Text.Encoding]::Unicode.GetString($bytes, $at, $chars * 2) -split "`0")[0] }

function Get-State {
  $p = Read-Map 'acpmf_physics' 580
  $g = Read-Map 'acpmf_graphics' 280
  $s = Read-Map 'acpmf_static' 340
  if ($null -eq $p -or $null -eq $g -or $null -eq $s) { return @{ app = 'headland-link'; v = 1; status = -1 } }
  return @{
    app = 'headland-link'; v = 1
    n      = [BitConverter]::ToInt32($p, 0)        # goes up with every physics step
    status = [BitConverter]::ToInt32($g, 4)        # 0 off, 1 replay, 2 live, 3 paused
    car    = (Text $s 68 33)
    track  = (Text $s 134 33)
    pos    = (Floats $g 252 3)                     # car position
    tyres  = (Floats $p 420 12)                    # where each tyre touches the road: front left, front right, rear left, rear right
    steer  = (Floats $p 24 1)[0]
  }
}

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$port/")
try { $listener.Start() } catch { Write-Host "Could not start. Is Headland Link already running in another window?" -ForegroundColor Red; Read-Host 'Press Enter to close'; exit 1 }
Write-Host ''
Write-Host '  Headland Link is running.' -ForegroundColor Green
Write-Host '  1. Start Assetto Corsa and pick the track "Headland Canyon Touge".'
Write-Host '  2. In the Headland page, join a room and press "Drive with Assetto Corsa".'
Write-Host '  Keep this window open while you play. Close it when you are done.'
Write-Host ''
$none = [Threading.CancellationToken]::None
try {
  while ($true) {
    $wait = $listener.GetContextAsync()
    while (-not $wait.AsyncWaitHandle.WaitOne(300)) { }   # short waits so Ctrl+C works
    $ctx = $wait.Result
    if (-not $ctx.Request.IsWebSocketRequest -or $ctx.Request.Headers['Origin'] -notmatch $okOrigins) { $ctx.Response.StatusCode = 403; $ctx.Response.Close(); continue }
    $ws = $ctx.AcceptWebSocketAsync([NullString]::Value).GetAwaiter().GetResult().WebSocket
    Write-Host '  Headland page connected.' -ForegroundColor Green
    $last = 0; $lastN = -2; $clock = [Diagnostics.Stopwatch]::StartNew(); $sent = 0
    try {
      while ($ws.State -eq 'Open') {
        $state = Get-State
        if ($state.status -ne $last) { $last = $state.status; Write-Host ('  Assetto Corsa: ' + $(switch ($last) { -1 { 'not running yet' } 2 { 'driving' } 3 { 'paused' } 1 { 'replay' } default { 'in the menus' } })) }
        # nothing new for 2 seconds can mean the game was closed, so let go of its memory and look again
        if ($state.n -ne $lastN) { $lastN = $state.n; $stale = $clock.ElapsedMilliseconds } elseif ($clock.ElapsedMilliseconds - $stale -gt 2000) { Close-Maps; $stale = $clock.ElapsedMilliseconds }
        $data = [Text.Encoding]::UTF8.GetBytes(($state | ConvertTo-Json -Compress))
        [void]$ws.SendAsync((New-Object ArraySegment[byte] -ArgumentList @(, $data)), 'Text', $true, $none).GetAwaiter().GetResult()
        if ($state.status -eq 2) { Start-Sleep -Milliseconds 25 } else { Start-Sleep -Milliseconds 400 }
      }
    } catch { }
    $ws.Dispose(); Close-Maps
    Write-Host '  Headland page disconnected. Waiting for it to come back.'
  }
} finally { $listener.Stop(); Close-Maps }

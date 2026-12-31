# Which AMD card is in this Windows computer? Prints the name AMD uses for its family (the installer then takes PyTorch made for it), "old" for a card AMD does not support on Windows, or nothing. OO_GPU = a made up name for tests.
$n = if ($env:OO_GPU) { @($env:OO_GPU) } else { @(Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue | ForEach-Object { $_.Name }) }
$a = $n | Where-Object { $_ -match 'AMD|Radeon|ATI ' }
$map = @(
  @('gfx1201', 'RX 9070|R9700'), @('gfx1200', 'RX 90[56]0'),
  @('gfx1102', 'RX 7(400|600|650)|RX 7700S|W7[56]00'), @('gfx1101', 'RX 7(700|800)|W7700'), @('gfx1100', 'RX 7900|W7[89]00'),
  @('gfx1151', '80[456]0S'))
foreach ($m in $map) { if ($a -match $m[1]) { $m[0]; exit } }
if ($a -match 'RX|Radeon Pro|Vega|VII') { 'old' }

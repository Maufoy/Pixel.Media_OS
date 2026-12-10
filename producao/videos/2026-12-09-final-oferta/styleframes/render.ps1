# Renderiza os 8 styleframes em 1080x1920 (frames/) e monta a folha styleframes-vsl.png.
# Uso: .\render.ps1   (com -Safe desenha a área segura do Reels por cima)
param([switch]$Safe)
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$dir = Join-Path $PSScriptRoot 'frames'; New-Item -ItemType Directory -Force $dir | Out-Null
$html = (Join-Path $PSScriptRoot 'styleframes.html') -replace '\\','/' -replace ' ','%20'
foreach ($i in 1..8) {
  $q = "?f=$i"; if ($Safe) { $q += '&safe=1' }
  $out = Join-Path $dir ("frame-$i" + $(if ($Safe) { '-safe' } else { '' }) + '.png')
  & $edge --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --window-size=1080,1920 --virtual-time-budget=4000 --user-data-dir="$env:TEMP\edge-sf" "--screenshot=$out" "file:///$html$q" 2>$null | Out-Null
}
python (Join-Path $PSScriptRoot 'folha.py') $(if ($Safe) { '-safe' } else { '' })

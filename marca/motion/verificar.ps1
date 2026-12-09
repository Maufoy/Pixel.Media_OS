# Confere se esta máquina tem tudo para o fluxo de motion. Uso: powershell -ExecutionPolicy Bypass -File verificar.ps1
$ErrorActionPreference = "Continue"
$falhas = 0
function Item($ok, $nome, $como) {
  if ($ok) { Write-Host "OK    $nome" -ForegroundColor Green }
  else { Write-Host "FALTA $nome  ->  $como" -ForegroundColor Yellow; $script:falhas++ }
}
function Tem($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

$nodeOk = $false
if (Tem node) { $v = (node -v) -replace "v", ""; $nodeOk = [int]($v.Split(".")[0]) -ge 22 }
Item $nodeOk "Node 22 ou mais novo" "winget install OpenJS.NodeJS.LTS  (feche e abra o terminal)"
Item (Tem ffmpeg) "ffmpeg" "winget install Gyan.FFmpeg"
Item (Tem ffprobe) "ffprobe" "vem junto com o ffmpeg (winget install Gyan.FFmpeg)"

# no Windows, 'python3' pode ser um atalho falso da Microsoft Store: use 'python'
$py = $false
if (Tem python) { python -c "import numpy" 2>$null; $py = ($LASTEXITCODE -eq 0) }
Item $py "Python 3 com numpy" "winget install Python.Python.3.12  e depois  python -m pip install numpy"

Item (Tem agent-browser) "agent-browser (captura das telas do quiz)" "npm install -g agent-browser  e depois  agent-browser install"
if (Tem claude) { Write-Host "OK    Claude Code no terminal" -ForegroundColor Green } else { Write-Host "AVISO Claude Code no terminal não encontrado (opcional se usar o app Claude para desktop)  ->  npm install -g @anthropic-ai/claude-code" }

$skill = Join-Path $PSScriptRoot "..\..\.claude\skills\motion-director"
$skillOk = Test-Path (Join-Path $skill "scripts\check-setup.mjs")
Item $skillOk "skill motion-director no projeto" "faça git pull: ela vem no repositório, em .claude\skills\motion-director"

if ($skillOk -and $nodeOk) {
  Write-Host "`nHyperFrames e o Chrome dele (pode demorar na primeira vez):"
  Push-Location $skill
  node scripts/check-setup.mjs
  if ($LASTEXITCODE) { Write-Host "-> rode: node scripts/check-setup.mjs --fix  (dentro de $skill)" -ForegroundColor Yellow; $falhas++ }
  Pop-Location
}

Write-Host ""
if ($falhas) { Write-Host "$falhas item(ns) faltando. Siga o que está depois da seta e rode de novo." -ForegroundColor Yellow; exit 1 }
Write-Host "Tudo pronto. Falta só conectar o Higgsfield no Claude (INSTALAR.md, passo 5)." -ForegroundColor Green

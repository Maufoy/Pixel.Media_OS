#!/usr/bin/env bash
# Confere se esta máquina (Mac ou Linux) tem tudo para o fluxo de motion. Uso: bash verificar.sh
falhas=0
item() { if [ "$1" = 1 ]; then echo "OK    $2"; else echo "FALTA $2  ->  $3"; falhas=$((falhas+1)); fi; }
tem() { command -v "$1" >/dev/null 2>&1 && echo 1 || echo 0; }

node_ok=0
[ "$(tem node)" = 1 ] && [ "$(node -v | sed 's/v//;s/\..*//')" -ge 22 ] && node_ok=1
item $node_ok "Node 22 ou mais novo" "brew install node"
item "$(tem ffmpeg)" "ffmpeg" "brew install ffmpeg"
item "$(tem ffprobe)" "ffprobe" "vem junto com o ffmpeg (brew install ffmpeg)"
py_ok=0; python3 -c "import numpy" 2>/dev/null && py_ok=1
item $py_ok "Python 3 com numpy" "brew install python  e depois  python3 -m pip install numpy"
item "$(tem agent-browser)" "agent-browser (captura das telas do quiz)" "npm install -g agent-browser  e depois  agent-browser install"
[ "$(tem claude)" = 1 ] && echo "OK    Claude Code no terminal" || echo "AVISO Claude Code no terminal não encontrado (opcional se usar o app Claude para desktop)  ->  npm install -g @anthropic-ai/claude-code"

skill="$(cd "$(dirname "$0")/../.." && pwd)/.claude/skills/motion-director"
skill_ok=0; [ -f "$skill/scripts/check-setup.mjs" ] && skill_ok=1
item $skill_ok "skill motion-director no projeto" "faça git pull: ela vem no repositório, em .claude/skills/motion-director"

if [ $skill_ok = 1 ] && [ $node_ok = 1 ]; then
  echo; echo "HyperFrames e o Chrome dele (pode demorar na primeira vez):"
  (cd "$skill" && node scripts/check-setup.mjs) || { echo "-> rode: cd $skill && node scripts/check-setup.mjs --fix"; falhas=$((falhas+1)); }
fi

echo
if [ $falhas -gt 0 ]; then echo "$falhas item(ns) faltando. Siga o que está depois da seta e rode de novo."; exit 1; fi
echo "Tudo pronto. Falta só conectar o Higgsfield no Claude (INSTALAR.md, passo 5)."

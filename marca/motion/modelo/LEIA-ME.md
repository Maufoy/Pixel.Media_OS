# Modelo · anúncio motion no estilo Vendômetro

Este é o projeto do ângulo 3, "Anúncio no escuro", pronto para virar um anúncio novo. As regras de visual, movimento e som estão em `../GUIA-MOTION.md`. Leia antes de mexer.

## Antes da primeira vez
- Siga o `../INSTALAR.md` e rode o `../verificar.ps1` (Windows) ou o `../verificar.sh` (Mac). Tudo tem que dar OK.
- Os comandos `node scripts/...` abaixo rodam **de dentro da pasta da skill** (`~/.claude/skills/motion-director`), com `--project` apontando para a pasta do anúncio.

## Os 5 passos
1. **Copie esta pasta** para uma pasta nova (ex.: `vendometro/angulo-4`) e troque `title` e `slug` no `project.json`.
2. **Planeje:** edite o `beatgrid.json` (cenas, o que aparece e os efeitos em cada batida, 1 B = 0,333s) e rode, de dentro da pasta da skill,
   `node scripts/beatgrid.mjs --project <pasta>`. Depois da aprovação, rode de novo com `--approved`.
3. **Monte:** no `film/index.html`, troque os textos (`.md-line`), as telas do quiz (`film/assets/shots/`) e os tempos. Mantenha as classes, as cores e os movimentos.
4. **Renderize e critique:**
   `node scripts/render.mjs --project <pasta> --round 1` e depois `node scripts/critique.mjs --project <pasta> --round 1`.
   Preencha `critique/round-1/scores.json` (todas as notas em 8 ou mais), rode de novo com `--verdict` e, no fim, `node scripts/deliver.mjs --project <pasta> --round N`.
5. **Som:** gere a voz (`locucao/vo.wav`) e uma música, e baixe os efeitos da Epidemic Sound em `sound/sfx/` (um download novo por vídeo). Depois:
   ```powershell
   python ferramentas\colocar-efeitos.py ferramentas\efeitos.json sound\sfx.wav
   ```
   ```powershell
   powershell -File ferramentas\mixar.ps1 -Musica sound\musica.mp3 -Efeitos sound\sfx.wav -Voz locucao\vo.wav -Video out\<slug>.mp4 -Saida out\<slug>-final-9x16.mp4
   ```
   O `ferramentas/efeitos-exemplo.json` tem os tempos usados no ângulo 3. Copie como `efeitos.json` e ajuste.

## O que tem aqui
| Arquivo | Para quê |
|---|---|
| `film/index.html` | O filme: cenas, textos e animação (HTML e GSAP) |
| `film/assets/` | Fonte, logo, telas do quiz, moeda e o `md.js` (com a correção da digitação) |
| `film/assets/score.wav` | A trilha do ângulo 3, só para o render de teste. Troque pela trilha nova |
| `beatgrid.json` | O plano de batidas, cenas e efeitos |
| `brand/` | A marca usada pela skill (cores, fontes, logo) |
| `ferramentas/` | Efeitos no tempo certo e a mixagem final |

Os efeitos da Epidemic Sound do ângulo 3 **não** estão aqui: a licença vale para um vídeo só.

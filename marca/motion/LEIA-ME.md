# Motion da Pixel Media · o kit dos anúncios em motion

Esta pasta tem tudo para fazer anúncios em motion design (9:16, Meta Ads) com o mesmo visual, ritmo e som dos anúncios aprovados da Pixel, em qualquer máquina e com qualquer conta. Ela cobre dois mundos: **Luz** (Vendômetro) e **Grade** (vídeos em motion, ofertas, série por nicho).

Assista primeiro aos exemplos. Eles são a régua: vídeo novo não sai abaixo deles.
- Grade: `exemplos/videos-ia/00b-vsl-oferta.mp4`, `02-nicho-clinica.mp4`, `01-isso-vira-isso.mp4`
- Luz: `exemplos/vendometro-angulo3-anuncio-no-escuro.mp4`, `exemplos/vendometro-angulo6-final.mp4`

## Por onde começar
1. **[INSTALAR.md](INSTALAR.md):** programas, a skill, o HyperFrames, a conta do Higgsfield, a sua voz e o Git. Termina com `verificar.ps1` (Windows) ou `verificar.sh` (Mac).
2. **[FLUXO.md](FLUXO.md):** as fases, do briefing ao final, com a aprovação de cada uma e quem faz o quê.
3. **[GUIA-MOTION.md](GUIA-MOTION.md):** a bíblia de estilo dos dois mundos: cores, tipografia, movimento, voz, música, efeitos e mixagem.
4. **[APRENDIZADOS.md](APRENDIZADOS.md):** o que cada vídeo ensinou. Leia antes, escreva durante.

## O que tem aqui
| Pasta ou arquivo | O que é |
|---|---|
| `CLAUDE.md` | As regras que o Claude segue ao trabalhar nesta pasta |
| `modelo/` | Mundo Luz: o Vendômetro ângulo 3, pronto para copiar, com `LEIA-ME.md` e `ferramentas/` |
| `modelo-vsl/` | Mundo Grade: a VSL oferta (45s, com voz, preço, vagas e WhatsApp) |
| `modelo-nicho/` | Mundo Grade: a série por nicho (17s), três filmes gerados de `ferramentas/filme-modelo.html` |
| `exemplos/` | Os anúncios aprovados, styleframes e roteiros (`videos-ia/` para o mundo Grade, `demo-reel/` com o código do demo reel) |
| `skills/motion-director/` | A skill do Claude que monta, renderiza e critica (copie para `~/.claude/skills/`) |
| `verificar.ps1` / `verificar.sh` | Conferem se a máquina está pronta |

## Onde o trabalho acontece
O kit não é pasta de trabalho. Para cada vídeo novo, copie o modelo para `producao/videos/<aaaa-mm-dd>-<slug>/` na raiz da Pixel Media e trabalhe lá. A pasta antiga `Documentos/Motion Editor` fica como arquivo: não é mais preciso abri-la.

## Com o Claude
Abra o Claude Code na pasta Pixel Media e peça, por exemplo: "faz um anúncio novo em motion no estilo de marca/motion, mundo Grade, vendendo X". Ele lê o `CLAUDE.md` e segue o fluxo fase por fase.

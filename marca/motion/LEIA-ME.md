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
| `brands/` | As marcas da Pixel no formato da motion-director (`brand.json`, logo, fontes). A skill lê daqui |
| `profile.json` | O padrão da Pixel na skill: 9:16, marca `pixel-media-painel` |
| `verificar.ps1` / `verificar.sh` | Conferem se a máquina está pronta |

## Onde o trabalho acontece
O kit não é pasta de trabalho. Para cada vídeo novo, copie o modelo para `producao/videos/<aaaa-mm-dd>-<slug>/` na raiz da Pixel Media e trabalhe lá. A pasta antiga `Documentos/Motion Editor` fica como arquivo: não é mais preciso abri-la.

## Com o Claude
Abra o Claude Code na pasta Pixel Media e peça, por exemplo: "faz um anúncio novo em motion no estilo de marca/motion, mundo Grade, vendendo X". Ele lê o `CLAUDE.md` e segue o fluxo fase por fase.

## Galeria, marca e vídeo: quem manda em quê
A `motion-director` trabalha em três camadas. A de baixo é genérica; a de cima sempre vence.

| Camada | O que é | Onde mora | Quem usa |
|---|---|---|---|
| **1. Galeria** | 269 movimentos (gráficos, notificações, cartões, contadores) e 9 temas de filme, com uma marca de exemplo neutra (`templates/demo-brand`). Não têm cor nem fonte próprias: recebem as da marca | `.claude/skills/motion-director/templates/` · vitrine em `gallery.html` | Todo mundo. Nunca edite: é o "banco de efeitos" |
| **2. Marca** | Cores, fontes, logo, nome, domínio e telas (`brand.json`). Substitui a marca de exemplo em todo movimento | Pixel: `marca/motion/brands/<marca>/` · cliente: `clientes/<slug>/marca/motion-brand/` | O vídeo daquela marca |
| **3. Vídeo** | O roteiro, a cena, o texto e as regras do mundo (Luz ou Grade, pelo `GUIA-MOTION.md`) | `producao/videos/<data>-<slug>/` ou `clientes/<slug>/videos/<data>-<slug>/` | Só aquele vídeo |

**Como usar:** escolha o movimento na galeria, renderize com a marca (`--brand marca/motion/brands/pixel-media-painel` para a Pixel, `--brand clientes/<slug>/marca/motion-brand` para cliente) e encaixe no vídeo. Sem `--brand`, sai na marca de exemplo, que serve só para ver o movimento.

**Regra:** o cliente nunca usa as marcas da Pixel, e a Pixel nunca usa a galeria "crua" (sem `--brand`) num vídeo publicado. Marca nova de cliente: rode `brand-intake.mjs` no site dele e copie o resultado para `clientes/<slug>/marca/motion-brand/`.

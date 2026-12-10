# Fluxo · do briefing ao anúncio final

Trabalhe como agência: **uma fase por vez, e a próxima só começa depois da aprovação** da anterior. Não pule direto para o roteiro nem para o render. Cada fase termina com algo para o dono aprovar.

As regras de visual e som estão em `GUIA-MOTION.md`. Os comandos estão em `modelo/LEIA-ME.md`. Os comandos `node scripts/...` rodam de dentro da skill (`.claude/skills/motion-director` na raiz da Pixel Media).

**Fase 0, sempre:** `git pull`, leia `APRENDIZADOS.md`, escolha o mundo (Luz ou Grade, tabela no topo do `GUIA-MOTION.md`) e copie o modelo certo para `producao/videos/<aaaa-mm-dd>-<slug>/`. No mundo Grade, as fases de quiz (4) viram "material real": logo, fotos e clipes do cliente ou do portfólio; o ritmo é 120 BPM e o CTA é o WhatsApp.

| # | Fase | O que sai | Quem faz | Aprovação |
|---|---|---|---|---|
| 1 | **Briefing** | Público, momento, oferta, objetivo (Meta Ads, Cadastros, 9:16). Ex.: `exemplos/roteiro-angulo3.md` | Claude, com o plugin `ad-creative` (opcional) | O dono confirma |
| 2 | **Ângulo** | Uma dor ou uma entrada por vídeo. Para o Andromeda, mude o gancho, a abertura visual, as telas do quiz e a música | Claude, com `ad-creative` | O dono escolhe |
| 3 | **Roteiro** | 5 falas e a decupagem cena a cena (tempo, tela, movimento, voz, som) e o texto do anúncio | Claude, com `copywriting` (opcional) | "Aprovado" |
| 4 | **Telas do quiz** | PNGs reais (tela e tela respondida) de https://maufoy.github.io/pixel-co-site/quiz-trafego/ em 430 × 932 a 3x. Limpe o `sessionStorage` (`vm_estado`) e recarregue antes de cada captura | `agent-browser` | Entra junto com os styleframes |
| 5 | **Beat grid** | `beatgrid.json`: as cenas na batida, a 180 BPM, e cada efeito na sua batida. Rode `node scripts/beatgrid.mjs --project <pasta>` e, depois de aprovado, `--approved` | skill motion-director | Tabela aprovada |
| 6 | **Styleframes** | Um quadro de cada cena (`out/styleframes.png`) | motion-director (render e frames) | Visual aprovado |
| 7 | **Animatic** | `film/index.html` montado, com render e crítica: `render.mjs --round N` e depois `critique.mjs --round N` | motion-director | Movimento aprovado |
| 8 | **Voz** | 3 falas novas na voz clonada da conta (`text2speech_v2`, `elevenlabs`, 48 kHz), tratadas e coladas em `locucao/vo.wav` | Conector Higgsfield e ffmpeg | O dono ouve |
| 9 | **Música** | **Uma** faixa no ElevenLabs Music. Mais opções só se pedirem | Conector Higgsfield | O dono ouve |
| 10 | **Efeitos** | Epidemic Sound baixados para este vídeo e colocados com `ferramentas/colocar-efeitos.py` | Conector Higgsfield e Python | Entra junto com o final |
| 11 | **Crítica** | Notas de 1 a 10 em gancho, marca, movimento, leitura, ritmo e acabamento, todas em 8 ou mais: `critique.mjs --verdict` | motion-director | Interno |
| 12 | **Final** | `deliver.mjs` e depois `ferramentas/mixar.ps1`: MP4 1080 × 1920, 30fps, cerca de −14 LUFS | motion-director e ffmpeg | O dono aprova e sobe na Meta |

## Modelo e esforço no Codex

| Opção | Configuração | Impacto no trabalho |
|---|---|---|
| **Mais econômica** | **GPT-6 Luna · Baixo** | Adequada para adaptar um modelo aprovado com instruções claras, organizar os materiais, trocar textos e rodar comandos conhecidos. Se o vídeo pedir um ângulo novo ou ajustes finos no ritmo e na montagem, conte com mais direção e revisão manual. |
| **Melhor custo-benefício** | **GPT-6.2 Sol · Médio** | Padrão para um vídeo novo. Ajuda a transformar a ideia em briefing, ângulo e roteiro, mantendo a coerência entre cenas, movimento e som. Também dá mais margem para diagnosticar problemas de sincronização e render ao longo da produção. |

Use Luna quando as decisões criativas já estiverem tomadas e a execução seguir um modelo aprovado. Comece com Sol quando a peça ainda precisar de direção criativa ou tiver várias etapas que dependem umas das outras. Se surgir um problema complexo de animação, áudio ou render, suba o Sol para **Alto** nessa etapa e volte ao **Médio** depois.

Essas opções dizem respeito ao uso do Codex. Os créditos de ferramentas externas, como o Higgsfield, são contabilizados à parte. [Guia de seleção de modelos da OpenAI](https://developers.openai.com/api/docs/guides/model-selection)

## Ao entregar
- Escreva em `APRENDIZADOS.md` o que foi aprovado e o que foi reprovado neste vídeo. Copie o MP4 aprovado e o styleframe para `exemplos/` (mundo Grade: `exemplos/videos-ia/`).
- Diga que o som foi **medido**, não ouvido, se ninguém ouviu antes de mandar.
- Informe os créditos gastos no Higgsfield (falas, música, clone de voz) e os downloads de efeitos.
- Mande também o texto do anúncio: texto principal, título e botão "Saiba mais".

## Ângulos já feitos
| Ângulo | Gancho | Arquivo |
|---|---|---|
| 1 · O ponteiro | WhatsApp sem resposta | `exemplos/vendometro-angulo1-o-ponteiro.mp4` |
| 3 · Anúncio no escuro | R$ 500 em anúncio, quanto voltou? | `exemplos/vendometro-angulo3-anuncio-no-escuro.mp4` |
| 4 · Refém da indicação | Se ninguém te indicar, o mês fica vazio | `exemplos/vendometro-angulo4-refem-da-indicacao.mp4` |
| 6 | (roteiro em `exemplos/roteiro-angulo6.md`) | `exemplos/vendometro-angulo6-final.mp4` |

Ideias que ainda não viraram vídeo: guerra de preço, "já tem alguém cuidando". O ângulo 2 foi pulado porque repetia o 1.

## Vídeos em motion (mundo Grade) já feitos
Todos em `exemplos/videos-ia/`:

| Vídeo | Ideia | Duração |
|---|---|---|
| VSL | "Precisa postar vídeo para vender, mas não gosta de gravar?" O cartão de entrega enche e vira R$499 | 39s |
| VSL oferta | A mesma, com R$499 riscado por R$299 para os 10 primeiros | 45s |
| Isso vira isso | As peças soltas viram um vídeo rodando | 25s |
| Série por nicho (clínica, loja, imobiliária) | "Tem *clínica*?" + "Olha o que sai." | 17s |
| Conversa no WhatsApp | O pedido pelo WhatsApp (ver `05-conversa-whatsapp.mp4`) | 23s |
| A conta do vídeo | A conta fecha em R$499 | 22s |

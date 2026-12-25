# Guia de motion · anúncios em motion da Pixel Media

Este é o estilo de todos os anúncios em motion da Pixel: os do **Vendômetro** (ângulos 1, 3, 4 e 6) e os de **vídeos em motion** (VSL, VSL oferta, série por nicho, "isso vira isso", conversa no WhatsApp, a conta do vídeo). Com esta pasta, outro editor, em outro computador, faz vídeos novos com a mesma cara, o mesmo ritmo e o mesmo som.

Este arquivo é a **bíblia de estilo**. A instalação está em `INSTALAR.md`, e o processo fase a fase em `FLUXO.md`. A porta de entrada é o `LEIA-ME.md`. O que aprendemos a cada vídeo está em `APRENDIZADOS.md`: **leia antes de começar e escreva ao terminar.**

| Pasta | O que tem |
|---|---|
| `exemplos/` | Os anúncios aprovados, styleframes e roteiros. É a **régua de qualidade**: vídeo novo não pode sair abaixo deles |
| `exemplos/videos-ia/` | Os 8 anúncios de vídeos em motion aprovados (dez/2026), styleframes, briefing e roteiros |
| `modelo/` | Mundo **Luz**: o projeto do Vendômetro ângulo 3, pronto para copiar |
| `modelo-vsl/` | Mundo **Grade**: a VSL oferta (45s, com voz), pronta para copiar |
| `modelo-nicho/` | Mundo **Grade**, série por nicho: três filmes de 17s gerados de um só modelo (`ferramentas/gerar-filmes.py`) |
| `*/ferramentas/` | `colocar-efeitos.py` (encaixa os efeitos no tempo certo), `mixar.ps1` (mixa e gera o MP4 final) e, nos modelos novos, `gerar-beatgrid.py` |
| `brands/` | As marcas da Pixel para a skill `motion-director` (que mora em `.claude/skills/motion-director/`) |

---

## 0. Qual mundo usar

Os dois mundos são a mesma marca (papel, tinta, um toque de ouro, DM Sans ExtraBold, uma palavra em ouro por frase). Muda o fundo e o ritmo.

| | **Luz** (Vendômetro) | **Grade** (vídeos em motion, ofertas) |
|---|---|---|
| Quando | Produto com tela real para mostrar (quiz, painel) | Serviço com preço, portfólio, oferta direta |
| Fundo | Papel com brilhos quentes e feixes de luz dourada | Papel `#F3F1EE` com grade fina de 72px e pixels de ouro desfocados, do início ao fim; o escuro fica nos cartões e celulares |
| Ritmo | 180 BPM, 16,5s | 120 BPM (1 compasso = 2s), 17 a 45s |
| Música | Clean SaaS explainer | Clean SaaS explainer (VSL) ou groove brasileiro de violão (série) |
| CTA | Pílula "Fazer o teste grátis" | Pílula dourada "Chama no WhatsApp" com o ícone |
| Modelo | `modelo/` | `modelo-vsl/` ou `modelo-nicho/` |

Na dúvida, use a **Grade**: é o estilo mais recente e cobre qualquer oferta de serviço.

---

## 1. O visual (mundo Luz)

**A ideia:** papel claro, tinta quase preta e um toque de ouro, com profundidade de vidro e luz. É o mesmo mundo do quiz e da marca Pixel Media até 2026 (`marca/_arquivo-guia-2026/guia-da-marca.md`); a troca para a identidade nova está em `marca/rebranding-2027/plano-aplicacao.md`.

### Fundo
- Papel `#F8F7F6` com dois brilhos quentes, em gradiente radial: `#FBF4E4` no alto à direita e `#F3EBDC` embaixo à esquerda.
- Dois **feixes de luz dourada** desfocados (blur de 42px, inclinados 28° e 32°) atravessam a tela durante o filme inteiro, cada um num sentido. Eles costuram as cenas.
- Grão leve por cima de tudo (`md-grain`).
- **Noite** (só quando o roteiro pede): uma camada `#0A0909` com o centro em `#1b1814` apaga o fundo num corte seco. No drop ela some com um flash branco rápido.

### Cartões
- **Escuro**: gradiente `linear-gradient(160deg, #1d1b19, #0A0909)`, cantos de 40px, sombra longa e um brilho que passa por cima (sheen). É onde fica o Vendômetro.
- **Vidro claro** (`md-glass is-light`, cantos de 44px): é onde ficam o checklist e os cards de texto.
- **Telas do quiz**: 600 × 1133px, cantos de 48px, moldura branca de 10px e sombra quente.

### Texto
- Tudo em **DM Sans ExtraBold (800)**, espaçamento −0,025em, entrelinha 0,95 (classe `.k`).
- **A palavra que emociona vai em ouro**: `#A67C18` sobre papel (classe `.gold`) e `#E4C98C` sobre fundo escuro. É uma por frase. No vídeo não usamos a Newsreader Itálico: o destaque é só a cor.
- Tamanhos usados (tela de 1080 × 1920):

| Uso | Tamanho |
|---|---|
| Número do gancho ("R$ 500") | 210px |
| Linha forte ("no escuro") | 150px |
| Pergunta do gancho, CTA | 96 a 120px |
| Título de card | 58px |
| Itens do checklist | 40px |
| Mínimo | 32px, nunca abaixo |

- Cinzas de apoio: `#6B6B6B` (texto) e `#8C8984` ("/ 10", rótulos).
- **Zona segura:** texto entre 168px e 1330px de altura e a 76px das laterais. Embaixo ficam a legenda e os botões do Reels.
- Sem travessão (— ou –) no texto da tela.

### Produto real, sempre
- **Telas reais do quiz**, nunca desenhadas. Capture em 430 × 932 com escala 3x (agent-browser). Antes de cada captura, limpe o `sessionStorage` (chave `vm_estado`) e recarregue, senão a resposta anterior aparece. Salve dois PNGs por pergunta: a tela e a tela respondida.
- **O toque:** um círculo escuro com borda branca e um anel dourado que se abre. A câmera aproxima 1,32x exatamente na opção tocada (`transformOrigin` no ponto do toque) e a tela respondida aparece por crossfade.
- **O velocímetro** é o do próprio quiz: arco de 13 segmentos que acendem em ouro, desenhado em código (`buildGauge` no `index.html`). **A moeda** é o ícone do quiz (`shots/coin.png`).

---

## 1b. O visual (mundo Grade)

Medido nos 8 anúncios de vídeos em motion aprovados (`exemplos/videos-ia/`). O CSS de referência está em `modelo-vsl/film/index.html`.

### Fundo
- **Papel com grade:** base `#F3F1EE`, linhas de 2px em `rgba(10,9,9,.045)` a cada 72px e um brilho radial claro no alto (classe `.ground`). A grade é discreta: aparece, mas nunca compete com o texto.
- **Pixels de ouro fora de foco:** quadrados `#C4962A` de 150px (cantos 27px, blur 14px, opacidade .75) e 90px (cantos 16px, blur 9px) nos cantos da tela, entrando e saindo devagar. São o pixel do logo como profundidade. **De 2 a 4 por tela, sempre nas bordas**, nunca atrás do texto.
- **O fundo é sempre o papel com grade**, do gancho ao CTA. O contraste vem dos objetos: cartões escuros, celulares, telas de portfólio em azul-marinho ou Tinta. (Nos styleframes iniciais a abertura e o portfólio eram em Tinta; nos filmes aprovados isso saiu.)

### Abertura (série por nicho)
- Pergunta alinhada à esquerda, no meio da altura: "Tem *clínica*" na linha grande e "e não tem *tempo* de gravar *vídeo*?" embaixo, menor, com as palavras-chave em ouro. Embaixo, um traço ouro curto.
- No quadro 0 a pergunta já está na tela. Depois vem "Olha o que *sai*." sobre a tela do nicho.

### Cartões
- **Cartão branco:** `#fff`, cantos de 34px, sombra longa `0 50px 120px rgba(10,9,9,.18)` e um brilho (sheen) que passa quando assenta. É onde ficam o preço, o orçamento e o checklist.
- **Cartão escuro:** `#141211`, borda de 2px em ouro a 35%. É o editor e a "máquina" da Pixel trabalhando.
- **Celular:** 760 × 1250px, cantos de 86px, moldura Tinta de 22px e o mesmo contorno dourado. Clipes 1:1 e 4:5 entram como cartão de 380 × 500px, com moldura branca de 8px.
- **Etiqueta de nicho:** pílula Tinta com texto `#E4C98C`, 26px, caixa-alta espaçada (.1em). É a única caixa-alta do vídeo e existe só sobre os clipes do portfólio.
- **Check:** quadrado ouro de 56px, cantos 12px, com ✓ Tinta; o item ainda não feito é só o contorno `#C9C6C2`.

### Preço
- O número em DM Sans ExtraBold ouro, enorme (o "R$" pequeno e alto). Embaixo, uma faixa Tinta com a conta que convence ("menos de R$100 por vídeo").
- Preço riscado: um traço passa sobre o antigo, que encolhe e fica cinza, e o novo **carimba** em ouro no tempo da fala.
- Parcelamento sempre como "em até 3x no cartão", sem valor de parcela (tem juros).

### Texto
- O mesmo do mundo Luz (DM Sans ExtraBold, −0,025em, uma palavra em ouro por frase). Aqui o ouro sobre papel é o próprio `#C4962A`, em títulos de 150px. Abaixo de 96px, use `#A67C18`.
- **Fonte mono só dentro dos cartões que imitam sistema** (nome de arquivo, "5 vídeos em motion design", tempo da timeline): Consolas 700. Nunca em título nem em fala.
- Zona segura: o texto fica dentro da faixa central de 720 × 1200, nada nos 250px de baixo e nada colado na direita.

### CTA
- Pílula dourada `linear-gradient(180deg, #D9AE4B, #C4962A 60%, #A07820)` com texto Tinta 52px e o ícone do WhatsApp: **"Chama no WhatsApp"**. Acima, o logo "Pixel Media." Um cursor entra e clica, e o último segundo fica parado para servir de capa.
- É a mesma exceção do Vendômetro: o botão repete o que a pessoa vai tocar no anúncio.

---

## 2. O movimento

### Ritmo
- **180 BPM.** Uma batida (B) dura 0,333s. O filme tem 16,5s (12 compassos e uma sobra de 0,53s).
- Cinco cenas:

| Cena | Tempo | O que faz |
|---|---|---|
| 1 · Gancho | 0 a 2,67s | Título e produto já na tela no quadro 0 |
| 2 · Dor | 2,67 a 5,33s | O problema em uma imagem |
| 3 · O teste | 5,33 a 9,33s | Três telas reais do quiz, tocadas |
| 4 · Resultado (drop) | 9,33 a 13,33s | O momento assinatura e o checklist |
| 5 · CTA | 13,33 a 16,53s | Velocímetro, "Qual é a sua nota?" e o botão |

- **Mundo Grade: 120 BPM.** Uma batida dura 0,5s e um compasso, 2s. Toda troca de cena e todo texto entram numa batida; os momentos grandes (gancho, preço, CTA) caem no primeiro tempo do compasso. Duração pelo formato: série por nicho 17s, peças de um argumento 22 a 25s, VSL 39 a 45s. O beat grid sai de `ferramentas/gerar-beatgrid.py` do modelo.
- **O quadro 0 nunca é vazio:** a manchete e o produto já estão lá. É a miniatura e é o que para o dedo.
- Falas coladas, sem respiro: assim que uma termina, a próxima começa.

### Como o texto entra e sai
Todo texto é uma `.md-line`, com entrada (`data-in`) e saída (`data-out`) marcadas na batida, por exemplo `words@B6.2`.
- Entradas: `present` (já está na tela), `words` (palavra por palavra), `scale`, `slot` (número girando até travar), `wipe` (itens do checklist) e `line`.
- Saída: `blur`. A cena inteira sai com zoom e blur (`power3.in`, de 0,35 a 0,45s).

### Movimentos da casa (`md.js`)
- `MD.fly`: o cartão vem da profundidade (z de −700 a −1100) com `expo.out`.
- `MD.sweep`: brilho de luz que passa pelo cartão quando ele assenta.
- `MD.punch`: soco curto de escala na palavra ou no número.
- `MD.whip`: chicote de câmera entre cenas.
- `MD.stamp`: carimbo no resultado.
- `MD.cursor`: cursor que entra e clica no botão. O botão afunda e brilha.
- Nada flutua sem motivo: os cartões balançam de leve em 3D (`sine.inOut`), as moedas caem com quique (`back.out`).
- **Aleatório só com semente** (`MD.rand(n)`). Nunca use `Math.random` nem relógio: o render precisa sair igual toda vez.

### O momento assinatura (um por vídeo, no drop)
No ângulo 3, a luz volta com um flash, o "? / 10" gira e trava, o check dourado aparece e partículas de ouro explodem. No ângulo 1, o ponteiro sobe e trava em "? / 10". Todo vídeo novo tem **um** momento assim, sempre no drop (9,33s no Vendômetro).

No mundo Grade, o momento assinatura é escrito no `beatgrid.json` (campo `signature`) antes de animar. Os aprovados:
- **VSL:** o cartão de entrega enche até 100% e vira o preço R$499.
- **VSL oferta:** o R$499 é riscado e o R$299 carimba em ouro no "por" da fala.
- **Isso vira isso:** as peças soltas da mesa voam para o centro e viram um vídeo rodando, com flash dourado.
- **A conta do vídeo:** a conta fecha em R$499.

Uma ideia por vídeo, que dê para descrever numa frase. Se precisa de duas frases, são dois vídeos.

### Exceção ao guia da marca
O CTA usa o **botão dourado em pílula "Fazer o teste grátis"** e as pílulas "1 minuto" e "Grátis". O guia da marca proíbe botão em pílula nos posts, mas aqui o botão repete o do quiz: a pessoa clica no anúncio e vê o mesmo botão na página.

---

## 3. O som

### Voz
- **Voz clonada** no Higgsfield. A voz é da conta: cada conta clona a sua (veja `INSTALAR.md`, passo 6). Na conta do dono, a voz é "Minha voz estúdio (pt-BR)", id `a912e5cd-a574-4932-8915-d21cfa9e3ab0`, **que só funciona na conta dele**. Use o modelo `text2speech_v2` com a variante `elevenlabs` e `sample_rate` 48000. Custa cerca de 0,15 crédito por fala.
- Tratamento de cada fala (ffmpeg):
  ```
  silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-45dB,highpass=f=80,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=100:makeup=1.5
  ```
  e depois `atempo=1.15` para acelerar.
- As 5 falas vão coladas num `vo.wav` do tamanho do filme.
- **Nunca clone a voz de cliente** nem de outra pessoa sem autorização dela.

### Música
- ElevenLabs Music v2.5 no Higgsfield (`elevenlabs_music_v2_5`): instrumental, **peça 20s** (pedidos mais curtos voltam com só ~11s de música).
- **Estilo: clean, minimal, explainer de SaaS.** Pluck e marimba claros, kick suave, palmas e estalos, baixo quente e discreto, groove constante, sem tensão, sem build e sem drop (o drop do vídeo é feito pelo efeito de impacto). Música tensa ou eletrônica de baixo pesado foi testada no ângulo 3 e reprovada: não combina com a proposta de um teste rápido e amigável.
- Prompt aprovado: "Clean minimal SaaS explainer background music, bright and optimistic, light plucky synth and soft marimba melody, gentle claps and finger snaps, soft rounded kick, warm subtle bass, airy pads, modern tech product demo feel, steady upbeat groove at about 120 BPM from start to end with no tension, no build-up and no drop, stays consistent for the whole 20 seconds and keeps playing until the very end. Instrumental only, no vocals, light mix that leaves lots of room for a voiceover."
- **Segunda trilha aprovada (série por nicho, conta do vídeo, conversa no WhatsApp):** groove brasileiro, violão nylon em levada de bossa sobre house orgânico, 120 BPM. Leve, quente e local, sem perder o ar de produto. Use em peças curtas (17 a 25s) e de nicho. _O prompt exato não ficou salvo; quando gerar de novo, registre-o aqui._
- **Reprovado:** eletrônica tensa, grave pesado, riser e drop na música (o drop vem do efeito de impacto, não da trilha). Foi testado no Vendômetro ângulo 3 e no primeiro roteiro dos vídeos em motion, e trocado.
- Uma trilha aprovada pode ser reaproveitada em vídeos da mesma série (como a do nicho, nos três filmes). Fora da série, gere uma nova.
- **Gere uma faixa só.** Mais opções só se o cliente pedir. Cada faixa custa cerca de 2,5 créditos.

### Efeitos sonoros
- **Use a Epidemic Sound pelo Higgsfield** (`search_sound_effects`, ouvir com `preview_sound_effect`, baixar com `download_sound_effect` em `high`).
- Os efeitos sintéticos do `synth.mjs` soam infantis. **Não use.**
- **Licença:** cada download vale para uma faixa em um vídeo. Vídeo novo, download novo. Não reaproveite os arquivos de outro vídeo, e por isso eles não estão no `modelo/`.
- O que usamos no ângulo 3 (busque pelo nome):

| Papel | Efeito | Onde entra |
|---|---|---|
| Moedas caindo | "Coins, Drop On Concrete" | Gancho, quando a pilha cresce |
| Moeda engolida | "Coins, Drop On Top Of Cardboard Box 02" (só o primeiro toque) | Moedas entrando no velocímetro |
| Luz apagando | "Switch, Designed, Spotlight, Dramatic, Lever Pull" (primeiro 1,1s) | "no escuro" |
| Troca de cena | "Designed, Whoosh, Medium Transition" (pico em 0,885s) | O pico cai no corte |
| Toque | "UI Buttons, Simple, Select" | Cada toque no quiz e no botão |
| Drop | "Designed, Boom, Cinematic, Deep, Boom, Impact" (pico em 0,13s) | 9,33s |
| Brilho | "Magic, Shimmer … Short 02" | Partículas e brilho do botão |
| Pop | "Pops, Glass, UI" (só o primeiro pop) | Card e botão chegando |

- **O pico de cada efeito cai no quadro do evento.** O `colocar-efeitos.py` faz isso.

### Mixagem
Está pronta em `modelo/ferramentas/mixar.ps1`:
- a música tem fade no fim (de 15,6s até o final) e abaixa sozinha quando a voz entra (sidechain);
- cada faixa é nivelada antes de misturar: música em −18 LUFS, voz em −15 LUFS, efeitos −9 dB. A voz fica sempre na frente. Sem esse nivelamento, a música do ElevenLabs (que vem baixa, perto de −26 LUFS) sumia e os efeitos da Epidemic (que vêm altos) passavam por cima da voz;
- se a música for mais curta que o filme, ela repete. Ao gerar, peça 20s;
- volume final em −14 LUFS e limitador;
- no MP4 final, a trilha entra no lugar do áudio do render, com −1,8 dB. Fica em cerca de −14,4 LUFS, com pico de −1,8 dB.

Ouça o resultado antes de entregar: os números garantem o volume, não o gosto.

---

## 4. O processo (como agência, uma fase por vez)

Cada fase só começa depois que a anterior foi aprovada. Não pule direto para o roteiro.

1. **Briefing:** público, momento, oferta e objetivo. Na Meta Ads, o objetivo é Cadastros (Leads), em 9:16.
2. **Ângulo:** a dor, ou a entrada, deste vídeo. Para o Andromeda tratar como criativos diferentes, cada ângulo muda o gancho, a abertura visual, as telas do quiz e a música.
3. **Roteiro:** 5 falas e a decupagem cena a cena (veja `exemplos/roteiro-angulo3.md`).
4. **Styleframes:** um quadro de cada cena para aprovar o visual.
5. **Animatic:** o vídeo montado com a trilha provisória.
6. **Voz:** as 5 falas na voz clonada.
7. **Música:** uma faixa.
8. **Efeitos:** Epidemic Sound, colocados no tempo certo.
9. **Crítica:** gancho, marca, movimento, leitura, ritmo e acabamento, com nota de 1 a 10. Todos precisam ficar em 8 ou mais.
10. **Final:** MP4 1080 × 1920, 30fps, e os textos do anúncio (texto principal, título e botão "Saiba mais").

---

## 5. Como fazer um vídeo novo

O passo a passo está em `FLUXO.md` (que skill ou ferramenta roda em cada fase) e em `modelo/LEIA-ME.md` (os comandos). Com o Claude Code, basta pedir: "faz um anúncio novo em motion no estilo de marca/motion, mundo Grade, sobre X". O `CLAUDE.md` desta pasta passa as regras para ele.

**Onde o vídeo novo mora:** copie o modelo para `producao/videos/<aaaa-mm-dd>-<slug>/` (na raiz da Pixel Media). O kit em `marca/motion/` só muda quando uma regra nova é aprovada; ele nunca vira pasta de trabalho.

---

## 5b. Como a qualidade sobe com o tempo

O kit melhora a cada vídeo aprovado, nunca de uma vez:

1. **Antes de começar:** leia `APRENDIZADOS.md` e assista aos exemplos do mesmo mundo. O vídeo novo tem que empatar ou passar deles.
2. **Durante:** cada reprovação do dono vira uma linha em `APRENDIZADOS.md` na hora ("reprovado: X, porque Y; no lugar: Z"), não no fim.
3. **Ao aprovar:** copie o MP4 final e o styleframe para `exemplos/` e escreva em `APRENDIZADOS.md` o que deu certo.
4. **Quando um aprendizado se repetir em dois vídeos**, ele sobe para este guia como regra. Se mudar uma peça reaproveitável (cartão, botão, movimento), atualize também o modelo.
5. Mudou o kit? Registre no Git (veja `INSTALAR.md`). É assim que os outros computadores recebem a mesma versão.

---

## 6. Limites conhecidos
- A tela respondida do quiz aparece só uns 0,3s, por causa do ritmo de 180 BPM.
- A linha final fica uns 1,9s na tela, um pouco abaixo dos 2s recomendados.
- Na cópia da skill que está aqui, a galeria de "moves" (overlays prontos) não funciona. Os filmes funcionam.
- O `film/assets/md.js` do modelo tem uma correção na digitação (`data-pre`) que a skill original não tem. Use o do modelo (é o mesmo nos três modelos).
- Os clipes do portfólio em `modelo-vsl/film/assets/shots/` são peças de demonstração. Para um cliente real, troque pelo material dele, com autorização.
- A crítica da skill avisa que os filmes longos (VSL) têm muitas linhas num arquivo só. É só um aviso: o render sai certo.

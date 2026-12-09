# Regras para o Claude · anúncios em motion da Pixel Media

Você está fazendo anúncios em motion da Pixel Media, em um dos dois mundos: **Luz** (Vendômetro) ou **Grade** (vídeos em motion, ofertas). Antes de começar, leia `GUIA-MOTION.md` (o estilo), `APRENDIZADOS.md` (o que já foi aprovado e reprovado) e `FLUXO.md` (as fases). Se algo não estiver instalado, mande para o `INSTALAR.md`.

## Como trabalhar
- **Uma fase por vez, com aprovação.** Briefing, ângulo, roteiro, telas, beat grid, styleframes, animatic, voz, música, efeitos, crítica e final. Mostre o resultado de cada fase e espere o "aprovado". Não pule para o roteiro nem para o render.
- Comece todo vídeo novo copiando o modelo do mundo escolhido (`modelo/`, `modelo-vsl/` ou `modelo-nicho/`) para `producao/videos/<aaaa-mm-dd>-<slug>/` na raiz da Pixel Media. **Nunca trabalhe dentro de `marca/motion/`**: o kit só muda quando uma regra nova é aprovada.
- Use a skill `motion-director` para beat grid, render, crítica e entrega.
- **A régua são os exemplos.** Antes do final, compare o vídeo com os aprovados do mesmo mundo em `exemplos/`. Se estiver abaixo em gancho, acabamento ou ritmo, volte uma fase.
- Use **produto e material reais**: no Vendômetro, telas capturadas do quiz (https://maufoy.github.io/pixel-co-site/quiz-trafego/), nunca telas desenhadas; no mundo Grade, logo, fotos e clipes do cliente ou do portfólio.
- **Aprendizado na hora:** cada reprovação do dono vira uma linha em `APRENDIZADOS.md` no momento em que acontece. Ao aprovar o final, registre o que funcionou e copie o MP4 e o styleframe para `exemplos/`.

## Skills de design (impeccable e design-taste-frontend)
- **Não use nos filmes.** As duas são para páginas web; as regras delas (contraste de site, "fundo de grade é cara de IA", uma seção por tela) brigam com o GUIA-MOTION. Os filmes já têm a crítica da `motion-director`. O gancho automático da impeccable ignora `marca/motion/**`, `producao/videos/**`, `clientes/*/videos/**`, `**/film/**` e `**/styleframes/**` (`.impeccable/config.json`).
- **Use quando ajudam:** página de destino do anúncio, quiz, proposta e deck em HTML, prévia de carrossel. Se um vídeo precisar de uma página nova (como a do quiz), a página passa pela impeccable; o filme, não.

## Som
- **Uma música por anúncio** (ElevenLabs Music no Higgsfield, 20s). Gere mais opções só se pedirem. Estilo clean, minimal, explainer de SaaS, ou o groove brasileiro de violão da série por nicho; nunca tensão nem baixo pesado (detalhes no GUIA-MOTION.md). Salve o prompt da música no `beatgrid.md` do vídeo.
- **Efeitos da Epidemic Sound** (pelo Higgsfield), baixados de novo para cada vídeo. Não use os efeitos sintéticos do `synth.mjs`: soam infantis.
- Voz: a voz clonada **desta conta**, com `text2speech_v2`, variante `elevenlabs` e `sample_rate` 48000. Trate cada fala com a cadeia do guia, aplique `atempo=1.15` e cole as falas sem respiro.
  - ID da voz nesta conta: _(preencha depois de clonar; o ID do dono, `a912e5cd-a574-4932-8915-d21cfa9e3ab0`, só funciona na conta dele)_
- Volume final: cerca de −14 LUFS, com pico abaixo de −1 dBTP (`modelo/ferramentas/mixar.ps1`). Ao entregar, diga se o som foi só medido ou também ouvido.

## Texto
- Na tela, no roteiro e no anúncio: português do Brasil, frases curtas e simples, **sem travessão** (— ou –).
- Uma palavra em ouro por frase. Nada menor que 32px na tela. Dentro da zona segura (de 168px a 1330px de altura).

## Nunca
- Pedir senha, chave de API ou token no chat. Cada pessoa entra na própria conta pelas telas oficiais.
- Clonar a voz de clientes, ou de qualquer pessoa sem o consentimento dela.
- Reaproveitar efeitos da Epidemic Sound de outro vídeo.
- Gastar créditos com várias opções sem que peçam.

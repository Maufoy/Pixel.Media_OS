# Regras para o Claude · pasta do cliente

Esta pasta é de um **cliente** da Pixel Media (nome e dados em `00-ficha.md`). Tudo o que for produzido aqui leva **a marca do cliente**, não a da Pixel.

## Antes de qualquer peça
1. Leia `00-ficha.md` e `marca/guia.md`. Se o guia estiver vazio, pare e monte o guia com o fundador antes (logo, cores, fontes, voz, o que o cliente não quer).
2. Do guia da Pixel (`marca/guia-da-marca.md` na raiz), valem só as **regras de processo**: número real ou não mostra, escassez verdadeira, cliente só aparece com autorização, nada de rosto, fachada ou produto do cliente gerado por IA como se fosse real, uma fase por vez com aprovação. Cores, fontes, logo, André, palavras-chave do ManyChat e voz da Pixel **não** entram aqui.

## Onde cada coisa nasce
- **Anúncio:** `anuncios/AAAA-MM-DD-<campanha>/`. Comece pelo `estrategia/02-oferta.md`. Copy com `ad-creative` e `copywriting`; o pedido fala com o cliente final do cliente.
- **Post e carrossel:** `conteudo/AAAA-MM-DD-<slug>/` com a skill `time-de-conteudo`. Os agentes leem `marca/guia.md` desta pasta no lugar do guia da Pixel.
- **Vídeo em motion:** copie um modelo de `marca/motion/` (raiz) para `videos/AAAA-MM-DD-<slug>/` e troque a pasta `brand/` do vídeo pelo conteúdo de `marca/motion-brand/` desta pasta. Ritmo, som, fases, crítica e régua de qualidade seguem o `marca/motion/GUIA-MOTION.md`; cores, fontes e logo são do cliente.
- **Página, deck, estático em HTML:** `design/`, com `impeccable` (e `design-taste-frontend` em sites). Se o cliente tiver `design/DESIGN.md`, ele manda.
- **Relatório:** `relatorios/AAAA-MM.md`.

## Ao terminar
- Reprovações e acertos que valem para qualquer cliente vão para `marca/motion/APRENDIZADOS.md` (vídeo) ou para o guia da Pixel (processo). Os que só valem para este cliente vão para `marca/guia.md` desta pasta.
- Nada em `privado/` sai desta máquina nem entra no Git.

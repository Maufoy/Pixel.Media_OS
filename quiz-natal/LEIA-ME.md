# Quiz de Natal da Pixel Media

Destino dos anúncios (Meta e Google) desde 11/11/2026, no lugar do "diagnóstico grátis".

- **No ar:** https://maufoy.github.io/pixel-co-site/quiz-natal/
- **Código:** `index.html` (página inteira, sem build). Publicado na branch `gh-pages` do repositório `Maufoy/pixel-co-site`, pasta `quiz-natal/`.
- **Planilha de leads:** [Leads do Quiz de Natal · Pixel Media](https://docs.google.com/spreadsheets/d/1QuwrpwzwdLGSuJbW7VYkNHUcdI0BUdlsmLdZu8FuCOE/edit), aba **Leads**. Cada envio vira uma linha, com nome, @, link do WhatsApp, nicho, nota, as 6 respostas, a origem (UTM) e a coluna Status ("Novo").
- **Script que grava:** `apps-script.gs`, preso à planilha (Extensões > Apps Script), implantado como app da web. A URL fica em `sheetUrl`.
  - **Sem e-mail automático:** a versão com aviso por e-mail foi bloqueada pelo Google ("Erro 401: disabled_client", app não verificado pedindo permissão sensível). A versão atual só tem acesso à própria planilha. Você fica sabendo do lead pelo WhatsApp (quando a pessoa toca no botão) e pela planilha.
  - Se mudar o script: Implantar > Gerenciar implantações > editar > Nova versão. Assim a URL continua a mesma.
- As linhas 2 e 3 da planilha são testes de 13/11 (coluna Teste = sim). Pode apagar.

## Como funciona

1. Abertura → 7 perguntas de toque (nicho + 6 que pontuam 0, 1 ou 2). Depois de cada resposta, um cartão mostra o que ela significa para o Natal da loja.
2. Pede só **nome, @ do Instagram e WhatsApp**.
3. Mostra a nota (0 a 12), a faixa (no zero 0–4 · pela metade 5–8 · quase pronto 9–12), os 2 pontos mais fracos e a faixa ouro "Receber a oferta de Natal da minha loja", que leva ao WhatsApp com a mensagem pronta.

## Medição (pixel "Pixel Company", 4032135943586542, conta PIXEL.CO 01)

| Evento | Quando |
|---|---|
| PageView | abriu a página |
| QuizInicio (personalizado) | tocou na primeira resposta |
| QuizRespondido (personalizado) | terminou as perguntas (com nota e nicho) |
| **Lead** | enviou nome, @ e WhatsApp: **é a conversão da campanha** |
| Contact | tocou no botão do WhatsApp |

Eventos automáticos de clique estão desligados (`autoConfig false`) para o relatório mostrar só os eventos do quiz.

**Google Ads:** a tag já está pronta. Quando você criar a conversão "Lead do quiz", é só preencher `googleAds.id` (AW-…) e `leadLabel` no topo do `index.html`.

## Links dos anúncios (use UTM para saber qual anúncio trouxe o lead)

```
https://maufoy.github.io/pixel-co-site/quiz-natal/?utm_source=meta&utm_campaign=natal&utm_content=meta-N2
https://maufoy.github.io/pixel-co-site/quiz-natal/?utm_source=google&utm_campaign=natal&utm_content=google-pesquisa
```

`utm_content` usa o mesmo código do anúncio que vai para o CRM (ex.: `meta-N2`). Ele cai na planilha.
Para testar sem misturar com lead real, adicione `&teste=1`: a linha da planilha sai marcada como "Teste" e o e-mail chega com [TESTE] no assunto. O pixel ainda conta o evento.

## Para mudar

Tudo que muda está em `QUIZ_CFG`, no topo do `index.html`: pixel, WhatsApp, URL da planilha, Google Ads, data-limite e número de vagas. Os textos das perguntas e dos cartões ficam em `PERGUNTAS`. Depois de editar, copie o arquivo para `quiz-natal/` na branch `gh-pages` e publique.

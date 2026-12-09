# Reel: pare de digitar pra IA (Handy) · v2, aprovado

Câmera frontal do iPhone, na mão, uma tomada só. Conversa, como se você contasse isso pra um amigo que tem loja.
Corta só onde travar. O motion entra por cima depois (a tela do app, a voz virando texto, o número), então não precisa apontar nada nem mostrar o computador.

**Texto fixo em cima, o vídeo inteiro:**

> Pare de digitar pra IA

## O que falar (~45 a 50 s)

Para de digitar pra IA. Fala com ela.

Você pede um post de venda e vem aquela resposta genérica, e é porque você digitou duas linhas. Ninguém digita trinta linhas sobre o próprio negócio.

Falando, você conta. Sua loja, seu cliente, os três produtos que vendem de verdade, o que encalhou mês passado, tudo isso em mais ou menos um minuto.

Tem um app de graça chamado Handy. Você instala no computador, Windows ou Mac. Aperta um atalho, fala, e o texto cai direto na caixinha do Claude, ou num e-mail, no WhatsApp Web, onde você for digitar.

Ele funciona sem internet. Sua voz não sai do seu computador.

Quase 1,8 milhão de downloads, e custa zero.

Comenta VOZ que eu te mando o link. E para de digitar.

## Antes de gravar

- Instale o Handy (handy.computer) e teste falando em português. Se errar muito, troque o modelo de voz nas configurações antes de prometer no vídeo.
- "Comenta VOZ": alguém precisa mandar o link pra quem comentar (manual ou automação). Se não der, troque por "Salva esse vídeo pra instalar depois."

## Ganchos pontuados (em inglês, hookscore.py)

| Nota | Fórmula | Gancho (EN) |
|---|---|---|
| **85.8 STRONG** → 80.2 na versão curta usada | #2 Negative Command | Stop typing to ChatGPT. Talk to it. |
| 78.6 STRONG | #3 Nobody Tells You | Nobody tells you ChatGPT gives you weak answers because you typed two lines. |
| 65.2 OK | #23 The Statistic | This free app has almost two million downloads, and it means you never type to ChatGPT again. |
| 49.0 WEAK | #7 Wrong Way | You type two lines to ChatGPT and wonder why the answer is generic. |
| 43.5 WEAK | #5 Time Collapse | Typing a full brief to ChatGPT took me ten minutes. Talking it takes one. |

**Versão usada: "Stop typing to the AI. Talk to it." (80.2 STRONG).** Com Claude no lugar deu 83.2 e com ChatGPT 80.2. O avaliador não mede se o público conhece a marca, então "a IA" ficou no gancho (pega quem usa qualquer uma) e o Claude virou o exemplo da demonstração.

A versão curta perdeu "it's free" pra caber em 2,5 s (a longa levava 3,6 s, passou do limite de 3 s).

## Roteiro em inglês (o que foi pontuado)

```
Stop typing to the AI. Talk to it.
You ask it for a sales post and it comes back generic, and that's because you typed 2 lines.
Nobody types 30 lines about their business.
Talking, you do.
Your shop, your customer, the 3 products that actually sell, what flopped last month, all of it in about one minute.
There's a free app called Handy.
You put it on your computer, Windows or Mac.
Press a shortcut, talk, and the text drops right into the Claude box, or into an email, or WhatsApp Web, anywhere you'd type.
It runs offline.
Your voice never leaves your computer.
Almost 1.8 million downloads, zero cost.
Comment VOICE and I'll send you the link.
Then stop typing.
```

Checagens: gancho 80.2 STRONG · humanizador 100 PASS (EN; ritmo 100 também no PT) · 44,7 s em EN, ~50 s em PT a 165 palavras/min · o loop fecha em "stop typing" / "para de digitar".
O beats.py marca três falas acima de 4 s (a do post genérico, a da lista da loja e a do atalho). Elas ficam longas de propósito, pra soar como conversa; o motion troca o quadro no meio de cada uma.

## Os números e de onde vêm

- **~1,78 milhão de downloads** dos instaladores no GitHub (Mac 825 mil, Windows 627 mil, Linux 330 mil), consultado em 25/11/2026 pela API do GitHub. São downloads, não pessoas: atualizações também contam. "Milhões" não se sustenta; "quase 1,8 milhão" sim.
- **Grátis:** licença MIT, sem plano pago (o projeto vive de doações no GitHub Sponsors).
- **Sistemas:** Windows, macOS e Linux. Funciona offline, a transcrição é feita no próprio computador.

Fontes: [github.com/cjpais/Handy](https://github.com/cjpais/Handy) · [handy.computer](https://handy.computer) · [Better Stack: Handy offline](https://betterstack.com/community/guides/ai/handy-offline/)

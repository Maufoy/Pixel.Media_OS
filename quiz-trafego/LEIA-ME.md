# Vendômetro · teste grátis do funil de vendas

Isca dos anúncios de **Gestão de Tráfego** (Brasil todo).

- **No ar:** https://maufoy.github.io/pixel-co-site/quiz-trafego/ (pasta `quiz-trafego/` na branch gh-pages de Maufoy/pixel-co-site)
- **Promessa:** "Teste seu funil de vendas em 1 minuto. Grátis." No fim, a pessoa recebe uma nota de 0 a 10 num velocímetro (travado / pela metade / acelerado) e um plano na ordem, que vai para o WhatsApp dela junto com a mensagem.
- **Perguntas (13/11/2026, versão para dono de negócio):** 8 toques, 6 opções cada, em linguagem simples:
  - **Qualificam o lead, sem nota:** negócio, maior problema e quem cuida dos anúncios.
  - **Dão a nota de 0 a 10:** como te encontram, tempo de resposta, de 10 quantos compram, quem cria as fotos e vídeos, e verba. Cada resposta vale 2 (acelera), 1 (pela metade) ou 0 (trava).
  - **O plano:** começa pelo maior problema; cada item mostra o sintoma, o que precisa mudar e "A Pixel resolve".
- **Leads:** Planilha "Leads do Quiz de Natal · Pixel Media", aba **Leads Vendômetro**. O mesmo Apps Script atende os dois quizzes; o código está em `quiz-natal/apps-script.gs` (implantação versão 3, de 13/11/2026; a aba antiga "Leads Tráfego" ficou só com testes). O envio leva `quiz: "trafego"`.
- **Pixel** "Pixel Company" 4032135943586542:
  - PageView;
  - QuizInicio e QuizRespondido, com `quiz: "trafego"`;
  - **Lead**, com `content_name: "Vendômetro"`;
  - Contact, no clique do WhatsApp.

  Para otimizar só este quiz no Meta, crie uma conversão personalizada: evento Lead com a URL contendo `quiz-trafego`.
- **Testes:** abra com `?teste=1` e a linha sai marcada como teste. Nos anúncios, use `utm_content=<código do anúncio>`.

## Respostas e plano (versão 5, 13/11/2026)

- **Pedido do dono:** o plano não manda o lead fazer. Mostra o problema, mostra que existe caminho e mostra que a Pixel resolve com ele (delegar, relatório, oferta montada junto, roteiro dos vídeos), sem esconder que daria para fazer sozinho.
- **Cada ponto fraco vira um cartão em 3 partes:**
  - "O sintoma": o campo `d` de cada opção, escrito para aquela resposta;
  - "O que precisa mudar": o campo `cam` da pergunta;
  - "A Pixel resolve": o campo `pixel` da pergunta, num bloco escuro.
  - O que já está bom usa `forte` ("A Pixel leva mais longe"). O maior problema (DOR) tem os próprios `prob`, `d`, `cam` e `pixel`.
  - Desde a versão 6, cada parte tem uma frase só (cerca de 20 palavras).
- **Pergunta 6, "Quem cria as fotos e vídeos do seu negócio?"** (`conteudo`, entra na nota): Eu mesmo (1) · Alguém da loja (1) · Parente ou amigo (1) · Equipe de marketing própria (2) · Produtora ou agência (2) · Quase não posto (0). Mostra o nível do material e quem faz.
- **Pergunta 7, "Quem cuida dos seus anúncios hoje?"** (`quemcuida`, fora da nota): Eu mesmo · Alguém da loja ou da família · Gestor de tráfego da equipe · Gestor de tráfego autônomo · Uma agência · Ninguém, não anuncio. Mostra com quem a Pixel compete no tráfego. Os `id` não mudaram, então a planilha e a Central continuam recebendo. Só o nome da coluna ("Quem cuida do Instagram") ficou antigo, porque vem do Apps Script.
- **Bloco "Como a Pixel entra no seu negócio"** antes do convite: uma frase que muda conforme quem cuida (`ponte`) e 4 itens do serviço.
- Os textos passaram pela skill copy-editing. Capturas em `shots/v5/`.
- **Publicado em 13/11/2026** (gh-pages, commit 1e97cf3) e conferido no ar. Perguntas 6 e 7 separadas no commit 369281d, também conferido no ar.

## Versão 6: crítica de design e textos mais curtos (13/11/2026)

- **Como foi feita:** uma crítica com a skill impeccable, que deu nota 19/32. O relatório está em `.impeccable/critique/`. O dono escolheu corrigir os 5 problemas e os detalhes. Capturas em `shots/v6/`.
- **Resultado:**
  - o botão do WhatsApp aparece logo abaixo da nota;
  - no celular, uma barra fixa embaixo aparece depois da nota e some quando o convite chega;
  - só o cartão 01 abre sozinho;
  - os três botões levam ao mesmo WhatsApp, e o Contact conta uma vez só.
- **Voltar e atualizar:**
  - cada pergunta é um passo do histórico, então o voltar do celular volta uma pergunta;
  - as respostas ficam na `sessionStorage` da aba (`vm_estado`). Atualizar a página não perde nada;
  - depois do envio, atualizar mostra o resultado de novo sem mandar outro lead;
  - o formulário ganhou a seta de voltar.
- **Celular pequeno:**
  - em telas baixas (até 700px), o botão de começar vem antes do velocímetro;
  - ao escolher uma opção, a página rola para a folha não cobrir a opção tocada.
- **Formulário:**
  - a prévia virou uma faixa baixa;
  - o erro aparece ao sair do campo e some assim que a pessoa corrige;
  - acentos no @ são tirados sozinhos;
  - a borda dos campos ficou mais escura;
  - o Instagram continua obrigatório, por decisão do dono: sem Instagram, o lead não é qualificado.
- **Escala:**
  - um nome só para a escala, Acelera / Pela metade / Trava (o "Segura" saiu);
  - as faixas do velocímetro usam as cores da legenda;
  - as frases do resultado continuam "travado / pela metade / acelerado", e é esse valor que vai para a planilha.
- **Detalhes:**
  - as opções não escolhidas ficam cinza sem perder a leitura;
  - novos ícones para "Alguém da loja ou da família" e "Gestor de tráfego da equipe";
  - o painel do computador diz "ao vivo";
  - nenhuma palavra fica sozinha na última linha.
- **Publicado em 13/11/2026** (gh-pages, commit 1b908ae) e conferido no ar: quiz inteiro, sem lead enviado.
- **Ficou de fora:**
  - o og:description ainda promete "8 toques", mas na prática são 16;
  - o rótulo acima do título da abertura continua.

## Progresso só na barra (14/11/2026)

- **Pedido do dono:** nas perguntas, o progresso aparece só na barra de quadradinhos.
- **O que saiu:** o contador "01 / 08" do topo, o rótulo "Pergunta X" acima do título e o "Teste grátis" no topo da abertura, que repetia o "Vendômetro · teste grátis" ao lado do título.
- **Leitor de tela:** o texto "Pergunta 3 de 8" continua na página, escondido na tela (classe `so-leitor`).
- **O topo do formulário e do resultado** continua com "Quase lá" e "Seu plano".
- **Publicado em 14/11/2026** (gh-pages, commit a761ad8) e conferido no ar. Capturas em `shots/v7/`.

## Para mudar

- **Textos, perguntas e ilustrações:** ficam em `index.html`, nos blocos `NICHO`, `DOR`, `PONTUADAS`, `QUEM`, `ORDEM`, `FAIXAS` e `ICONES` (SVG desenhado no código, cores da marca).
- **Nome:** está em `QUIZ_CFG.nome` (Pixel e WhatsApp) e nos textos da abertura, do formulário e do resultado.
- **Publicar:** copie `index.html` para `quiz-trafego/` na gh-pages e dê push.

## Leads na Central (13/11/2026)

- **Formulário no fim do quiz:** nome, e-mail, WhatsApp e @ do Instagram. Todos obrigatórios; o consentimento cobre WhatsApp, ligação e e-mail.
- **Planilha:** a aba "Leads Vendômetro" ganhou a coluna "E-mail". O script está na versão 4, com a mesma URL.
- **Leitura protegida:** `GET <url do script>?token=<token>` devolve os leads em JSON, sem as linhas de teste (`&testes=1` inclui os testes). O token fica em `quiz-natal/.token-leitura`. Não publique esse arquivo e não cole o token em lugar nenhum.
- **Importador:** `python -I quiz-natal/importar-leads.py --saida quiz-natal/.importar` grava um arquivo por lead.
- **Tarefa agendada** "Importar leads do Vendômetro para a Central" (`importar-leads-vendometro`):
  - roda a cada hora, no minuto 4;
  - grava só os leads novos na coleção `quiz` da Central;
  - não mexe na etapa nem nas anotações dos leads que já estão lá;
  - só roda com o app do Claude aberto.
- **Central, aba "Leads do quiz":** funil Novo → Contatado → Em conversa → Qualificado → Call agendada → Proposta enviada → Fechado, mais Perdidos (7 etapas desde 13/11).
  - Para mover: arraste o cartão (computador) ou use as setas ‹ › (celular).
  - Ficha do lead: botões de WhatsApp, ligar, e-mail e Instagram, e todas as respostas.
  - Um lead fechado vai para a aba Clientes com o botão "Levar para Clientes".
  - Os leads novos aparecem também em "Para hoje", no Painel.

## Aviso no WhatsApp do dono (13/11/2026)

- **O que faz:** a cada lead do Vendômetro, o script da planilha manda uma mensagem pelo CallMeBot (gratuito, uso pessoal) com nome, negócio, nota, maior problema, verba, @, e-mail e o link `wa.me` para falar com o lead. Não leva link da Central, por escolha do dono.
- **Configuração:** fica nas Propriedades do script: `CALLMEBOT_APIKEY` (obrigatória, colada pelo dono) e `AVISO_TELEFONE` (opcional; o padrão é +5511940374318).
- **Testar:** rode `testarAviso` no editor. Se o aviso falhar, o lead continua salvo.
- **PAUSADO (13/11, pedido do dono):** a chave do CallMeBot dele está sem cota grátis ("0 messages left", pede assinatura). Não publique a versão 5 do script e não insista no CallMeBot sem o dono pedir. A alternativa grátis sugerida é notificação pelo app ntfy, com o link wa.me do lead.
- **Situação em 13/11:** o código está salvo no editor, mas a versão publicada continua a 4 (sem aviso). A versão 5 só vai ao ar depois que o dono colar a chave e autorizar o acesso a sites externos rodando `testarAviso`.
- **Fim do quiz:** em vez de "receber o plano no WhatsApp", convida para uma **sessão estratégica grátis** de 20 minutos. A mensagem pronta pede um horário.


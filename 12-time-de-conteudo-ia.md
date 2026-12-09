# 12 — Time de conteúdo com IA

A ideia veio do carrossel do @mobileeditingclub sobre marcas que montam um time de conteúdo inteiro com o Claude. Este arquivo não trata o post como referência de formato. Ele registra a **estratégia de produção** que o post descreve e como ela foi montada na Pixel.

---

## A estratégia, em 5 princípios

1. **Um agente por função, não uma IA para tudo.** Em vez de pedir "faz um post" para um assistente só, cada etapa tem um especialista: estrategista, diretor criativo, redator, diretor de IA e editor. Cada um faz uma coisa e faz bem.
2. **Todos no mesmo projeto, com o mesmo contexto.** O guia da marca, o público e o calendário ficam num lugar só e todos leem. É isso que mantém a peça consistente da pauta ao post final.
3. **Cada função constrói em cima da anterior.** O estrategista entrega um conceito; o diretor criativo transforma em direção visual; o redator escreve em cima da direção; o diretor de IA gera o que foi pedido; o editor monta. O contexto passa adiante sem ninguém precisar explicar de novo.
4. **Os arquivos saem organizados.** Os assets gerados são salvos na pasta certa, com nome padronizado.
5. **O humano revisa uma peça pronta.** O fundador não gerencia 5 ferramentas nem 5 pessoas; ele aprova, ajusta e publica.

**O ganho:** produzir mais peças com a mesma equipe, sem o gargalo de "quem vai pensar a pauta, escrever o roteiro e organizar tudo".

## O que a Pixel acrescentou

O post vende o processo como mais automático do que ele é. Para funcionar de verdade, a Pixel acrescentou 5 coisas:

| Acréscimo | Por quê |
|---|---|
| **2 pontos de aprovação:** a pauta, e os créditos antes de gerar imagem ou vídeo | O fundador decide o que vai ao ar e quanto gastar |
| **Metas numéricas da base de referências** em toda peça (duração, segundos por plano, palavras/min, rosto na tela, posição do CTA) | O editor confere cada peça contra os números que funcionaram (arquivo 11 e pasta `referencias/`) |
| **Placar que fecha o ciclo** (`producao/placar.md`) | O post original diz que o estrategista usa "a performance da marca". Aqui, o resultado de cada post é registrado 48h depois e o estrategista lê antes da próxima pauta |
| **Regras que nenhum agente quebra** (guia da marca) | Reality sem IA, número real ou não mostra, nenhum rosto de pessoa real gerado |
| **Modo semana** | O time planeja a semana inteira a partir do calendário (arquivo 10) e ajusta pelo placar |

---

## Como o time trabalha

```
           marca/guia-da-marca.md  +  arquivos 06–11  +  referencias/  +  producao/placar.md
                                    (contexto que todos leem)
                                              │
 pedido ─► ESTRATEGISTA ─► [aprovação 1: pauta] ─► DIRETOR CRIATIVO ─► REDATOR ─► DIRETOR DE IA (planeja)
            01-pauta.md                            02-direcao.md        03-roteiro.md  04-assets.md
                                                                                         │
                                                                     [aprovação 2: créditos]
                                                                                         │
                                                                         DIRETOR DE IA (gera) ─► EDITOR
                                                                              assets/            05-montagem.md
                                                                                                 legenda.srt
                                                                                                    │
                                     fundador grava, edita, publica ◄───────────────────────────────┘
                                                    │
                                    48h depois: resultado ─► producao/placar.md ─► próxima pauta
```

| Função | Lê | Entrega | O que continua humano |
|---|---|---|---|
| **Estrategista** | Guia, calendário (10), placar, pilares (06), formatos (09), base de referências | `01-pauta.md`: a ideia em uma frase, objetivo, molde, metas, 3 ângulos de gancho, palavra-chave, o que é real x apoio | Aprovar a pauta; responder o que só o fundador sabe |
| **Diretor criativo** | Guia, pauta, ficha de referência, as 10 leis | `02-direcao.md`: primeiro quadro, plano de cenas (GRAVAR / IA / TELA), ritmo, tipografia, final, **lista de gravação** | Aprovar o visual |
| **Redator** | Guia (voz), pauta, direção, ficha, banco de ganchos | `03-roteiro.md`: a conta de palavras, 3 ganchos, roteiro cronometrado, capa, legenda, mensagem do ManyChat | Ajustar a fala para soar como ele mesmo |
| **Diretor de IA** | Guia, pedidos da direção, roteiro | `04-assets.md` com prompts e custo; depois da aprovação, os arquivos em `assets/` | Aprovar os créditos; conferir a qualidade |
| **Editor** | Tudo acima + `assets/` + `brutos/` | `05-montagem.md` (mapa de edição para o CapCut ou tela a tela para o Canva, checagem das metas), `legenda.srt`, rascunho em vídeo quando houver material | Gravar, fazer o acabamento no CapCut/Canva e publicar |

---

## Como usar

Na pasta do projeto, no Claude Code:

| Para… | Digite |
|---|---|
| Produzir uma peça | `/time-de-conteudo Reel de vagas de Natal para sexta 20/11` |
| Planejar a semana | `/time-de-conteudo semana` |
| Registrar o resultado de um post | `/time-de-conteudo resultado vagas-de-natal` (e os números) |

Também funciona pedir em português normal ("produz o carrossel de case da ótica com o time de conteúdo").

**Depois que o time entrega:**
1. Grave a lista de gravação do `02-direcao.md` e coloque os arquivos em `producao/<peça>/brutos/`.
2. Se quiser, peça ao editor para rodar de novo: ele monta um rascunho em vídeo para conferir o ritmo.
3. Edite no CapCut (ou monte no Canva) seguindo o `05-montagem.md`.
4. Publique.
5. 48h depois, registre o resultado.

## Onde fica cada coisa

| Pasta / arquivo | O que é |
|---|---|
| `.claude/agents/` | Os 5 agentes (um arquivo por função: as instruções de cada um) |
| `.claude/skills/time-de-conteudo/` | O coordenador: chama os agentes na ordem e para nas aprovações |
| `marca/guia-da-marca.md` | O contexto compartilhado: voz, público, identidade visual, regras, palavras-chave ativas |
| `producao/AAAA-MM-DD-slug/` | Uma pasta por peça, com tudo o que o time produziu |
| `producao/placar.md` | O resultado de cada post publicado |

**Para mudar o comportamento do time**, edite o arquivo do agente (ex.: deixar o redator mais informal) ou o guia da marca (vale para todos).

---

## Limites (o que continua sendo trabalho de vocês)

- **Gravar e editar o vídeo final.** O time entrega o mapa de edição e a legenda; o acabamento no CapCut ainda é humano e ainda é o gargalo de qualidade.
- **O reality é 100% real.** O time escreve e organiza; a vida da agência é gravada de verdade.
- **Créditos da OpenArt:** cada imagem ou vídeo gerado custa créditos. O time sempre mostra o custo antes.
- **ManyChat:** a configuração das palavras-chave é manual. Palavra nova só entra no guia depois de configurada.
- **Publicar** é sempre do fundador.
- **A medir:** anote quanto tempo as 5 primeiras peças levam do pedido à publicação, para saber o ganho real.

## Antes da primeira peça

- [x] Identidade visual definida no `marca/guia-da-marca.md` (manual completo: https://claude.ai/artifact/LY9VqZHXk3cZzn4APa7f6G).
- [ ] Conferir as palavras-chave ativas no guia contra o que está configurado no ManyChat.
- [ ] Rodar uma peça de teste (sugestão: o Reel de vagas de Natal de sexta, 20/11, que já tem molde na ficha R07).

## Isso também é conteúdo (e produto)

- **Episódio da série:** "Montei um time de conteúdo com IA" já está no calendário (sábado, 14/11, Dia 9). Mostrar o que funcionou **e o que deu errado**: a honestidade é o diferencial da Pixel.
- **Capacidade:** se a produção fica mais rápida, cabem mais clientes por mês (mais vagas, mais margem; ver "Limite de capacidade" no arquivo 01). O mesmo time pode produzir conteúdo para clientes, com um guia da marca por cliente.

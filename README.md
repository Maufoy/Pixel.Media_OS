<div align="center">

# Pixel Media · Claude OS

**O sistema operacional da Pixel Media: marca, conteúdo, anúncios em motion, clientes e prospecção, prontos para trabalhar com o Claude Code em qualquer computador.**

`Claude Code` · `Motion design` · `HyperFrames` · `Meta Ads` · `Instagram` · `Marketing`

</div>

---

## O que é

A Pixel Media é uma agência de tráfego e conteúdo. Este repositório guarda **tudo o que faz o trabalho sair igual, com a mesma qualidade, em qualquer máquina**:

- a **marca** (guia, logos, elementos, personagem) e as regras que todo agente segue;
- o **kit de anúncios em motion**, com modelos prontos, exemplos aprovados e um registro do que cada vídeo ensinou;
- o **time de conteúdo com IA** (5 agentes) e as **skills** de marketing, Instagram e design;
- o **modelo de pasta de cliente**, para produzir vídeo, design, copy e anúncios na marca de cada cliente;
- a **estratégia comercial e editorial** da agência e o histórico do que foi produzido.

Abriu esta pasta no Claude Code, o Claude já sabe a marca, o processo e onde cada coisa fica.

## Produtos

| Produto | Para quem | Ficha |
|---|---|---|
| **Tráfego pago** | Dono de negócio que quer saber quanto custa cada venda | [trafego-pago.md](comercial/produtos/trafego-pago.md) |
| **Parceria de tráfego** | Produtoras e agências que vendem conteúdo e precisam de tráfego para os clientes delas | [parceria-trafego.md](comercial/produtos/parceria-trafego.md) |
| **Pixel Motion** | Negócio que precisa de vídeo e não quer gravar: 5 vídeos em 3 dias úteis | [pixel-motion.md](comercial/produtos/pixel-motion.md) |

Preços, ofertas ativas e promessas permitidas ficam **só** no [catálogo](comercial/produtos/LEIA-ME.md). Nenhum outro arquivo repete preço.

## Sumário

- [Produtos](#produtos)
- [Começar em um computador novo](#começar-em-um-computador-novo)
- [Como o repositório está organizado](#como-o-repositório-está-organizado)
- [Fluxos de trabalho](#fluxos-de-trabalho)
- [Skills e agentes](#skills-e-agentes)
- [O que fica fora do repositório](#o-que-fica-fora-do-repositório)
- [Regras que valem para tudo](#regras-que-valem-para-tudo)
- [Como contribuir](#como-contribuir)
- [Documentos da agência](#documentos-da-agência)

---

## Começar em um computador novo

**1. Programas** (Windows; no Mac, use `brew`)

```powershell
winget install Git.Git OpenJS.NodeJS.LTS Gyan.FFmpeg Python.Python.3.12
```

```powershell
python -m pip install numpy
```

```powershell
npm install -g agent-browser @anthropic-ai/claude-code
```

**2. Baixar o repositório** (fora de pastas sincronizadas como OneDrive ou Dropbox: elas corrompem a pasta `.git`)

```powershell
git clone https://github.com/Maufoy/Pixel.Media_OS.git "$env:USERPROFILE\Documents\Pixel Media"
```

**3. Kit de motion:** siga [`marca/motion/INSTALAR.md`](marca/motion/INSTALAR.md) (skill `motion-director`, HyperFrames, conta do Higgsfield, voz clonada). Termina com o `verificar.ps1` mostrando tudo OK.

**4. Abrir no Claude:** abra a pasta no app Claude (aba Code) ou rode `claude` dentro dela. Na primeira vez, aceite instalar os plugins que o projeto sugere (`watch` e `document-skills`, listados em `.claude/settings.json`). Faça login com a conta da Pixel: os plugins da organização (Instagram, copy, anúncios) vêm com ela.

**5. Antes de cada dia de trabalho:**

```powershell
git pull
```

---

## Como o repositório está organizado

```
Pixel Media/
├── README.md                  você está aqui
├── 01 … 14-*.md               estratégia: serviços, vendas, social media, formatos, time de IA, roteiros
├── marca/                     identidade da Pixel
│   ├── guia-da-marca.md       a fonte da verdade: voz, cores, letra, regras (todo agente lê); versão visual em .pdf
│   ├── 2027/                  identidade nova: logos, perfil e modelos de post, carrossel e stories
│   ├── logo/ padroes/ elementos/ personagem/ whatsapp/   (logo, padroes e elementos são da identidade antiga)
│   └── motion/                kit de anúncios em motion (modelos, exemplos, guia, aprendizados)
├── comercial/
│   └── produtos/              o catálogo: o que vendemos, preços, ofertas ativas e promessas
├── clientes/                  uma pasta por cliente, criada a partir de clientes/_modelo/
├── producao/                  peças da própria Pixel: carrosséis, reels, anúncios, placar
├── propostas/                 decks e propostas comerciais
├── prospeccao/                busca de lojas, escrita de abordagens, ferramentas
├── referencias/               fichas de referência com moldes prontos
├── competitor-profiles/       perfis de concorrentes
├── interface/                 Central Pixel Media e mapa do projeto (HTML)
├── quiz-natal/ quiz-trafego/  os quizzes que captam leads
├── software/                  sistemas próprios, cada um com repositório separado
└── .claude/                   skills, agentes e configurações do Claude Code
```

---

## Fluxos de trabalho

Peça em português, do jeito que falaria com alguém do time. O Claude encontra o fluxo certo.

### Post, carrossel ou reel da Pixel
> "Usa o time de conteúdo para o carrossel de terça sobre custo por venda."

A skill `time-de-conteudo` chama os 5 agentes em ordem (estrategista → diretor criativo → redator → diretor de IA → editor). Cada um escreve um arquivo na pasta da peça em `producao/AAAA-MM-DD-slug/`, com aprovação do fundador entre as etapas.

### Anúncio em motion
> "Faz um anúncio novo em motion, mundo Grade, vendendo a gestão de tráfego."

Tudo em [`marca/motion/`](marca/motion/LEIA-ME.md). Dois estilos aprovados: **Luz** (Vendômetro) e **Grade** (vídeos em motion, ofertas). O vídeo nasce de um modelo copiado para `producao/videos/AAAA-MM-DD-slug/` e passa por 12 fases com aprovação: briefing, ângulo, roteiro, beat grid, styleframes, animatic, voz, música, efeitos, crítica e final. Os vídeos em `marca/motion/exemplos/` são a régua: nada sai abaixo deles.

### Cliente novo
> "Fechamos com a Ótica X. Cria a pasta dela."

Copie [`clientes/_modelo/`](clientes/_modelo/LEIA-ME.md) para `clientes/<slug>/` e preencha a ficha e o guia da marca do cliente antes de produzir. A partir daí, agentes, kit de motion e skills de design usam **a marca do cliente**, e do guia da Pixel ficam só as regras de processo.

### Prospecção
> "Monta o mural de lojas de Santana e escreve os directs das 5 primeiras."

Ferramentas e guia de escrita em [`prospeccao/`](prospeccao/). Os leads encontrados ficam só na máquina (veja abaixo).

### Página, deck ou proposta
> "Faz a proposta da Ótica X em imagens para o direct."

Decks em `propostas/` seguem o sistema do guia da marca (seção Propostas). Páginas e HTML passam pelas skills de design (`impeccable`, `design-taste-frontend`); os filmes de motion não (a regra está em `marca/motion/CLAUDE.md`).

---

## Skills e agentes

| Onde | O que tem | Como chega |
|---|---|---|
| `.claude/agents/` | Time de conteúdo: estrategista, diretor criativo, redator, diretor de IA, editor | Com o repositório |
| `.claude/skills/` | ~55 skills de marketing (copy, anúncios, CRO, SEO, cold email, prospecção…), `time-de-conteudo`, `impeccable` | Com o repositório |
| `.claude/skills/motion-director/` | `motion-director` (monta, renderiza e critica os vídeos) e a galeria de movimentos | Já vem com o repositório |
| Plugins do projeto | `watch` (assistir vídeos), `document-skills` (pdf, docx, pptx, xlsx) | O Claude Code oferece ao abrir a pasta |
| Conta da Pixel no Claude | Plugins da organização (Instagram, copy, anúncios, edição de reels) | Login com a conta |
| Skills de usuário | `ig-*` (Instagram), `carousels-on-steroids`, `design-taste-frontend`, `amethyst` | Por enquanto, copiar para `~/.claude/skills/` (vão entrar no repositório) |

O gancho automático da `impeccable` revisa HTML e CSS ao editar, mas ignora os filmes de motion (`.impeccable/config.json`).

---

## O que fica fora do repositório

Definido no [`.gitignore`](.gitignore). Nada disso deve ser adicionado à mão.

| Fica fora | Por quê | Onde fica |
|---|---|---|
| `.env`, tokens, `settings.local.json` | Segredos e configurações pessoais | Só na máquina; acessos no gerenciador de senhas |
| Leads, CRM, imports do quiz, `clientes/*/privado/` | Dados pessoais | Só na máquina |
| Vídeos, áudios, `.pcraft` e imagens de `producao/` e dos clientes | Pesados e substituíveis | Backup à parte (HD externo ou nuvem) |
| Renders, críticas e locuções do kit de motion | Gerados de novo a cada vídeo | — |
| `software/*` | Cada sistema tem o próprio repositório e acesso | Veja [`software/LEIA-ME.md`](software/LEIA-ME.md) |

Os **exemplos aprovados** de vídeo (`marca/motion/exemplos/`) entram de propósito: são a referência de qualidade.

---

## Regras que valem para tudo

Resumo do [guia da marca](marca/guia-da-marca.md). Em caso de dúvida, o guia manda.

1. **Número real ou não mostra.** Nunca inventar resultado, depoimento ou print.
2. **Escassez verdadeira.** Vagas saem da capacidade de produção; anúncio de vagas é pausado quando elas acabam.
3. **Cliente só aparece com autorização.** Rosto, fachada e produto de cliente nunca são gerados por IA como se fossem reais.
4. **Uma fase por vez, com aprovação.** Ninguém pula do briefing para o render.
5. **Fala com quem contrata:** dono ou gerente de marketing, nunca o gestor de tráfego.

---

## Como contribuir

- **Uma mudança, um commit**, com mensagem em português que diga o porquê: `motion: CTA do WhatsApp vira regra do mundo Grade`.
- **Regra nova de marca** entra em `marca/guia-da-marca.md`; de vídeo, primeiro em `marca/motion/APRENDIZADOS.md` e, quando se repetir em dois vídeos, no `GUIA-MOTION.md`.
- **Vídeo aprovado** vai para `marca/motion/exemplos/` com o styleframe.
- `git pull` antes de começar, `git push` ao terminar.

---

## Documentos da agência

| Documento | Conteúdo |
|---|---|
| [00-plano-fim-de-ano-2026.md](00-plano-fim-de-ano-2026.md) | Plano comercial de fim de ano, princípios, decisões e o índice original com os links da Central, do mapa e das apresentações |
| [01-servicos-e-pacotes.md](01-servicos-e-pacotes.md) | Pacotes, preços, extras, conta de margem |
| [02-estrutura-de-vendas.md](02-estrutura-de-vendas.md) | Funil, canais, Raio-X, follow-up, rotina |
| [03-scripts-e-proposta.md](03-scripts-e-proposta.md) | Scripts de DM, WhatsApp e visita, objeções, proposta |
| [06-social-media-estrategia.md](06-social-media-estrategia.md) | Públicos, pilares, mix, frequência, métricas |
| [07-serie-agencia-do-zero.md](07-serie-agencia-do-zero.md) | A série documentada, regras e placar |
| [09-formatos-e-roteiros.md](09-formatos-e-roteiros.md) | Formatos, ganchos e roteiros prontos |
| [11-analise-de-referencias.md](11-analise-de-referencias.md) | Leis de edição e a fórmula Pixel |
| [12-time-de-conteudo-ia.md](12-time-de-conteudo-ia.md) | Como o time de conteúdo com IA funciona |
| [13-anuncios-da-pixel.md](13-anuncios-da-pixel.md) | Os anúncios da própria Pixel |
| [14-banco-de-roteiros.md](14-banco-de-roteiros.md) | Banco de roteiros por pilar |
| [marca/guia-da-marca.md](marca/guia-da-marca.md) | A marca: a fonte da verdade |
| [marca/motion/LEIA-ME.md](marca/motion/LEIA-ME.md) | O kit de anúncios em motion |
| [producao/placar.md](producao/placar.md) | Resultado de cada post publicado |

<div align="center">

---

Repositório privado da Pixel Media. Uso interno.

</div>

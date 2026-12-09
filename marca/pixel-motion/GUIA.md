# Pixel Motion · guia da sub-marca

Aprovado pelo fundador em 09/12/2026. Produto, preço e promessas: só em `comercial/produtos/pixel-motion.md`.

**A ideia:** o Pixel Motion mora numa **sala de edição**. Tudo parece um editor de vídeo: timeline, clipes, agulha, alças de seleção. Divertido sem ser infantil, rápido sem perder o ar premium. É um mundo **só deste produto**: não muda os mundos Luz e Grade (`marca/motion/`) nem as outras peças da Pixel.

## Logo (`logo/`)
- **[Pixel Motion.]**: DM Sans Bold em curvas, com o pixel ouro como ponto final (igual ao da Pixel Media) e as **alças de corte** ouro em volta, como as pontas de um clipe na timeline.
- `pixel-motion-logo-cor.svg` em Papel ou branco · `pixel-motion-logo-negativo.svg` em Tinta e nos escuros marrons.
- **Ícone: a agulha** (a cabeça é o pixel da Pixel) passando por três clipes nas cores das trilhas, num quadrado de cantos 22%. `pixel-motion-icone.svg` (fundo #15100C, agulha ouro) é a referência; `pixel-motion-icone-claro.svg` (fundo Papel com borda fina, agulha ouro escuro) para fundos claros. Uso: foto de perfil, favicon, marca d'água da prévia.
- Para refazer: `python ferramentas/gerar-logo.py "<DMSans-VariableFont_opsz,wght.ttf>"`. Nunca redesenhar à mão nem trocar a fonte.
- As alças são sempre ouro. Nunca separar "Pixel" de "Motion" nem escrever junto.

## Cores
As da Pixel (Papel #F8F7F6, Tinta #0A0909, ouros) e os escuros marrons dos decks (#2A2018 → #15100C, painel #211913). **Novas, só nas trilhas da timeline**, como etiquetas de editor:

| Trilha | Cor |
|---|---|
| lilás | #8E82D6 |
| azul | #5B8DEF |
| rosa | #D9719A |
| ouro | #C4962A, reservado para dinheiro e decisão (preço, botão, vídeo finalizado) |

Elas nunca viram fundo, título ou botão. Nada de verde, neon ou arco-íris.

## Tipografia
A da marca. Font mixing: **uma palavra por título**, a que carrega a emoção, em Newsreader Itálico a 110%, ouro escuro #A07820 no Papel e ouro #C4962A na Tinta ("5 vídeos sem *gravar*."). Nunca em nome de marca, texto corrido ou número. Tempos e rótulos do editor (00:12, Passo 1 de 5) em DM Sans Rótulo com números tabulares.

## Elementos
- **Timeline:** trilhas com clipes coloridos de cantos 6px. É a moldura das peças.
- **Agulha:** linha ouro vertical com a cabeça em pixel. Mostra o progresso, corta clipes e costura as cenas.
- **Alças de seleção:** moldura fina com quatro quadradinhos nos cantos em volta da palavra em Newsreader. Estala quando o título chega.
- **Cursor:** a setinha do mouse, como personagem que clica (no botão, numa palavra).
- **Painéis do editor** (biblioteca de mídia, camadas, propriedades, janela de exportar) servem de cartões.
- No máximo um "momento grande" por tela ou seção. O resto fica parado e limpo.

## Movimento
Estudo completo das 5 referências em `referencias-movimento.md` (resumo aqui):
- Entra rápido e freia devagar (`cubic-bezier(.16,1,.3,1)`), 0,25 a 0,6s. Saída em chicote (`cubic-bezier(.7,0,.84,0)`) com desfoque de movimento. Troca de cena `cubic-bezier(.87,0,.13,1)`.
- A câmera nunca para de todo: deriva e zoom lentos. Segue o objeto em vez de cortar.
- Morfos de forma (ponto vira timeline, cartão vira ícone), preço que gira e trava, pílulas que deslizam.
- **Som (vídeos):** whoosh em toda troca, tique ou clique por evento, silêncio curto antes do impacto. Sons do Epidemic, como no kit.
- Não copiar das referências: neon, emoji, fogo, as cores delas.

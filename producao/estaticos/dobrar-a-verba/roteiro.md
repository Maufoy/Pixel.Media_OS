# Dobrar a verba não dobra as vendas (estático)

**Data:** 16/11/2026, 12h · **Pilar:** S · Sem milagre · **Etapa:** Topo · **Formato:** estático 1080 × 1350, foto OpenArt + texto em código
**Pedido:** "Peça o custo por venda antes de dobrar." Na legenda, o post fecha com envio para o sócio. Não usa palavra-chave.
**Status:** postado (16/11)

**Big idea:** quando a verba sobe, o Meta passa a mostrar o anúncio para quem tem menos chance de comprar, e cada venda fica mais cara. O número que decide o aumento é o custo por venda.

**Por que estático:** é uma frase e uma conta que se leem em 2 segundos. É o tipo de post que o dono manda para o sócio quando o assunto é aumentar o anúncio.

## Texto da arte

- **Título:** Dobrar a verba / não dobra as / *vendas*.
- **Apoio (6 linhas curtas, à esquerda):** Com mais verba, o Meta passa a mostrar o anúncio para quem tem menos chance de comprar.
- **Recibo (conta de exemplo, impressa sobre o papel da foto):**
  - EXEMPLO
  - Semana 1: Verba R$ 500 · Vendas 4 · Custo/venda R$ 125
  - Semana 2: Verba R$ 1.000 · Vendas 6 (não 8) · Custo/venda **R$ 167**, circulado à mão em ouro
- **Pedido (pé, 2 linhas, com seta ouro):** Peça o custo por venda / antes de dobrar. →

## Especificação visual

- **Direção:** referências do Pinterest (8AM, START21): fundo claro, título enorme, um objeto real como protagonista, pedido discreto. Sem faixa dourada.
- **Foto (OpenArt):** GPT Image 2.5 Sunburst, 4:5, 2k, qualidade alta (40 créditos). Teste anterior em 1k, média (10 créditos). Arquivos em `openart/`.
  > Editorial product photograph, 4:5 vertical. A long blank thermal paper receipt held at the top by a satin antique-gold binder clip, hanging perfectly straight and frontal against a warm off-white seamless studio wall (#F8F7F6). The receipt sits in the lower-right half of the frame, slightly curled at the bottom edge, with a crisp soft shadow falling to the right. Natural window light from the left, subtle paper texture. The receipt paper is completely blank, no printing at all. The whole top half and the left side of the frame are empty wall, clean negative space for a headline. Minimal, calm, high-end, warm neutral tones. No text, no numbers, no logos, no people, no other objects.
- **Composição:** a foto cobre o post inteiro. Logo colorido no topo à esquerda. Título DM Sans ExtraBold 128 px, *vendas* em Newsreader Itálico Ouro escuro. Os números do recibo são escritos em código (modo multiply, para parecerem impressos), com DM Sans.
- **Produção:** projeto `~/carousels-on-steroids/motion/estaticos/` (post 2, `S1A` em `src/03-slides.js`, foto em `assets/fotoA.png`). Exportar:
  `python build.py && node tools/capture.mjs png renders "2:5"` → `renders/arte-02.png`.
- **Versões descartadas:** recibo desenhado em código (`previa.png`) e mãos segurando o recibo (`previa-foto-B.png`).

## Legenda

```
Dobrar a verba quase nunca dobra as vendas.

Uma conta de exemplo: com R$ 500 na semana, o anúncio trouxe 4 vendas (R$ 125 cada). Com R$ 1.000, trouxe 6, não 8. Cada venda passou a custar R$ 167.

Isso acontece porque o Meta (o sistema de anúncios do Instagram e do Facebook) mostra o anúncio primeiro para quem tem mais chance de comprar. Quando a verba sobe, ele precisa achar mais gente e passa a mostrar para quem tem menos chance.

Dá para crescer, sim. Só que o aumento precisa olhar um número: o custo por venda (a verba dividida pelas vendas que o anúncio trouxe).

Antes de dobrar, peça o custo por venda de cada semana. Se ele disparou no último aumento, o que falta não é verba.

Manda pro sócio que quer dobrar o anúncio.
```

## Notas

- Os números são uma conta de exemplo (está escrito "EXEMPLO" no recibo e "Uma conta de exemplo" na legenda), não resultado de cliente.
- O título diz "não dobra" como regra geral. A legenda usa "quase nunca" para não prometer o que não dá para garantir.
- O custo por venda só existe se alguém anota de qual anúncio veio cada venda. Isso conversa com o carrossel L5 ("O lead de R$ 5 saiu mais caro").

# Base da marca 2027

Arquivos prontos da identidade nova. As regras estão em `marca/guia-da-marca.md`.

| Pasta | O que tem |
|---|---|
| `logo/` | Símbolo e logo com o nome, em SVG e PNG transparente: `fundo-claro`, `fundo-escuro`, `fundo-azul`, `uma-cor-grafite` e `uma-cor-branco` |
| `perfil/` | `avatar.png` (Instagram e WhatsApp) e quatro capas de destaque: anúncios, vídeos, números e dúvidas |
| `modelos/` | Post, carrossel 1B e stories em tamanho real; exemplos exportados em `modelos/png/` |
| `photocraft/` | Os mesmos modelos para editar no PhotoCraft: `posts`, `carrossel` e `stories`, uma prancheta por tela |
| `fotos-novas.md` | Lista de fotos para o André fazer |

## Editar no PhotoCraft
- Salve uma cópia com outro nome antes de mexer, para o modelo continuar limpo.
- Texto, bloco de cor, pixel, logo e foto ficam em camadas separadas. No post e no story, a foto está presa ao "Recorte da foto": troque a imagem e o corte continua.
- Para gerar o arquivo editável de uma página nova: `python photocraft.py modelos/minha-peca.html saida.pcraft`. Ele nunca grava por cima de um arquivo que já existe.
- A página nova precisa carregar `camadas.js`, como nos três modelos.

## Fazer uma peça nova
1. Crie uma página dentro de `modelos/`, copiando `posts.html`, `carrossel.html` ou `stories.html`, e troque textos, cores e fotos.
2. Exporte: `python exportar.py modelos/minha-peca.html ../../producao/pasta-da-peca/telas`.
3. Se aparecer **ATENÇÃO**, algum texto saiu da área segura ou bateu em outro. Ajuste antes de usar.

- **Fotos dos modelos são exemplos.** Peça nova pede imagem nova.
- **Cores:** `AZ` azul, `GE` gelo, `CL` gelo claro, `NO` azul-noite. O texto e o pixel se ajustam sozinhos.
- **Story:** o Instagram cobre o topo e o rodapé; o texto fica entre 250 e 1600 px.
- Os modelos usam `marca/rebranding-2027/pecas/` (kit.js, pc.js, c2.js, ic3.js, glass.js). Não apagar essa pasta.
- A letra Archivo vem da internet na hora de exportar. Sem conexão, sai com outra letra.

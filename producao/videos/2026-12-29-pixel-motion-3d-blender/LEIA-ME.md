# Pixel Motion 3D · "Não olhe para o pixel" (Blender)

Filme vertical de 21s (1080 × 1920, 30 fps), feito inteiro por um script Python. Situação: **aguardando aprovação do fundador**.

**A ideia:** o pixel dourado da marca atravessa o filme inteiro e, no fim, pousa como o ponto final da logo Pixel Motion.

**Referência:** Reel do @kinevo.studio (29/12/2026). Aproveitamos a estrutura (gancho de proibição e um objeto guia). Texto, cores, cenas e modelos são da Pixel.

## Como abrir
1. Instale o Blender 4.5 LTS ou mais novo.
2. Deixe a pasta `assets` ao lado do `pixel_motion_3d.py`.
3. Abra um arquivo **novo** (o script apaga a cena que estiver aberta), vá na aba **Scripting**, clique em **Open**, escolha o script e aperte **Run** (Alt+P).
4. Barra de espaço toca a prévia. **Ctrl+F12** renderiza em `render/pixel-motion-3d.mp4`.

Pelo terminal, para gerar um `.blend`:

    blender -b --factory-startup -P pixel_motion_3d.py -- --salvar filme.blend

## O que mudar (topo do script)
| Quero | Mudo |
|---|---|
| Outro texto | `T_GANCHO`, `T_PIADA`, `T_MOTION`, `T_MARCA`, `T_OFERTA`, `T_PRAZO`, `T_BOTAO` |
| Vídeos de um cliente | `VIDEOS` (arquivo, proporção, cor de fundo, cor da luz) e os arquivos em `assets/` |
| Testar rápido | `ESCALA_RENDER = 50` e `AMOSTRAS = 32` |
| Acabamento mais realista | `MOTOR = "CYCLES"` (bem mais lento) |

## Roteiro
| Tempo | Na tela | Movimento |
|---|---|---|
| 0 a 2,6s | Não olhe para o *pixel.* | O pixel passeia em volta da frase, toma impulso e a atravessa |
| 2,6 a 5s | Olhou, *né?* | As letras voam. O pixel fica parado e dá um pulinho de quem foi pego |
| 5 a 9,5s | Isso é *motion.* | O pixel vira a cabeça da agulha e levanta os clipes da timeline |
| 9,5 a 15s | Agora, com a *sua* marca. | O celular gira e cada volta mostra outra marca; a luz do cenário acompanha |
| 15 a 17,5s | 5 vídeos sem *gravar.* | O pixel quica e cinco vídeos aparecem, um por toque |
| 17,5 a 21s | [Pixel Motion.] · Prontos em 3 dias úteis. · Chama no WhatsApp | O pixel pousa como o ponto da logo, as alças fecham e o cursor clica |

## Pendências
- **Som:** o filme sai mudo. Pelo kit: uma música, com whoosh nas trocas (4,6s · 9,5s · 14,5s · 17,2s) e impacto em 2,6s e 18,4s.
- **Vídeos do celular:** são as peças de demonstração do kit (clínica, loja e imobiliária). Para um cliente real, troque pelo material dele, com autorização.
- **Preço:** ficou de fora de propósito. Assim o filme continua valendo quando a oferta mudar.

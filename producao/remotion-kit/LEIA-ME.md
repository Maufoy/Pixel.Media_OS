# Kit de Efeitos Remotion · Fábrica de Motion

Projeto Remotion separado do kit HyperFrames (`marca/motion/`). Cada efeito é um arquivo em `src/` e vira uma composição em `src/Root.tsx`.

| ID | Efeito | Formato |
|---|---|---|
| E001 | Contador de dinheiro (Números) | 1080×1080 · 30 fps · 5 s (150 frames), em loop |
| E001-Reels | O mesmo, em 9:16 para Reels (bloco no centro da zona segura, 168px a 1330px) | 1080×1920 · 30 fps · 5 s |
| PixelMedia | Motion da Pixel Media (Pixel Motion: 5 vídeos sem gravar), adaptado da referência 085. Código em `src/pixel-media/`, logo em `public/marca/` | 1080×1920 · 30 fps · 29,4 s |

## Como usar
```bash
npm install
npm run studio   # abre o Remotion Studio para ver e ajustar
npm run render         # gera out/E001.mp4
npm run render:reels   # gera out/E001-Reels.mp4 (9:16)
npm run render:pixel   # gera out/video.mp4 (motion da Pixel Media)
```

### Som do motion da Pixel Media
Os áudios não vão para o Git (regra `producao/**/*.wav`); gere de novo em cada máquina:
```bash
node ferramentas/gerar-sfx.mjs                       # efeitos sonoros (public/sfx/)
python ferramentas/gerar-narracao.py pm_alex           # narração grátis com Kokoro (public/narracao/ e src/pixel-media/narracao.json)
python ferramentas/gerar-trilha.py public/trilha/esperanca.wav   # trilha grátis com MusicGen
```
Para mudar valor, prefixo, rótulo e cores, edite as constantes no topo de `src/E001.tsx`.

## Efeito novo
1. Salve o arquivo em `src/E00X.tsx` exportando o componente e a duração.
2. Registre em `src/Root.tsx`: `<Composition id="E00X" component={E00X} durationInFrames={...} fps={30} width={1080} height={1080} />`.

A pasta `out/` não vai para o Git (regra de `producao/**/out/`).

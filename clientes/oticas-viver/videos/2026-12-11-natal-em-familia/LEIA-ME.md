# Óticas Vi&Ver · Natal em Família (motion 45 s, 9:16)

Base: motion 004 da referência, refeito com a marca e a oferta da Vi&Ver (posts de 30/11 do @oticasviver).

- Oferta: 1º óculos 30% de desconto, 2º 40%, 3º 60%; até 10x sem entrada; "Comente QUERO" e a equipe chama no Direct.
- Cores: vinho quase preto `#140304`, dourado `#FFC61A`, creme `#FFF5E6`. Texto escuro `#1A0406` sobre o dourado.
- Imagens (`public/marca/`): logo e símbolo recortados da foto de perfil; três posts reais da campanha.
- Abertura: personagem (mãe de gorro de Natal) abre o presente e os óculos sobem da caixa.
- Narração feminina (Kokoro, voz `pf_dora`, pt-BR) e trilha "Jingle Bells" (domínio público) sintetizada com sinos e guizos,
  geradas por `narracao/gerar.py`. Os `.wav` ficam fora do Git: rode o script para recriar.
- `src/mapa-voz.json` liga o tempo de cada palavra no código ao tempo falado: o vídeo (≈61 s) segue a voz.
- Trocar a voz (ex.: ElevenLabs): gerar um novo `public/marca/narracao.wav` frase por frase e refazer o mapa no mesmo script.

## Rodar
```
npm i
npx remotion studio src/index.tsx
npx remotion render src/index.tsx ViverNatalEmFamilia out/video.mp4
ffmpeg -i out/video.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 192k out/video-reels.mp4
```

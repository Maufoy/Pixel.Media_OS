# Óticas Vi&Ver · Natal em Família (motion 45 s, 9:16)

Base: motion 004 da referência, refeito com a marca e a oferta da Vi&Ver (posts de 30/11 do @oticasviver).

- Oferta: 1º óculos 30% de desconto, 2º 40%, 3º 60%; até 10x sem entrada; "Comente QUERO" e a equipe chama no Direct.
- Cores: vinho quase preto `#140304`, dourado `#FFC61A`, creme `#FFF5E6`. Texto escuro `#1A0406` sobre o dourado.
- Imagens (`public/marca/`): logo e símbolo recortados da foto de perfil; três posts reais da campanha.
- Abertura: personagem (mãe de gorro de Natal) abre o presente e os óculos sobem da caixa.
- Sem narração (pedido do atendimento): 45 s nos tempos originais da referência.
- Trilha sentimental "Noite Feliz" (Gruber, 1818, domínio público) em piano, cordas e celesta: `narracao/trilha.py`.
- Efeitos sonoros sintetizados (lettering palavra por palavra, whooshes nas trocas de cena, impactos, brilhos,
  caixa registradora, notificações do Direct): `narracao/sfx.py`, que lê os tempos direto de `src/ViverNatal.tsx`.
  Mudou um tempo no código? Rode o script de novo. Os `.wav` ficam fora do Git.
- A narração antiga (Kokoro `pf_dora`, `narracao/gerar.py` + `src/mapa-voz.json`) ficou guardada caso volte.

## Rodar
```
npm i
npx remotion studio src/index.tsx
npx remotion render src/index.tsx ViverNatalEmFamilia out/video.mp4
ffmpeg -i out/video.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 192k out/video-reels.mp4
```

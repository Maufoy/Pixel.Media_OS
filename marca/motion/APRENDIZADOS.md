# Aprendizados · o que cada vídeo ensinou

Leia antes de começar um vídeo. Escreva aqui durante e ao terminar, com data e vídeo. Quando uma linha se repetir em dois vídeos, ela sobe para o `GUIA-MOTION.md` como regra (e sai daqui, com "→ virou regra").

Formato: **data · vídeo · aprovado/reprovado:** o quê. Por quê. O que fazer no lugar.

## Som
- nov/2026 · Vendômetro a3 · reprovado: música eletrônica tensa e de grave pesado. Não combina com um teste rápido e amigável. No lugar: clean SaaS explainer. → virou regra
- nov/2026 · Vendômetro · reprovado: efeitos sintéticos do `synth.mjs`. Soam infantis. No lugar: Epidemic Sound pelo Higgsfield. → virou regra
- nov/2026 · Vendômetro · aprovado: nivelar cada faixa antes de mixar (música −18, voz −15 LUFS, efeitos −9 dB). Sem isso, a música do ElevenLabs sumia e os efeitos passavam por cima da voz. → virou regra (`mixar.ps1`)
- dez/2026 · série por nicho · aprovado: groove brasileiro de violão nylon em bossa sobre house orgânico, reaproveitado nos três nichos, na conta do vídeo e na conversa no WhatsApp. → virou regra
- dez/2026 · vídeos em motion · faltou: o prompt da trilha de bossa não foi salvo. Ao gerar música, cole o prompt no `beatgrid.md` do vídeo.

## Visual
- dez/2026 · vídeos em motion · trocado: o plano era abertura e portfólio em Tinta e oferta em papel. Nos filmes aprovados, o fundo ficou papel com grade do início ao fim e o escuro passou para os cartões e celulares. → virou regra
- dez/2026 · VSL · aprovado: o preço nasce de um objeto que enche (o cartão de entrega chega a 100% e vira R$499).- dez/2026 · vídeos em motion · aprovado: fonte mono só nos cartões que imitam sistema. → virou regra (exceção à saída da DM Mono)

## Texto e oferta
- dez/2026 · VSL oferta · aprovado: "em até 3x no cartão" sem valor de parcela, porque tem juros.
- dez/2026 · VSL oferta · cuidado: anúncio com vagas ("10 primeiros") precisa ser pausado quando as vagas fecharem. Escassez tem que ser verdadeira.
- dez/2026 · VSL oferta · tirado: "de até um minuto". A duração passa a ser combinada no WhatsApp.
- dez/2026 · série por nicho · aprovado: gancho "Tem *nicho*?" + "Olha o que sai." + o vídeo do nicho. Para o Andromeda, cada nicho é um criativo diferente.

## Processo
- nov/2026 · Vendômetro · aprovado: capturar telas reais do quiz limpando o `sessionStorage` (`vm_estado`) antes de cada captura. Senão a resposta anterior aparece.
- dez/2026 · VSL oferta · aprovado: quando só o final muda, manter as cenas 1 a 7 idênticas e remapear os tempos (`remapear-tempos.py`), em vez de refazer o filme.
- dez/2026 · 01b, 05b e 06b · aprovado: para trocar só o final de vídeos já prontos, renderizar o final uma vez (8,6 s), emendar no último quadro limpo com fusão de 0,25 s e refazer a trilha inteira (música esticada em 4 compassos depois do corte, voz e efeitos do próprio vídeo) com o `mixar.ps1`. Scripts em `producao/videos/2026-12-09-final-oferta/ferramentas/`.

# Narração do motion da Pixel Media com IA grátis e local: Kokoro-82M (código aberto, Apache 2.0).
# Gera uma fala por cena em public/narracao/cena-N.wav e o arquivo src/pixel-media/narracao.json
# com a duração de cada fala (o vídeo ajusta o tempo das cenas a ela).
# Instalar (Python 3.10 a 3.12):  pip install kokoro soundfile  e o espeak-ng (Windows: instalador do
# site do espeak-ng; Mac: brew install espeak-ng). Na primeira vez baixa o modelo (~330 MB) do Hugging Face.
# Rodar:  python ferramentas/gerar-narracao.py [voz]   vozes: pm_alex (padrão), pf_dora, pm_santa
import json, os, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

VOZ = sys.argv[1] if len(sys.argv) > 1 else "pm_alex"
VELOCIDADE = 1.12
FALAS = [
    "Você quer postar vídeo... mas trava na hora de gravar?",
    "E se ele ficasse pronto, sem você aparecer? É isso que a Píxel Média faz.",
    "São cinco vídeos, prontos em três dias úteis. Sem câmera. Ninguém precisa gravar.",
    "Feito pra lojas, clínicas, restaurantes, imobiliárias e escolas.",
    "Mais fácil de postar, de anunciar, de aparecer.",
    "Os cinco, por duzentos e noventa e nove.",
    "Chama a gente no WhatsApp, e manda a sua ideia.",
    "Píxel Média. Você manda. A gente monta. Vem conhecer.",
]
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SAIDA = os.path.join(RAIZ, "public", "narracao")
os.makedirs(SAIDA, exist_ok=True)
pipe = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M")
duracoes = []
for i, txt in enumerate(FALAS, 1):
    aud = np.concatenate([a.numpy() for _, _, a in pipe(txt, voice=VOZ, speed=VELOCIDADE)])
    # corta silêncio do começo e do fim
    nz = np.where(np.abs(aud) > 0.01)[0]
    aud = aud[max(0, nz[0] - 240): nz[-1] + 2400]
    aud = aud / max(1e-6, np.abs(aud).max()) * 0.9
    sf.write(os.path.join(SAIDA, f"cena-{i}.wav"), aud, 24000)
    duracoes.append(round(len(aud) / 24000, 3))
    print(f"cena {i}: {duracoes[-1]:.2f} s  {txt}")
with open(os.path.join(RAIZ, "src", "pixel-media", "narracao.json"), "w") as f:
    json.dump({"voz": VOZ, "duracoes": duracoes}, f)

# Trilha de esperança do motion da Pixel Media com IA grátis e local: MusicGen small (Meta, código aberto).
# Instalar (Python 3.10 a 3.12): pip install torch transformers scipy
# Rodar: python ferramentas/gerar-trilha.py public/trilha/esperanca.wav
# Na primeira vez baixa o modelo (~2 GB) do Hugging Face. Leva alguns minutos no processador.
# Licença do modelo: CC-BY-NC 4.0 (uso não comercial). Para anúncio pago, troque por uma trilha licenciada
# com o mesmo nome de arquivo.
import sys, numpy as np, scipy.io.wavfile as w, torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration
torch.manual_seed(7)
proc = AutoProcessor.from_pretrained("facebook/musicgen-small")
m = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
prompt = "uplifting hopeful cinematic soundtrack, warm piano arpeggios and soft strings, gentle pulse building to an inspiring emotional finale, major key, 100 bpm, no vocals"
inp = proc(text=[prompt], padding=True, return_tensors="pt")
a = m.generate(**inp, do_sample=True, guidance_scale=3.5, max_new_tokens=1600)
sr = m.config.audio_encoder.sampling_rate
x = a[0, 0].numpy(); x = x / np.abs(x).max() * 0.9
w.write(sys.argv[1], sr, (x * 32767).astype(np.int16)); print("ok", len(x) / sr, sr)

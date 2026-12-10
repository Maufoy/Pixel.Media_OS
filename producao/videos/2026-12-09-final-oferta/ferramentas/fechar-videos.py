# Emenda o final da oferta (out/final-oferta.mp4) nos vídeos 01, 05 e 06 e refaz a trilha inteira de cada um
# (música contínua + efeitos do próprio vídeo + voz), com o mixar.ps1 do kit.
# Uso: python fechar-videos.py [01|05|06 ...]
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 48000
AQUI = Path(__file__).resolve().parent.parent
ME = Path(r"C:\Users\aalfa\OneDrive\Documentos\Motion Editor\anuncio-videos-ia")
EX = Path(r"C:\Users\aalfa\OneDrive\Documentos\Pixel Media\marca\motion\exemplos\videos-ia")
CAUDA = AQUI / "out" / "final-oferta.mp4"
LEN = 8.6   # duração do final
XF = 0.25   # fusão do último quadro limpo do vídeo com a entrada do cartão

# corte = último quadro antes do cartão antigo de R$499 entrar; junta = onde a música repete um trecho (depois do corte)
VIDEOS = {
    "01": dict(proj="isso-vira-isso", orig="01-isso-vira-isso.mp4", saida="01b-isso-vira-isso-oferta.mp4",
               corte=16.3, musica="sound/musica/m1-25s.wav", junta=None),
    "05": dict(proj="conversa-whatsapp", orig="05-conversa-whatsapp.mp4", saida="05b-conversa-whatsapp-oferta.mp4",
               corte=15.5, musica="sound/musica/m2-23s.wav", junta=20.0),
    "06": dict(proj="conta-do-video", orig="06-conta-do-video.mp4", saida="06b-conta-do-video-oferta.mp4",
               corte=19.3, musica="sound/musica/m2-22s.wav", junta=21.0),
}
# falas da VSL oferta (voz clonada, já tratadas): [arquivo, início no final, corte do arquivo]
FALAS = [("n7.wav", 0.31, 3.06),   # "De quatrocentos e noventa e nove por duzentos e noventa e nove reais." (o "por" cai no 1,75)
         ("n7b.wav", 3.5, None),   # "Mas é só para os dez primeiros clientes."
         ("n8.wav", 5.6, None)]    # "Toca no botão e garante a sua vaga no WhatsApp."
# efeitos do final, no tempo do final (os arquivos vêm da pasta de efeitos do próprio vídeo)
EFEITOS = ([("whoosh.mp3", 0.0, 0.5, None), ("click.mp3", 1.25, 0.5, None), ("impacto.mp3", 1.8, 0.9, [0, 2.5]),
            ("pop.mp3", 2.18, 0.4, None), ("pop.mp3", 2.61, 0.4, None), ("pop.mp3", 2.81, 0.4, None), ("pop.mp3", 3.0, 0.45, None),
            ("whoosh.mp3", 3.2, 0.45, None)]
           + [("pop.mp3", round(3.95 + i * 0.15, 2), 0.3, None) for i in range(10)]
           + [("hit.mp3", 5.3, 0.6, [0, 1.5]), ("whoosh.mp3", 5.55, 0.45, None), ("pop.mp3", 5.86, 0.5, None), ("click.mp3", 6.67, 0.7, None)])


def ler(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def gravar(arq, a):
    a = (np.clip(a, -1, 1) * 32767).astype("<i2")
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


def fade(a, ms=30):
    n = min(len(a), int(SR * ms / 1000)); a[-n:] *= np.linspace(1, 0, n)[:, None]; return a


def esticar(m, junta, total):
    """Repete a música a partir de 'junta' com o trecho de ~4 compassos (8s) antes, achando o atraso exato pelo envelope."""
    env = np.sqrt(np.convolve((m ** 2).mean(1), np.ones(480) / 480, "same"))[::480]  # 10 ms por ponto
    j = int(junta * 100); jan = 400  # compara 4s antes da junta
    melhor = max(range(770, 831), key=lambda L: np.corrcoef(env[j - jan:j], env[j - L - jan:j - L])[0, 1])
    rep = m[int((junta - melhor / 100) * SR):].copy()
    n = int(0.04 * SR)  # 40 ms de fusão na emenda
    a = m[:int(junta * SR) + n].copy()
    a[-n:] = a[-n:] * np.linspace(1, 0, n)[:, None] + rep[:n] * np.linspace(0, 1, n)[:, None]
    out = np.concatenate([a, rep[n:]])
    assert len(out) >= total * SR, ("música curta", len(out) / SR, total)
    print(f"   música: repete {melhor / 100:.2f}s antes de {junta}s")
    return out


def fazer(k):
    v = VIDEOS[k]; P = ME / v["proj"]; c = v["corte"]; total = round(c + LEN, 3)
    tmp = AQUI / "out" / k; tmp.mkdir(parents=True, exist_ok=True)
    print(f"== {k}: corte {c}s, total {total}s")

    # voz: a do vídeo até o corte (sem o CTA antigo) + as 3 falas da oferta
    vo = np.zeros((int(total * SR) + SR, 2), np.float32)
    orig = ler(P / "locucao" / "vo.wav")[:int((c + 0.1) * SR)]
    vo[:len(orig)] = fade(orig)
    for arq, t, corte in FALAS:
        f = ler(ME / "vsl-oferta" / "locucao" / arq)
        if corte: f = fade(f[:int(corte * SR)])
        i = int((c + t) * SR); vo[i:i + len(f)] += f
    gravar(tmp / "vo.wav", vo[:int(total * SR)])

    # música contínua do próprio vídeo, esticada só depois do corte
    m = ler(P / v["musica"])
    if v["junta"]: m = esticar(m, v["junta"], total)
    gravar(tmp / "musica.wav", m[:int(total * SR)])

    # efeitos: os do vídeo até o corte + os do final
    ef = json.loads((P / "sound" / "efeitos.json").read_text(encoding="utf-8"))
    pasta = (P / "sound" / ef["pasta"]).as_posix()
    cues = [dict(e) for e in ef["cues"] if e["at"] < c]
    cues += [dict(arquivo=a, at=round(c + t, 3), ganho=g, **({"corte": ct} if ct else {})) for a, t, g, ct in EFEITOS]
    (tmp / "efeitos.json").write_text(json.dumps({"duracao": total, "pasta": pasta, "cues": cues}, indent=1), encoding="utf-8")
    subprocess.run([sys.executable, str(AQUI / "ferramentas" / "colocar-efeitos.py"), str(tmp / "efeitos.json"), str(tmp / "sfx.wav")], check=True)

    # imagem: o vídeo até o corte, o último quadro segura enquanto o final entra por cima (fusão de 0,25s)
    fc = (f"[0:v]trim=0:{c},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={XF},fps=30[a];"
          f"[1:v]fps=30,setpts=PTS-STARTPTS[b];[a][b]xfade=transition=fade:duration={XF}:offset={c},format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(EX / v["orig"]), "-i", str(CAUDA), "-filter_complex", fc,
                    "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-r", "30", "-t", str(total),
                    str(tmp / "imagem.mp4")], check=True)

    # mixagem do kit (música -18, voz -15, efeitos -9 dB, -14 LUFS)
    subprocess.run(["powershell", "-NoProfile", "-File", str(AQUI / "ferramentas" / "mixar.ps1"),
                    "-Musica", str(tmp / "musica.wav"), "-Efeitos", str(tmp / "sfx.wav"), "-Voz", str(tmp / "vo.wav"),
                    "-Video", str(tmp / "imagem.mp4"), "-Saida", str(AQUI / "out" / v["saida"]), "-Duracao", str(total)], check=True)


for k in (sys.argv[1:] or VIDEOS):
    fazer(k)

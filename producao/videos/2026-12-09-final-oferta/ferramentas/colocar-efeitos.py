"""Coloca cada efeito sonoro com o PICO no quadro do evento e grava sfx.wav (48 kHz, estéreo).

Uso:   python colocar-efeitos.py efeitos.json sfx.wav
Teste: python colocar-efeitos.py --teste

efeitos.json:
{
  "duracao": 16.533,
  "pasta": "sfx",                       # onde estão os MP3 baixados (relativo ao JSON)
  "cues": [
    {"arquivo": "whoosh.mp3", "at": 5.333, "ganho": 0.7},
    {"arquivo": "coinbox.mp3", "at": 3.2, "ganho": 0.5, "corte": [0, 0.38]},
    {"arquivo": "hit.mp3", "at": 9.333, "ganho": 0.9, "pico": 0.131}
  ]
}
"at" é o segundo do evento no vídeo. "pico" (opcional) é onde fica o pico dentro do arquivo;
sem ele, o script acha o pico sozinho. "corte" (opcional) usa só esse trecho, com fade de 30 ms no fim.
Precisa de ffmpeg no PATH e numpy.
"""
import json, os, subprocess, sys, wave
import numpy as np

SR = 48000


def carregar(arquivo):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arquivo, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    return a / max(float(np.abs(a).max()), 1e-9)  # normaliza o pico em 1


def preparar(a, corte=None):
    if corte:
        a = a[int(corte[0] * SR):int(corte[1] * SR)].copy()
        n = min(int(0.03 * SR), len(a))
        a[-n:] *= np.linspace(1, 0, n)
    return a


def colocar(saida, amostra, at, ganho, pico=None):
    """Soma a amostra em 'saida' de modo que o pico caia em 'at'. Devolve o índice do pico."""
    p = int(round(pico * SR)) if pico is not None else int(np.argmax(np.abs(amostra)))
    inicio = int(round(at * SR)) - p
    a = amostra * ganho
    if inicio < 0:  # evento perto do começo: corta a cauda de antes
        a, p, inicio = a[-inicio:], p + inicio, 0
    fim = min(inicio + len(a), len(saida))
    saida[inicio:fim] += a[:fim - inicio]
    return inicio + p


def gravar(caminho, mono):
    pico = float(np.abs(mono).max())
    if pico > 0.95:  # evita clipar quando efeitos se somam
        mono = mono * (0.95 / pico)
    st = (np.stack([mono, mono], 1) * 32767).astype(np.int16)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())


def main(cfg_path, out_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    pasta = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg.get("pasta", "."))
    saida = np.zeros(int(cfg["duracao"] * SR), np.float32)
    cache = {}
    for c in cfg["cues"]:
        if c["arquivo"] not in cache:
            cache[c["arquivo"]] = carregar(os.path.join(pasta, c["arquivo"]))
        amostra = preparar(cache[c["arquivo"]], c.get("corte"))
        colocar(saida, amostra, c["at"], c.get("ganho", 1.0), c.get("pico"))
    gravar(out_path, saida)
    print(f"{len(cfg['cues'])} efeitos -> {out_path}")


def teste():
    # um "estalo" com pico em 0,2 s, colocado em 1,0 s, precisa ter o pico em 1,0 s (tolerância de 2 ms)
    amostra = np.zeros(SR // 2, np.float32); amostra[int(0.2 * SR)] = 1.0
    saida = np.zeros(2 * SR, np.float32)
    idx = colocar(saida, amostra, 1.0, 0.8)
    assert abs(int(np.argmax(np.abs(saida))) - SR) <= 0.002 * SR and idx == SR, "pico fora do lugar"
    # pico informado à mão e evento no começo do vídeo
    saida = np.zeros(SR, np.float32)
    colocar(saida, amostra, 0.05, 1.0, pico=0.2)
    assert abs(int(np.argmax(np.abs(saida))) - int(0.05 * SR)) <= 0.002 * SR, "corte do começo errado"
    print("ok: picos no lugar")


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        teste()
    elif len(sys.argv) == 3:
        main(sys.argv[1], sys.argv[2])
    else:
        print(__doc__); sys.exit(1)

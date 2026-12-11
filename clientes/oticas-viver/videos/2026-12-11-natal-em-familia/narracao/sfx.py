"""Efeitos sonoros do vídeo, todos sintetizados aqui (sem arquivos de terceiros).

Lê os tempos do próprio src/ViverNatal.tsx (cada palavra do lettering, as trocas
de cena) e soma os momentos especiais da lista EVENTOS. Grava public/marca/sfx.wav.

Uso: python narracao/sfx.py
"""
import os
import re

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(ROOT, "src/ViverNatal.tsx")).read()
SR = 44100
D = 45.0
VO = 0.15
v = lambda s: s + VO
rng = np.random.default_rng(11)
out = np.zeros(int((D + 3) * SR), np.float32)


def add(sig, at, g=1.0):
    i = int(at * SR)
    if i < 0 or i >= len(out):
        return
    j = min(len(out), i + len(sig))
    out[i:j] += (sig[: j - i] * g).astype(np.float32)


def tt(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, fc):
    """Passa-baixa de um polo com corte variável (fc pode ser um array)."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def bandnoise(d, f0, f1):
    n = rng.standard_normal(int(d * SR))
    hi = lowpass(n, np.linspace(f0 * 1.6, f1 * 1.6, len(n)))
    lo = lowpass(n, np.linspace(f0 * 0.6, f1 * 0.6, len(n)))
    return hi - lo


# ───── sons ─────
def tick(pitch=1.0):  # cada palavra que entra
    t = tt(0.05)
    return (np.sin(2 * np.pi * 2600 * pitch * t) * np.exp(-t * 110) + 0.5 * rng.standard_normal(len(t)) * np.exp(-t * 400)) * 0.5


def pop(pitch=1.0):  # início de linha, balões, selos
    t = tt(0.14)
    fr = 900 * pitch * np.exp(-t * 18) + 260 * pitch
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30) * np.minimum(1, t / 0.002)


def brilho(d=0.8, n=9, base=2000):  # cintilar dourado
    s = np.zeros(int(d * SR))
    for i in range(n):
        f = base * 2 ** (rng.integers(0, 24) / 12)
        t = tt(d - i * d / n * 0.8)
        s[-len(t):] += np.sin(2 * np.pi * f * t) * np.exp(-t * 9) * 0.25
    return s


def whoosh(d=0.6, up=True):  # troca de cena
    f0, f1 = (300, 5000) if up else (5000, 300)
    n = bandnoise(d, f0, f1)
    t = tt(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    return n * env / (np.max(np.abs(n)) + 1e-9)


def boom(d=0.9):  # impacto
    t = tt(d)
    f = 40 + 90 * np.exp(-t * 14)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    s += lowpass(rng.standard_normal(len(t)), 1200) * np.exp(-t * 25) * 2.5
    return s * np.minimum(1, t / 0.003)


def riser(d=0.9):  # sobe antes de uma revelação
    t = tt(d)
    f = 300 * 2 ** (3 * t / d)
    s = 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) + bandnoise(d, 400, 6000) * 0.12
    return s * (t / d) ** 2


def sino(f, d=1.4, g=1.0):  # sininho / ding
    t = tt(d)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * dc) for m, a, dc in [(1, 1, 3), (2.76, .4, 6), (5.4, .2, 9)])
    return s * np.minimum(1, t / 0.002) * g


def caixa_registradora():
    s = np.zeros(int(1.2 * SR))
    gaveta = bandnoise(0.12, 1500, 3000) * 0.6
    s[: len(gaveta)] += gaveta
    a = sino(2093, 1.0) * 0.6
    b = sino(2637, 1.0) * 0.6
    s[int(0.08 * SR):int(0.08 * SR) + len(a)] += a[: len(s) - int(0.08 * SR)]
    s[int(0.16 * SR):int(0.16 * SR) + len(b)] += b[: len(s) - int(0.16 * SR)]
    return s


def erro():  # "caro": dois tons graves
    s = np.zeros(int(0.5 * SR))
    for i, f in enumerate([233, 175]):
        t = tt(0.18)
        w = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t) * 0.5
        w = lowpass(w, 1800) * np.exp(-t * 6)
        s[int(i * 0.2 * SR):int(i * 0.2 * SR) + len(t)] += w
    return s


def risco():  # "lente riscada"
    n = bandnoise(0.35, 2500, 1200)
    t = tt(0.35)
    return n / np.max(np.abs(n)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2) * np.exp(-t * 4)


def notificacao():  # balão do Direct
    s = np.zeros(int(0.7 * SR))
    for i, f in enumerate([1318, 1760]):
        a = sino(f, 0.5) * 0.7
        i0 = int(i * 0.09 * SR)
        s[i0:i0 + len(a)] += a[: len(s) - i0]
    return s


def clique():
    t = tt(0.06)
    return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) + rng.standard_normal(len(t)) * np.exp(-t * 300) * 0.6)


def magia():  # o presente abre
    s = np.zeros(int(2.2 * SR))
    for i, n in enumerate([72, 76, 79, 84, 88, 91, 96, 100]):
        a = sino(440 * 2 ** ((n - 69) / 12), 1.4) * 0.35
        i0 = int(i * 0.045 * SR)
        s[i0:i0 + len(a)] += a[: len(s) - i0]
    b = brilho(1.6, 16, 2500)
    s[: len(b)] += b
    return s


def subida_notas(base, n=3, passo=0.13):  # degraus da escada de descontos
    s = np.zeros(int((n * passo + 1.2) * SR))
    for i in range(n):
        a = sino(base * 2 ** ([0, 4, 7, 12][i] / 12), 1.0) * 0.6
        i0 = int(i * passo * SR)
        s[i0:i0 + len(a)] += a
    return s


# ───── lettering: cada palavra do código ─────
vistos = set()
for m in re.finditer(r"<T t=\{t\} size=\{(\d+)\}( it)?[^>]*?words=\{\[(.*?)\]\} />", SRC):
    size, it, ws = int(m.group(1)), bool(m.group(2)), m.group(3)
    palavras = [(w, float(x)) for w, x in re.findall(r'\["([^"]+)", ([\d.]+)', ws)]
    for i, (w, x) in enumerate(palavras):
        if (w, x) in vistos:
            continue
        vistos.add((w, x))
        at = v(x) - 0.05
        if i == 0:
            add(pop(0.9 + rng.random() * 0.3), at, 0.30)
        add(tick(0.85 + rng.random() * 0.35), at, 0.22)
        if size >= 124:
            add(boom(0.5), at, 0.22)
    if it and palavras:
        add(brilho(0.9, 8), v(palavras[0][1]), 0.22)

# ───── trocas de cena: whoosh na cortina e na entrada com zoom ─────
cenas = [float(x) for x in re.findall(r"\{ C: \w+, at: ([\d.]+) \}", SRC)][1:]
for at in cenas:
    add(whoosh(0.7, True), at - 0.45, 0.55)
    add(whoosh(0.5, False), at + 0.05, 0.3)
    add(boom(0.6), at, 0.18)

# ───── momentos especiais ─────
OPEN = 3.3
EVENTOS = [
    (whoosh(0.5), 0.0, 0.35),            # abertura dourada
    (pop(0.7), 0.56, 0.4),               # personagem sobe
    (riser(1.0), OPEN - 1.0, 0.5),       # antes do presente abrir
    (pop(0.6), OPEN, 0.6),               # tampa salta
    (magia(), OPEN, 0.55),               # brilho do presente
    (boom(), OPEN + 0.02, 0.35),
    (whoosh(0.6), 2.88 - 0.1, 0.4),      # o amarelo abre em círculo
    (boom(), v(3.97), 0.3),
    (pop(1.2), v(7.26) - 0.3, 0.45),     # selo na cena do exame
    (risco(), v(8.96), 0.45),            # lente riscada
    (pop(0.8), v(9.92) - 0.1, 0.35),
    (pop(0.8), v(11.34) - 0.1, 0.35),
    (pop(1.1), v(11.34) + 0.1, 0.4),     # "ÚLTIMO EXAME: HÁ ANOS"
    (erro(), v(14.3), 0.45),             # caro
    (whoosh(0.5), v(15.38) - 0.15, 0.4), # óculos voa pro cartão da família
    (caixa_registradora(), v(15.38) + 0.35, 0.55),  # ECONOMIZOU
    (subida_notas(784), v(16.96), 0.45), # o desconto cresce
    (whoosh(0.9, False), v(22.63) - 0.1, 0.35),  # Natal embaçado
    (riser(0.9), v(23.73) - 0.9, 0.45),
    (boom(), v(23.73), 0.45),            # logo da Vi&Ver
    (magia(), v(23.73), 0.4),
    (pop(1.0), v(25.0), 0.4), (pop(1.15), v(25.3), 0.4), (pop(1.3), v(25.6), 0.45),  # 30% 40% 60%
    (subida_notas(988), 27.9, 0.5),      # escada 30/40/60
    (whoosh(0.4), v(28.3) - 0.1, 0.3),
    (caixa_registradora(), v(32.61), 0.6),  # 10x
    (notificacao(), 33.4 + 0.3, 0.45),
    (notificacao(), 33.4 + 1.15, 0.4),
    (pop(1.2), v(34.25) - 0.05, 0.5),    # selo QUERO
    (pop(1.3), v(34.87) - 0.05, 0.5),    # selo NO DIRECT
    (notificacao(), v(35.74) + 0.2, 0.4),
    (notificacao(), v(37.58), 0.45),
    (pop(1.0), 39.2 + 0.05, 0.4),        # logo final
    (pop(0.9), v(39.18), 0.45),          # botão
    (clique(), v(39.45) + 0.3, 0.6),     # toque no botão
    (brilho(1.4, 14, 2200), v(39.45) + 0.3, 0.35),
    (boom(), v(41.45), 0.3),
    (magia(), v(42.07), 0.35),           # fechamento
]
for sig, at, g in EVENTOS:
    add(sig, at, g)

# reverb curta para colar os sons no ambiente
ir_n = int(0.9 * SR)
ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 6)
ir[: int(0.01 * SR)] = 0
ir /= np.sqrt(np.sum(ir ** 2))
L = 1 << int(np.ceil(np.log2(len(out) + ir_n)))
wet = np.fft.irfft(np.fft.rfft(out, L) * np.fft.rfft(ir, L), L)[: len(out)]
mix = (0.85 * out + 0.25 * wet)[: int(D * SR)]
mix = mix / np.max(np.abs(mix)) * 0.95
sf.write(os.path.join(ROOT, "public/marca/sfx.wav"), mix.astype(np.float32), SR)
print("palavras", len(vistos), "trocas de cena", len(cenas), "eventos", len(EVENTOS))

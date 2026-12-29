"""Trilha GUIA do filme (original, sintetizada): música + efeitos nos quadros do pixel_motion_3d.py.
Uso: python trilha_guia.py   (precisa de numpy, scipy e ffmpeg)  ->  assets/trilha.wav
Se mudar um tempo no filme, mude aqui também. Com a música e os efeitos finais, salve a mixagem em assets/trilha.wav.
"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR, FPS, FIM = 48000, 30, 630
N = int(FIM / FPS * SR)
rng = np.random.default_rng(7)
T = lambda q: (q - 1) / FPS                 # quadro -> segundos
IMPACTO, POUSO, CLIQUE = 78, 544, 602
CORTES = [149, 294, 444, 527]               # meio de cada chicote de câmera
VIRADAS = [346, 392]
BEAT = .5                                   # 120 BPM, com o tempo forte no impacto

mus, sfx = np.zeros((N, 2)), np.zeros((N, 2))

def por(bus, som, t, vol=1., pan=0.):
    i = int(t * SR)
    if i < 0:
        som, i = som[-i:], 0
    som = som[:max(0, N - i)]
    if som.ndim == 1:
        a = (pan + 1) * np.pi / 4
        som = np.stack([som * np.cos(a), som * np.sin(a)], 1) * 1.414
    bus[i:i + len(som)] += som * vol

def filtro(x, tipo, f):
    return sosfilt(butter(2, f, tipo, fs=SR, output="sos"), x, axis=0)

def eixo(d):
    return np.arange(int(d * SR)) / SR

def ruido(d):
    return rng.standard_normal(int(d * SR))

# ───────── instrumentos
def nylon(midi, d=1.4, brilho=.45):
    """Corda dedilhada (Karplus-Strong), macia como violão de nylon."""
    f = 440 * 2 ** ((midi - 69) / 12)
    p = SR / f - .5
    n, frac = int(p), p - int(p)
    exc = filtro(rng.uniform(-1, 1, n), "low", 1500 + 3500 * brilho)
    exc -= np.roll(exc, n // 7) * .6         # ponto do dedo na corda
    total = int(d * SR)
    y = np.zeros(total + n + 2)
    y[1:n + 1] = exc
    perda = .994
    for i in range(n + 2, total + n + 2, n - 1):    # em blocos de um período
        j = np.arange(i, min(i + n - 1, len(y)))
        a, b, c = y[j - n], y[j - n - 1], y[j - n - 2]
        y[j] = perda * (.5 * ((1 - frac) * a + frac * b) + .5 * ((1 - frac) * b + frac * c))
    y = y[1:total + 1]
    return y / (np.abs(y).max() + 1e-9) * np.minimum(1, (d - eixo(d)) / .08)

def marimba(midi, d=.8):
    f, t = 440 * 2 ** ((midi - 69) / 12), eixo(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)
            + .05 * filtro(ruido(d), "low", 2500) * np.exp(-t * 120)) * np.minimum(1, t / .002)

def baixo(midi, d):
    f, t = 440 * 2 ** ((midi - 69) / 12), eixo(d)
    s = np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t)
    return s * np.exp(-t * 2.2) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .04)

def bumbo():
    t = eixo(.28)
    return np.sin(2 * np.pi * (48 * t + 3.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 14)

def ganza(v):
    t = eixo(.07)
    return filtro(ruido(.07), "high", 5500) * np.minimum(1, t / .012) * np.exp(-t * 60) * v

def aro():
    t = eixo(.06)
    return (np.sin(2 * np.pi * 1700 * t) + .6 * np.sin(2 * np.pi * 2470 * t)) * np.exp(-t * 95)

# ───────── música: D6/9 | Bm9 | Em9 | A13
ACORDES = [(38, [57, 61, 64, 66]), (35, [57, 61, 62, 66]), (40, [55, 59, 62, 66]), (33, [55, 61, 64, 66])]
BATIDA = [(0, .9), (1.5, .75), (2.5, .85), (3.5, .7)]
MELODIA = {0: [(0, 78), (.75, 76), (1.5, 74)], 1: [(.5, 73), (1.5, 74), (3, 78)],
           2: [(0, 79), (.75, 78), (1.5, 74)], 3: [(.5, 73), (1.5, 76), (2.5, 78)]}
t0 = T(IMPACTO)
for q, notas in ((1, [62, 69]), (16, [66]), (32, [64]), (48, [61])):    # gancho: só um dedilhado curioso
    for m in notas:
        por(mus, nylon(m, 1.), T(q), .30, -.2)
FINAL = t0 + 35 * BEAT                                               # cai no clique do cursor
for c in range(9):
    raiz, notas = ACORDES[c % 4]
    tc = t0 + c * 4 * BEAT
    cheio = c >= 1
    for b, v in BATIDA:
        t = tc + b * BEAT
        if t < FINAL - .01:
            for k, m in enumerate(notas):
                por(mus, nylon(m, .75), t + k * .007 + rng.uniform(0, .004), .20 * v, -.35 + k * .1)
    for b, m in ((0, raiz), (1.5, raiz + 7), (2, raiz + 7), (3.5, raiz)):
        t = tc + b * BEAT
        if t < FINAL - .01:
            por(mus, baixo(m if m > 34 else m + 12, .42), t, .13)
    for b in range(4):
        t = tc + b * BEAT
        if t < FINAL - .01:
            por(mus, bumbo(), t, .20)
    if cheio:
        for s in range(16):
            t = tc + s * BEAT / 4
            if t < FINAL - .01:
                por(mus, ganza((.9, .45, .7, .5)[s % 4]), t + (.012 if s % 2 else 0), .10, .4)
        for b in (0, 1.5, 3) if c % 2 else (1, 2.5):
            if tc + b * BEAT < FINAL - .01:
                por(mus, aro(), tc + b * BEAT, .09, .25)
        for b, m in MELODIA[c % 4]:
            if tc + b * BEAT < FINAL - .01:
                por(mus, marimba(m), tc + b * BEAT, .13, .15)
for k, m in enumerate([38, 50, 57, 61, 64, 66, 69]):                 # acorde final, arpejado
    por(mus, nylon(m, 2.2), FINAL + k * .022, .26, -.3 + k * .1)

# ───────── efeitos
def whoosh(d=.7, pico=.55, f0=250, f1=3200, lado=1):
    """Ar passando: bandas de ruído que sobem e descem junto com a velocidade."""
    t = eixo(d)
    v = np.where(t < pico * d, (t / (pico * d)) ** 2.6, np.exp(-(t - pico * d) / (d * .13)))
    fc = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * v
    s, base = np.zeros(len(t)), ruido(d)
    for c in np.arange(np.log2(f0) - .5, np.log2(f1) + 1, .5):
        s += filtro(base, "band", [2 ** (c - .35), 2 ** (c + .35)]) * np.exp(-((fc - c) / .7) ** 2)
    s *= v
    s /= np.abs(s).max()
    a = (np.clip((t / d - .5) * 1.6 * lado, -1, 1) + 1) * np.pi / 4
    return np.stack([s * np.cos(a), s * np.sin(a)], 1) * 1.3

def boom(d=1.3, f=44):
    t = eixo(d)
    corpo = np.sin(2 * np.pi * (f * t + 4.5 * (1 - np.exp(-t * 24)))) * np.exp(-t * 4.5)
    return np.tanh(1.6 * corpo) * .8 + filtro(ruido(d), "low", 1800) * np.exp(-t * 38) * .35

def toque(f, d=.09, corpo=.5):              # batidinha de madeira: letras e clipes
    t = eixo(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 70) * corpo
            + filtro(ruido(d), "band", [1200, 5000]) * np.exp(-t * 260) * .8)

def clique():
    t = eixo(.12)
    s = filtro(ruido(.12), "band", [1800, 7000]) * np.exp(-t * 420)
    s[int(.07 * SR):] += s[:len(s) - int(.07 * SR)] * .55
    return s

def brilho(d=1.6):
    s = np.zeros((int(d * SR), 2))
    for k, m in enumerate([86, 90, 93, 97, 98, 102]):
        t = eixo(d - k * .05)
        som = np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * t) * np.exp(-t * 4) * np.minimum(1, t / .01)
        por_i = int(k * .05 * SR)
        s[por_i:por_i + len(som), k % 2] += som
        s[por_i:por_i + len(som), 1 - k % 2] += som * .5
    return s / np.abs(s).max()

def com_pico(som, q, vol, dur, pico=.55, pan=0.):
    por(sfx, som, T(q) - dur * pico, vol, pan)

for q, l in ((10, 1), (26, 1), (42, -1)):                            # o pixel passeando
    com_pico(whoosh(.45, f0=300, f1=1300, lado=l), q, .10, .45)
com_pico(whoosh(.8, .9, 200, 4200, 1), IMPACTO, .42, .8, .9)         # o impulso
por(sfx, boom(), T(IMPACTO), .85)
for k in range(17):                                                  # letras voando
    por(sfx, toque(rng.uniform(320, 900), .1), T(IMPACTO) + .02 + k * .021, .22 * (1 - k / 22), rng.uniform(-.8, .8))

def letras(q, n, passo, f=520):
    for i in range(n):
        por(sfx, toque(f * 2 ** (rng.integers(-2, 3) / 12), .07, .35), T(q + i * passo) + .10, .11, -.4 + .8 * i / n)
letras(92, 9, 1.5); letras(147, 13, 1.2); letras(293, 18, .8); letras(440, 17, .8); letras(548, 20, .5)
por(sfx, toque(170, .16, 1.), T(131), .40)                           # o pulinho aterrissa
for i, q in enumerate(CORTES):
    com_pico(whoosh(.75, f1=3600, lado=-1), q, .58, .75)
for x0, f in [(-4.4, 392), (-2.35, 440), (1.1, 494), (-3.7, 330), (-.75, 370), (1.1, 330),
              (-4.4, 294), (-1.05, 330), (1.6, 370), (-3.2, 247), (1.2, 220)]:
    q = round(172 + (x0 + 4.4) / 8.8 * 90)                           # a agulha levanta cada clipe
    por(sfx, toque(f * 2, .12, .9), T(q + 2), .42, x0 / 6)
for q in VIRADAS:
    com_pico(whoosh(.5, .5, 260, 2200, 1), q, .46, .5, .5)
    por(sfx, toque(210, .15, 1.), T(q + 9), .26)
for k, m in enumerate([74, 76, 78, 81, 86]):                         # cinco vídeos, cinco notas
    por(sfx, marimba(m, .6), T(448 + k * 8), .30, (k - 2) * .3)
    com_pico(whoosh(.28, .5, 400, 2400, 1), 448 + k * 8, .08, .28, .5)
com_pico(whoosh(.55, .95, 300, 3000, -1), POUSO, .26, .55, .95)
por(sfx, boom(1.0, 52), T(POUSO), .62)
por(sfx, brilho(), T(POUSO) + .02, .15)
por(sfx, toque(900, .06), T(POUSO + 4), .30, -.6); por(sfx, toque(900, .06), T(POUSO + 4), .30, .6)
por(sfx, toque(240, .16, 1.), T(562 + 4), .34)
c = clique()
por(sfx, c / np.abs(c).max(), T(CLIQUE), 1.1, .3)

# ───────── sala, silêncio antes do impacto e mixagem
t = eixo(1.1)
sala = np.stack([filtro(ruido(1.1), "band", [250, 5500]) * np.exp(-t * 6) for _ in range(2)], 1)
sala /= np.sqrt((sala ** 2).sum(0))
def reverb(x, q):
    return x + q * np.stack([fftconvolve(x[:, c], sala[:, c])[:N] for c in (0, 1)], 1)
mus, sfx = reverb(mus, .16), reverb(sfx, .12)
tt = np.arange(N) / SR
mus *= np.where((tt > t0 - .22) & (tt < t0), .12, 1)[:, None]        # respiro curto antes do impacto
abaixa = np.ones(N)
for q, f in [(IMPACTO, .55), (POUSO, .6)] + [(c, .75) for c in CORTES]:
    abaixa *= 1 - (1 - f) * np.exp(-((tt - T(q)) / .22) ** 2)
mix = np.tanh((mus * .8 * abaixa[:, None] + sfx * .62) * 1.1)
mix *= np.minimum(1, (FIM / FPS - tt) / .5)[:, None]

pasta = os.path.dirname(os.path.abspath(__file__))
saida = os.path.join(pasta, "assets", "trilha.wav")
bruto = saida + ".bruto.wav"
wavfile.write(bruto, SR, (mix / np.abs(mix).max() * .9).astype(np.float32))
def ff(*a):
    return subprocess.run(["ffmpeg", "-hide_banner", "-y", *a], capture_output=True, text=True, check=True).stderr
import re
lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ff("-i", bruto, "-af", "ebur128", "-f", "null", "-"))[-1])
ff("-i", bruto, "-af", f"volume={-14 - lufs}dB,alimiter=limit=0.8:level=false", "-ar", str(SR), "-c:a", "pcm_s16le", saida)
os.remove(bruto)
print("pronto:", saida)

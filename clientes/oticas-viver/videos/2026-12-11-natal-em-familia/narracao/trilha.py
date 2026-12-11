"""Trilha sentimental: "Noite Feliz" (Franz Gruber, 1818, domínio público).

Piano suave com acordes quebrados, cordas que crescem na segunda metade,
celesta dobrando a melodia no final e reverb. Grava public/marca/trilha.wav.

Uso: python narracao/trilha.py
"""
import os

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 45.0  # duração do vídeo (DURACAO em src/ViverNatal.tsx)
new_of = lambda s: s  # sem narração, o tempo do código é o tempo do vídeo


SR = 44100
N = int(D * SR)
f = lambda n: 440 * 2 ** ((n - 69) / 12)

# Melodia em Dó maior, 3/4 (duração em semínimas)
C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, F5 = 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77
A = [(G4, 1.5), (A4, .5), (G4, 1), (E4, 3)]
MEL = (A + A + [(D5, 2), (D5, 1), (B4, 3), (C5, 2), (C5, 1), (G4, 3)]
       + [(A4, 2), (A4, 1), (C5, 1.5), (B4, .5), (A4, 1)] + A
       + [(A4, 2), (A4, 1), (C5, 1.5), (B4, .5), (A4, 1)] + A
       + [(D5, 2), (D5, 1), (F5, 1.5), (D5, .5), (B4, 1), (C5, 3), (E5, 3)]
       + [(C5, 1.5), (G4, .5), (E4, 1), (G4, 1.5), (F4, .5), (D4, 1), (C4, 6)])
CH = {"C": [48, 55, 64], "G7": [43, 53, 59], "F": [41, 57, 65], "Am": [45, 57, 64]}
BARS = ["C", "C", "C", "C", "G7", "G7", "C", "C", "F", "F", "C", "C",
        "F", "F", "C", "Am", "G7", "G7", "C", "C", "C", "G7", "C", "C"]
INTRO = 1  # compassos só de piano antes da melodia
beats = 3 * (len(BARS) + INTRO) + 3  # +1 compasso para o acorde final soar
q = (D - 0.4) / beats  # semínima, para a música terminar junto com o vídeo
print("andamento", round(60 / q, 1), "bpm")

mus = np.zeros(N + SR * 4, np.float32)


def add(sig, at):
    i = int(at * SR)
    if i < 0 or i >= len(mus):
        return
    j = min(len(mus), i + len(sig))
    mus[i:j] += sig[: j - i]


def piano(freq, dur, amp):
    n = int((dur + 1.4) * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k, a in [(1, 1), (2, .5), (3, .22), (4, .12), (5, .06)]:
        fk = freq * k * np.sqrt(1 + 0.0004 * k * k)  # leve inarmonicidade
        s += a * np.sin(2 * np.pi * fk * t) * np.exp(-t * (1.1 + 0.9 * k))
    env = np.minimum(1, t / 0.008) * np.where(t < dur, 1, np.exp(-(t - dur) * 5))
    return (s * env * amp).astype(np.float32)


def cordas(freqs, dur, amp):
    n = int((dur + 0.8) * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
    s = np.zeros(n)
    for fr in freqs:
        for det in (-0.006, 0, 0.006):
            ph = 2 * np.pi * fr * (1 + det) * np.cumsum(vib) / SR
            s += np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)
    env = np.minimum(1, t / 0.9) * np.where(t < dur, 1, np.exp(-(t - dur) * 4))
    return (s * env * amp / (3 * len(freqs))).astype(np.float32)


def celesta(freq, amp):
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t * 2.5) + .3 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t * 7)
    return (s * np.minimum(1, t / 0.003) * amp).astype(np.float32)


t0 = 0.2
# acompanhamento: acorde quebrado em colcheias (baixo–quinta–décima–quinta…)
for b, c in enumerate([BARS[0]] * INTRO + BARS + [BARS[-1]]):
    nt = CH[c]
    pat = [nt[0], nt[1], nt[2], nt[1] + 12, nt[2], nt[1]]
    bar_t = t0 + b * 3 * q
    for i, m in enumerate(pat):
        add(piano(f(m), q * 0.9, 0.10 if i else 0.15), bar_t + i * q / 2)
    if b >= INTRO + 8:  # cordas entram e crescem na segunda metade
        crescer = min(1, (b - INTRO - 8) / 6)
        add(cordas([f(x + 12) for x in nt], 3 * q, 0.05 + 0.07 * crescer), bar_t)
# melodia no piano (e celesta uma oitava acima no final)
tm = t0 + INTRO * 3 * q
for i, (m, d) in enumerate(MEL):
    add(piano(f(m + 12), d * q, 0.22), tm)
    if tm > D * 0.55:
        add(celesta(f(m + 24), 0.07), tm)
    tm += d * q

# brilho quando o presente abre (tempo antigo 3,3 s)
ta = new_of(3.3)
for i, n in enumerate([84, 88, 91, 96, 100]):
    add(celesta(f(n), 0.09), ta + i * 0.07)

# reverb: resposta ao impulso de ruído com decaimento de ~2,4 s, convolução por FFT
rng = np.random.default_rng(7)
ir_n = int(2.4 * SR)
ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 2.6)
ir[: int(0.02 * SR)] = 0
ir /= np.sqrt(np.sum(ir ** 2))
L = 1 << int(np.ceil(np.log2(len(mus) + ir_n)))
wet = np.fft.irfft(np.fft.rfft(mus, L) * np.fft.rfft(ir, L), L)[: len(mus)]
out = 0.75 * mus + 0.35 * wet
out = out[:N]

t = np.arange(N) / SR
out *= np.minimum(1, t / 0.4) * np.clip((D - t) / 1.0, 0, 1)
out = out / np.max(np.abs(out)) * 0.9
sf.write(os.path.join(ROOT, "public/marca/trilha.wav"), out.astype(np.float32), SR)
print("trilha", round(D, 2), "s; presente abre em", round(ta, 2))

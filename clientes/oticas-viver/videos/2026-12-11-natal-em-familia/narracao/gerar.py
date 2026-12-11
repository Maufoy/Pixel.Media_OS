# Gera a narração (Kokoro, voz pf_dora), o mapa de tempo para o vídeo e a trilha de Natal.
# Uso: python gerar.py <pasta-do-modelo-kokoro> ; escreve public/marca/narracao.wav, public/marca/trilha.wav e src/mapa-voz.json
import sys, json, re, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

KOK = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 24000
LEAD = 0.35  # a voz entra aos 0,35 s
VO = 0.15

# (texto falado, pausa depois, [(palavra falada, tempo da palavra na tela no código)])
CH = [
 ("Neste Natal,", .12, [("Neste", -0.1)]),
 ("o melhor presente da sua família...", .3, [("o", .79), ("melhor", .89), ("presente", 1.55), ("da", 1.97), ("sua", 2.11), ("família", 2.23)]),
 ("cabe numa caixinha.", 1.0, [("cabe", 2.85), ("numa", 3.05), ("caixinha", 3.19)]),
 ("É ver bem quem você ama.", .7, [("É", 3.97), ("ver", 4.05), ("bem", 4.13), ("quem", 4.25), ("você", 4.35), ("ama", 4.45)]),
 ("Quem da sua família está forçando a vista?", .6, [("Quem", 5.21), ("da", 5.39), ("sua", 5.59), ("família", 6.0), ("está", 6.16), ("forçando", 6.52), ("a", 7.26), ("vista", 7.46)]),
 ("Lente riscada, embaçada...", .3, [("Lente", 8.54), ("riscada", 8.96), ("embaçada", 9.34)]),
 ("armação torta, com fita...", .3, [("armação", 9.92), ("torta", 10.24), ("com", 10.5), ("fita", 10.66)]),
 ("grau vencido há anos.", .6, [("grau", 11.34), ("vencido", 11.7), ("há", 12.02), ("anos", 12.14)]),
 ("Comprar sozinho sai mais caro.", .4, [("Comprar", 13.06), ("sozinho", 13.3), ("sai", 13.8), ("mais", 14.04), ("caro", 14.3)]),
 ("Mas junto com a família,", .12, [("Mas", 15.2), ("junto", 15.38), ("com", 15.7), ("a", 15.8), ("família", 15.95)]),
 ("o desconto cresce!", .3, [("o", 16.48), ("desconto", 16.6), ("cresce", 16.96)]),
 ("Quanto mais gente participa, maior o desconto.", .6, [("Quanto", 17.72), ("mais", 17.9), ("gente", 18.16), ("participa", 18.38)]),
 ("Deixar pra depois", .1, [("Deixar", 19.41), ("pra", 19.75), ("depois", 19.95)]),
 ("não é economia:", .25, [("não", 20.81), ("é", 21.03), ("economia", 21.15)]),
 ("é Natal embaçado.", .7, [("é", 21.93), ("Natal", 22.13), ("embaçado", 22.63)]),
 ("A Óticas Vi e Ver traz o Natal em Família, com desconto progressivo.", .6, [("Óticas", 23.73), ("traz", 24.51), ("o", 24.73), ("Natal", 24.85), ("em", 25.43), ("Família", 25.61), ("com", 26.17), ("desconto", 26.29), ("progressivo", 26.43)]),
 ("Cada óculos sai mais barato:", .2, [("Cada", 27.08), ("óculos", 27.22), ("mais", 27.6), ("barato", 27.72)]),
 ("trinta por cento no primeiro, quarenta no segundo, e sessenta por cento no terceiro!", .5, [("trinta", 27.85), ("quarenta", 27.98), ("sessenta", 28.1), ("terceiro", 28.2)]),
 ("Pai, mãe e as crianças:", .12, [("Pai", 28.3), ("mãe", 28.6), ("e", 28.86), ("as", 28.96), ("crianças", 29.06)]),
 ("todo mundo economiza junto.", .4, [("todo", 29.48), ("mundo", 29.58), ("economiza", 29.72), ("junto", 29.96)]),
 ("E ainda parcela em até dez vezes, sem entrada.", .6, [("E", 30.98), ("ainda", 31.09), ("parcela", 31.41), ("em", 32.29), ("até", 32.45), ("dez", 32.61), ("sem", 32.9), ("entrada", 33.0)]),
 ("Comente no post: quero!", .4, [("Comente", 33.37), ("no", 33.75), ("post", 33.85), ("quero", 34.25)]),
 ("E nossa equipe te chama no Direct do Instagram.", .9, [("E", 35.74), ("nossa", 35.98), ("equipe", 36.24), ("te", 36.46), ("chama", 36.74), ("no", 37.58), ("Direct", 37.7), ("do", 38.12), ("Instagram", 38.18)]),
 ("Neste Natal, a economia é em família.", .5, [("Neste", 40.27), ("Natal", 40.53), ("a", 41.17), ("economia", 41.45), ("é", 41.83), ("em", 41.95), ("família", 42.07)]),
 ("Óticas Vi e Ver. Ver bem, viver melhor.", 0, [("Óticas", 42.9), ("melhor", 44.2)]),
]

k = Kokoro(os.path.join(KOK, "onnx/model.onnx"), os.path.join(KOK, "voices.npz"))

def trim(x, th=0.01):
    idx = np.where(np.abs(x) > th)[0]
    return x[max(0, idx[0] - 240): idx[-1] + 480] if len(idx) else x

out, anchors, cur = [], [(0.0, 0.0)], LEAD
out.append(np.zeros(int(LEAD * SR), np.float32))
for text, pause, words in CH:
    a, sr = k.create(text, voice="pf_dora", speed=1.02, lang="pt-br")
    a = trim(a.astype(np.float32))
    dur = len(a) / SR
    # posição de cada palavra: proporção de letras (pontuação pesa um pouco)
    toks = re.findall(r"[\wÀ-ÿ]+|[,.:!?…]+", text)
    wgt = [len(t) if re.match(r"[\wÀ-ÿ]", t) else 3 for t in toks]
    tot = sum(wgt) + 0.0
    pos, acc = {}, 0
    starts = []
    for t, w in zip(toks, wgt):
        if re.match(r"[\wÀ-ÿ]", t):
            starts.append((t, acc / tot * dur))
        acc += w
    si = 0
    for w, old in words:
        while si < len(starts) and starts[si][0].lower() != w.lower():
            si += 1
        assert si < len(starts), (w, text)
        anchors.append((old + VO, cur + starts[si][1]))
        si += 1
    out.append(a)
    out.append(np.zeros(int(pause * SR), np.float32))
    cur += dur + pause

voice = np.concatenate(out)
voice = voice / np.max(np.abs(voice)) * 0.9
end = len(voice) / SR + 1.4
sf.write(os.path.join(ROOT, "public/marca/narracao.wav"), voice, SR)

# mapa monotônico
mp = []
for o, n in sorted(anchors, key=lambda x: x[1]):
    if not mp or (o > mp[-1][0] + 0.01 and n > mp[-1][1] + 0.01):
        mp.append((round(o, 3), round(n, 3)))
mp.append((45.0, round(max(end, mp[-1][1] + 0.5), 3)))
json.dump({"anchors": mp, "duration": mp[-1][1]}, open(os.path.join(ROOT, "src/mapa-voz.json"), "w"))
print("duração", mp[-1][1], "âncoras", len(mp))

def new_of(old):
    for (o0, n0), (o1, n1) in zip(mp, mp[1:]):
        if o0 <= old <= o1:
            return n0 + (old - o0) / (o1 - o0) * (n1 - n0)
    return mp[-1][1]

# ───── trilha: Jingle Bells (domínio público) em sinos + guizos + acordes ─────
MSR = 44100
D = mp[-1][1]
N = int(D * MSR)
mus = np.zeros(N, np.float32)
q = 60 / 116.0
f = lambda n: 440 * 2 ** ((n - 69) / 12)
G4, A4, B4, C5, D5 = 67, 69, 71, 72, 74
L1 = [(B4,1),(B4,1),(B4,2),(B4,1),(B4,1),(B4,2),(B4,1),(D5,1),(G4,1.5),(A4,.5),(B4,4)]
L2 = [(C5,1),(C5,1),(C5,1.5),(C5,.5),(C5,1),(B4,1),(B4,1),(B4,.5),(B4,.5),(B4,1),(A4,1),(A4,1),(B4,1),(A4,2),(D5,2)]
L4 = [(C5,1),(C5,1),(C5,1.5),(C5,.5),(C5,1),(B4,1),(B4,1),(B4,.5),(B4,.5),(D5,1),(D5,1),(C5,1),(A4,1),(G4,4)]
MEL = L1 + L2 + L1 + L4
CH4 = {"G": [55, 59, 62], "C": [48, 52, 55], "A7": [57, 61, 64], "D7": [50, 54, 57, 60]}
BARS = ["G","G","G","G","C","G","A7","D7","G","G","G","G","C","G","D7","G"]

def bell(freq, dur, amp):
    n = int(min(dur, 2.5) * MSR); t = np.arange(n) / MSR
    s = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * dcy) for m, a, dcy in [(1, 1, 3), (2, .45, 5), (3, .2, 7), (4.2, .12, 9)])
    return (s * np.minimum(1, t / 0.004) * amp).astype(np.float32)
def pad(freqs, dur, amp):
    n = int(dur * MSR); t = np.arange(n) / MSR
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.3)
    return (sum(np.sin(2 * np.pi * fr * t) + .3 * np.sin(4 * np.pi * fr * t) for fr in freqs) * env * amp / len(freqs)).astype(np.float32)
def add(sig, at):
    i = int(at * MSR)
    if i >= N: return
    j = min(N, i + len(sig)); mus[i:j] += sig[: j - i]

rng = np.random.default_rng(3)
start = 0.0
song = sum(d for _, d in MEL) * q
while start < D:
    t0 = start
    for n, d in MEL:
        add(bell(f(n + 12), d * q + 0.6, 0.16), t0); t0 += d * q
    for b, c in enumerate(BARS):
        add(pad([f(x) for x in CH4[c]], 4 * q, 0.10), start + b * 4 * q)
        add(bell(f(CH4[c][0] - 12), 2 * q, 0.12), start + b * 4 * q)
        add(bell(f(CH4[c][0] - 12 + 7), 2 * q, 0.08), start + b * 4 * q + 2 * q)
    start += song
# guizos em cada tempo
nb = int(0.09 * MSR); sh = rng.standard_normal(nb).astype(np.float32); sh = np.diff(np.concatenate([[0], sh])) * np.exp(-np.arange(nb) / MSR * 40)
for i in range(int(D / q * 2)):
    add(sh * (0.05 if i % 2 else 0.08), i * q / 2)
# brilho quando o presente abre (tempo antigo 3,3 s)
ta = new_of(3.3)
for i, n in enumerate([84, 88, 91, 96, 100, 103]):
    add(bell(f(n), 1.2, 0.12), ta + i * 0.05)
# fade de entrada/saída; abaixa sob a voz (voz começa em LEAD) e sobe no fim
t = np.arange(N) / MSR
gain = np.minimum(1, t / 0.6) * np.clip((D - t) / 1.2, 0, 1)
mus *= gain
mus = mus / np.max(np.abs(mus)) * 0.9
sf.write(os.path.join(ROOT, "public/marca/trilha.wav"), mus, MSR)
print("presente abre em", round(ta, 2))

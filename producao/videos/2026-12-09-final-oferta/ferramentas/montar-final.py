# Corta o filme da VSL oferta (45s) só no final da oferta (cenas S7, S7b, S8) e condensa para ~8,6s,
# para fechar os vídeos 01, 05 e 06. Lê o index.html da VSL oferta e grava film/index.html deste projeto.
import re, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
FONTE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Users\aalfa\OneDrive\Documentos\Motion Editor\anuncio-videos-ia\vsl-oferta\film\index.html")
s = FONTE.read_text(encoding="utf-8")

# tempo antigo -> novo: S7 29,5-38 vira 0-3,5 (o "por" em 1,75); S7b 38-41,5 vira 3,5-5,6; S8 41,5-45 vira 5,6-8,6
OLD = [29.5, 31.05, 38.0, 41.5, 45.0]
NEW = [0.0, 1.75, 3.5, 5.6, 8.6]
END = NEW[-1]
CUES = {"preco": 1.75, "vagas": 3.5, "cta": 5.6}


def remap(t):
    for i in range(len(OLD) - 1):
        if OLD[i] <= t <= OLD[i + 1]:
            return NEW[i] + (t - OLD[i]) * (NEW[i + 1] - NEW[i]) / (OLD[i + 1] - OLD[i])
    raise ValueError(t)


assert abs(remap(31.05) - 1.75) < 1e-9 and abs(remap(45) - END) < 1e-9

# 1. tira a mídia do portfólio e as cenas S1 a S6 (tudo entre o fundo e o S7)
i = s.index("  <!-- mídia do portfólio"); k = s.index("  <!-- S7 · oferta")
s = s[:i] + s[k:]
# 2. tira o JS que monta o DOM das cenas antigas e as cenas S1 a S6
i = s.index("  /* ---------- montagem do DOM"); k = s.index("  const tl = gsap.timeline")
s = s[:i] + s[k:]
i = s.index("  /* ---------- S1 · gancho"); k = s.index("  /* ---------- S7 · oferta")
s = s[:i] + s[k:]

# 3. remapeia as batidas (B = 0,5s) e os tempos das seções
pat = re.compile(r"(?<![A-Za-z0-9_#])B(\d+(?:\.\d+)?)(?![\d])")
s = pat.sub(lambda m: "B" + f"{round(remap(float(m.group(1)) * 0.5) / 0.5, 3):g}", s)
R = [('id="s7" class="clip md-scene" data-start="29.5" data-duration="8.5"', 'id="s7" class="clip md-scene" data-start="0" data-duration="3.5"'),
     ('id="s7b" class="clip md-scene" data-start="38" data-duration="3.5"', 'id="s7b" class="clip md-scene" data-start="3.5" data-duration="2.1"'),
     ('id="s8" class="clip md-scene" data-start="41.5" data-duration="3.5"', 'id="s8" class="clip md-scene" data-start="5.6" data-duration="3"'),
     ('data-start="0" data-duration="45" data-width', f'data-start="0" data-duration="{END:g}" data-width'),
     ('<audio id="score" data-start="0" data-duration="45"', f'<audio id="score" data-start="0" data-duration="{END:g}"'),
     ("END = 45", f"END = {END:g}"),
     # as 10 vagas acendem mais rápido (a cena encolheu de 3,5s para 2,1s)
     ('const at = T("B7.9") + i * 0.25;', 'const at = T("B7.9") + i * 0.15;'),
     # o giro lento do cartão cabia em 6,5s; agora a cena tem 3,5s
     ("rotationY: 4, duration: 6.5,", "rotationY: 4, duration: 3,")]
for a, b in R:
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
s = s.replace('VSL "Vídeos editados com IA" (animatic)', 'final da oferta (R$499 por R$299, 10 primeiros) para fechar os vídeos 01, 05 e 06')
(AQUI / "film" / "index.html").write_text(s, encoding="utf-8")

# 4. beats.js com os cues novos
b = (AQUI / "film" / "assets" / "beats.js").read_text(encoding="utf-8")
b = re.sub(r'"cues": \{[^}]*\}', '"cues": ' + str(CUES).replace("'", '"'), b)
b = re.sub(r'"length": [\d.]+', f'"length": {END}', b)
b = re.sub(r'"music": [\d.]+', f'"music": {END}', b)
(AQUI / "film" / "assets" / "beats.js").write_text(b, encoding="utf-8")
print("ok", END, "s;", len(pat.findall(s)), "batidas")

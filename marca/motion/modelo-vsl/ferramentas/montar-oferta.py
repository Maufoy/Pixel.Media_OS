# Transforma o filme da VSL v2 (39s) na versão oferta (45s): remapeia batidas, ajusta segundos e troca o final.
import re
from pathlib import Path
p = Path(__file__).resolve().parent.parent / "film" / "index.html"
s = (p.parent.parent / "ferramentas" / "index-v2-base.html").read_text(encoding="utf-8")
OLD = [0, 30.12, 33, 38, 43, 48, 55, 71, 78]
NEW = [0, 30.12, 34, 40, 46, 52, 59, 76, 83]
def remap(b):
    for i in range(len(OLD) - 1):
        if OLD[i] <= b <= OLD[i + 1]:
            return NEW[i] + (b - OLD[i]) * (NEW[i + 1] - NEW[i]) / (OLD[i + 1] - OLD[i])
    raise ValueError(b)
pat = re.compile(r"(?<![A-Za-z0-9_#])B(\d+(?:\.\d+)?)(?![\d])")
s = pat.sub(lambda m: "B" + f"{round(remap(float(m.group(1))), 2):g}", s)
R = [('data-start="12" data-duration="4.5"', 'data-start="12" data-duration="5"', 5),
     ('<section id="s5b" class="clip md-scene" data-start="16.5" data-duration="7.5">', '<section id="s5b" class="clip md-scene" data-start="17" data-duration="9">', 1),
     ('<section id="s6" class="clip md-scene" data-start="24" data-duration="3.5">', '<section id="s6" class="clip md-scene" data-start="26" data-duration="3.5">', 1),
     ('id="v5" class="clip" data-start="16.5" data-duration="2.5"', 'id="v5" class="clip" data-start="17" data-duration="3"', 1),
     ('id="v6" class="clip" data-start="19" data-duration="2.5"', 'id="v6" class="clip" data-start="20" data-duration="3"', 1),
     ('id="v7" class="clip" data-start="21.5" data-duration="2.5"', 'id="v7" class="clip" data-start="23" data-duration="3"', 1),
     ('{ rotationY: 6, rotationX: 2, duration: 7.5, ease: "sine.inOut" }', '{ rotationY: 6, rotationX: 2, duration: 9, ease: "sine.inOut" }', 1),
     ('END = 39', 'END = 45', 1)]
for a, b, n in R:
    assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
new = (p.parent.parent / "ferramentas" / "final-oferta.html").read_text(encoding="utf-8")
html, js = new.split("<!-- JS -->")
i = s.index("  <!-- S7 · oferta"); j = s.index("  <div id=\"flash\"") if "<div id=\"flash\"" in s[i:] else None
k = s.index("</section>", s.index('<section id="s8"')) + len("</section>\n")
s = s[:i] + html.strip("\n") + "\n" + s[k:]
i = s.index("  /* ---------- S7 · oferta"); k = s.index("  MD.finish(tl);")
s = s[:i] + js.strip("\n") + "\n\n" + s[k:]
p.write_text(s, encoding="utf-8")
print("ok", len(pat.findall(s)), "batidas")

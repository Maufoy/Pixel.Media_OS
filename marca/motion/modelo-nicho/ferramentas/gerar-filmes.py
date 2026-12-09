# Gera clinica/film/index.html, loja/... e imobiliaria/... a partir de filme-modelo.html.
# T1-T3: batida em que cada linha da pergunta entra (medida nas pausas da voz, que começa em 0,1s).
from pathlib import Path
R = Path(__file__).resolve().parent.parent
modelo = (R / "ferramentas" / "filme-modelo.html").read_text(encoding="utf-8")
G = lambda w: f'<span class="gold">{w}</span>'
NICHOS = [
    ("clinica", "Clínica", "Tem " + G("clínica"), "e não tem " + G("tempo"), "de gravar " + G("vídeo?"), "B0.7", "B1.4", "B2.36"),
    ("loja", "Loja", "Tem " + G("loja"), "e só tem as " + G("fotos"), "dos " + G("produtos?"), "B0.7", "B1.66", "B3.56"),
    ("imobiliaria", "Imobiliária", "Tem " + G("imóvel"), "pra vender e", "nenhum " + G("vídeo") + " dele?", "B0.7", "B1.3", "B2.24"),
]
for slug, nome, l1, l2, l3, t1, t2, t3 in NICHOS:
    h = modelo.replace("{{NOME}}", nome)
    for k, v in dict(L1=l1, L2=l2, L3=l3, T1=t1, T2=t2, T3=t3).items():
        h = h.replace("{{" + k + "}}", v)
    assert "{{" not in h, slug
    (R / slug / "film" / "index.html").write_text(h, encoding="utf-8")
    print(slug, "ok")

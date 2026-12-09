# Monta as 10 telas do carrossel "Você não reconhece mais IA" (feito-por-humanos).
# Reaproveita a classe Tela e o juntar() do montador de por-dentro-da-pixel (camadas e texto editável no PhotoCraft).
# Uso: python montar.py            -> todas as telas + .pcraft
#      python montar.py 1,5 --so-png -> só as prévias PNG dessas telas
import math, os, random, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'por-dentro-da-pixel'))
import montar as M
from montar import Tela, TINTA, OURO_ESC, CREME, rgba, W, H

M.FOT, M.OUT_PNG, M.OUT_SVG = AQUI, os.path.join(AQUI, 'telas'), os.path.join(AQUI, 'svg')
PAPEL, MARCA = '#F4F1EA', '#D93A2B'  # marcador vermelho: as marcações "feitas à mão"
POSTER = Image.open(os.path.join(AQUI, 'poster', 'artificial-poster.png')).convert('RGBA')

def caber(t, k, sz, w):
    while M.fonte(k, sz).getlength(t) > w: sz -= 2
    return sz

def papel(s):
    s.cor(PAPEL)
    g = np.random.default_rng(s.n).normal(0, 7, (H, W, 1))  # grão leve: nada de fundo liso
    a = np.clip(np.asarray(s.fundo).astype(float)[..., :3] + g, 0, 255).astype(np.uint8)
    s.fundo = Image.fromarray(np.dstack([a, np.full((H, W), 255, np.uint8)]), 'RGBA')

def titulo(s, l1, l2, y=235, ali='l', cor1=TINTA, cor2=OURO_ESC, s1=112, s2=130):
    x = 540 if ali == 'c' else 64
    s.txt(x, y, l1, 'AN', caber(l1, 'AN', s1, 952), cor1, ali=ali, grande=True)
    sz2 = caber(l2, 'NW', s2, 952)
    s.txt(x, y + 30 + sz2, l2, 'NW', sz2, cor2, ali=ali, grande=True)
    return y + 30 + sz2

def impresso(s, box, x, y, w, rot=0, borda=12, gira=0):
    """Recorte do pôster como foto impressa (borda branca + sombra). Com rot=0 devolve pôster -> tela."""
    c = POSTER.crop(box)
    if gira: c = c.rotate(gira, expand=True)
    h = round(c.height * w / c.width); c = c.resize((w, h), Image.LANCZOS)
    f = Image.new('RGBA', (w + 2 * borda, h + 2 * borda), (255, 255, 255, 255)); f.paste(c, (borda, borda))
    m = 60; L = Image.new('RGBA', (f.width + 2 * m, f.height + 2 * m))
    L.alpha_composite(Image.new('RGBA', f.size, (60, 35, 15, 120)), (m + 6, m + 16)); L = L.filter(ImageFilter.GaussianBlur(16))
    L.alpha_composite(f, (m, m))
    if rot: L = L.rotate(rot, Image.BICUBIC, expand=True)
    cx, cy = x + f.width / 2, y + f.height / 2
    s.fundo.alpha_composite(L, (round(cx - L.width / 2), round(cy - L.height / 2)))
    k = w / (box[2] - box[0])
    return lambda px, py: (x + borda + (px - box[0]) * k, y + borda + (py - box[1]) * k)

def traco(s, pts, larg=7, cor=MARCA, camada=None):
    S = 3; L = Image.new('RGBA', (W * S, H * S)); d = ImageDraw.Draw(L)
    d.line([(x * S, y * S) for x, y in pts], fill=rgba(cor, 235), width=larg * S, joint='curve')
    for x, y in (pts[0], pts[-1]): r = larg * S / 2; d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=rgba(cor, 235))
    (camada if camada is not None else s.fundo).alpha_composite(L.resize((W, H), Image.LANCZOS))

def circulo(s, cx, cy, rx, ry, seed=1, larg=7):
    """Círculo de marcador: torto, passa um pouco do ponto de partida."""
    r = random.Random(seed); a0 = r.uniform(0, 6.28); fz = [r.uniform(0, 6.28) for _ in range(2)]; pts = []
    for i in range(121):
        t = a0 + (2 * math.pi + 0.6) * i / 120
        k = 1 + 0.05 * math.sin(2 * t + fz[0]) + 0.03 * math.sin(3 * t + fz[1]) + 0.08 * i / 120
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    traco(s, pts, larg)

def seta(s, x0, y0, x1, y1, curva=0.3, larg=6):
    mx, my = (x0 + x1) / 2 - (y1 - y0) * curva, (y0 + y1) / 2 + (x1 - x0) * curva
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1) for t in [i / 40 for i in range(41)]]
    traco(s, pts, larg)
    ang = math.atan2(y1 - pts[-4][1], x1 - pts[-4][0])
    for d in (2.6, -2.6): traco(s, [(x1, y1), (x1 + 34 * math.cos(ang + d), y1 + 34 * math.sin(ang + d))], larg)

def sublinha(s, x0, x1, y, seed=3):
    r = random.Random(seed); traco(s, [(x0 + (x1 - x0) * i / 20, y + 5 * math.sin(i / 3 + r.uniform(0, 3))) for i in range(21)], 8)

def contador(s, x, y, n, cor=MARCA): s.txt(x, y, str(n), 'AN', 46, cor, ali='c')

# ================= telas =================
def t1():
    s = Tela(1, 'capa'); papel(s); s.logo(escuro=True)
    titulo(s, 'VOCÊ NÃO RECONHECE', 'mais IA.', ali='c', s2=150)
    s.txt(540, 490, 'Esse pôster do filme do Sam Altman prova.', 'DM', 34, TINTA, ali='c')
    impresso(s, (0, 0, 1290, 1877), 288, 535, 492, rot=-3)
    s.txt(944, 735, 'IA?', 'NW', 64, MARCA, ali='c')
    seta(s, 930, 760, 800, 860, curva=-0.35)
    s.txt(1016, 1300, 'Arrasta →', 'DX', 28, TINTA, ali='r')
    return s

def t2():
    s = Tela(2, 'pintado-a-mao'); papel(s); s.logo(escuro=True)
    titulo(s, 'ELE FOI PINTADO', 'à mão.', s2=150)
    sublinha(s, 64, 400, 448)
    impresso(s, (0, 0, 1290, 1877), 64, 480, 460, rot=2)
    y = s.txt(590, 580, 'É o pôster de Artificial, o filme sobre o homem por trás do ChatGPT.', 'DR', 36, TINTA, w=426, lh=50)
    y = s.txt(590, y + 90, 'O Andrew Garfield faz o Sam Altman.', 'DR', 36, TINTA, w=426, lh=50)
    s.txt(590, y + 90, 'Estreia em 25/12 nos EUA.', 'DX', 36, TINTA, w=426, lh=50)
    return s

def t3():
    s = Tela(3, 'o-artista'); papel(s); s.logo(escuro=True)
    titulo(s, 'A CARA DE IA', 'foi encomendada.')
    impresso(s, (640, 560, 1160, 1080), 560, 500, 440, rot=-2.5)
    y = s.txt(64, 560, 'A Neon chamou o Mike Thompson, ilustrador que já trabalhou pra Netflix e Marvel.', 'DR', 36, TINTA, w=450, lh=50)
    y = s.txt(64, y + 90, 'Ele pintou cada centímetro com caneta digital.', 'DR', 36, TINTA, w=450, lh=50)
    y = s.txt(64, y + 100, 'Nenhum prompt.', 'DX', 44, TINTA)
    sublinha(s, 64, 64 + M.fonte('DX', 44).getlength('Nenhum prompt.'), y + 18, seed=5)
    return s

def t4():
    s = Tela(4, 'desafio'); papel(s); s.logo(escuro=True)
    titulo(s, 'ACHE OS 4 ERROS', 'antes de passar.', ali='c', s2=110)
    impresso(s, (0, 0, 1290, 1877), 252, 420, 576, rot=1)
    return s

def t5():
    s = Tela(5, 'os-4-erros'); papel(s); s.logo(escuro=True)
    titulo(s, 'OS 4 ERROS,', 'pintados de propósito.', s2=104)
    p = impresso(s, (0, 0, 1290, 1877), 64, 440, 540)
    alvos = [((215, 600), 90, 38), ((282, 152), 30, 22), ((360, 960), 62, 50), ((835, 470), 42, 56)]
    for i, ((px, py), rx, ry) in enumerate(alvos):
        cx, cy = p(px, py); circulo(s, cx, cy, rx, ry, seed=i + 1)
        contador(s, cx - rx - 26 if i == 3 else cx + rx + 26, cy - ry + 10, i + 1)
    itens = ['A Golden Gate meio afundada.', 'O avião de cabeça pra baixo.', 'A estrada que acaba no morro.', 'O Garfield com pele de cera e olhar morto.']
    y = 560
    for i, t in enumerate(itens):
        contador(s, 664, y + 4, i + 1)
        y = s.txt(710, y, t, 'DM', 32, TINTA, w=306, lh=42) + 150
    return s

def t6():
    s = Tela(6, 'segredos'); papel(s); s.logo(escuro=True)
    titulo(s, 'E OS SEGREDOS', 'que ninguém viu.')
    p = impresso(s, (610, 540, 800, 800), 64, 450, 400)
    cx, cy = p(701, 663); circulo(s, cx, cy, 90, 70, seed=7)
    s.txt(64, 1070, 'Um rosto de Pinóquio no tronco.', 'DM', 32, TINTA, w=420, lh=42)
    p = impresso(s, (300, 0, 620, 230), 546, 450, 470)
    cx, cy = p(345, 118); circulo(s, cx, cy, 60, 50, seed=8)
    s.txt(546, 860, 'Galhos com olhos: são cobras.', 'DM', 32, TINTA, w=470, lh=42)
    impresso(s, (1222, 1712, 1290, 1877), 546, 920, 470, gira=-90)
    s.txt(546, 1180, 'Na borda, em letra de contrato: “Artwork made by humans”.', 'DM', 32, TINTA, w=470, lh=42)
    return s

def t7():
    s = Tela(7, 'acusaram'); g = POSTER.crop((0, 880, 420, 1405)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4))
    v = np.linspace(0.62, 0.88, H)[:, None, None]  # escurece de cima (0,62) pra baixo (0,88) em marrom quente
    a = np.asarray(g.convert('RGB')).astype(float) * (1 - v) + np.array([28, 20, 14]) * v
    s.fundo = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA'); s.logo()
    titulo(s, 'MESMO ASSIM,', 'acusaram ele de usar IA.', y=300, cor1='#FFFFFF', cor2=CREME, s2=110)
    y = s.txt(64, 620, 'Pediram prova. Apontaram até as folhinhas de grama: detalhadas demais pra mão humana.', 'DR', 40, '#FFFFFF', w=952, lh=56)
    s.txt(64, y + 110, 'A Neon soltou o vídeo do making-of poucas horas depois.', 'DX', 40, CREME, w=952, lh=56)
    p = impresso(s, (0, 1180, 240, 1420), 590, 850, 400, rot=-2)  # a grama "perfeita demais"
    return s

def carimbo(s, cx, cy, d=360, rot=-10):
    L = Image.new('RGBA', (d + 40, d + 40)); dr = ImageDraw.Draw(L); c = (d + 40) / 2; cor = rgba(MARCA)
    for r, w in ((d / 2, 10), (d / 2 - 22, 4)): dr.ellipse((c - r, c - r, c + r, c + r), outline=cor, width=w)
    for t, sz, yy in (('FEITO', 70, -78), ('POR', 46, 0), ('HUMANOS', 70, 74)):
        dr.text((c, c + yy), t, font=M.fonte('AN', sz), fill=cor, anchor='mm')
    ruido = np.random.default_rng(4).random((d + 40, d + 40)) > 0.12  # falhas de tinta
    al = np.asarray(L.getchannel('A')) * ruido; L.putalpha(Image.fromarray(al.astype(np.uint8)))
    L = L.rotate(rot, Image.BICUBIC, expand=True)
    s.fundo.alpha_composite(L, (round(cx - L.width / 2), round(cy - L.height / 2)))

def t8():
    s = Tela(8, 'selo'); papel(s); s.logo(escuro=True)
    titulo(s, '“FEITO POR HUMANOS”', 'virou selo, igual “orgânico”.', s2=96)
    carimbo(s, 250, 690)
    y = 540
    for marca, t in (('Dove', 'Jurou nunca usar IA pra mostrar mulheres.'), ('Aerie', 'Prometeu o mesmo. Virou o post mais curtido da marca.'), ('iHeartRadio', 'Vende “garantido humano”.')):
        s.txt(500, y, marca, 'DX', 34, TINTA)
        y = s.txt(500, y + 46, t, 'DR', 32, TINTA, w=516, lh=42) + 90
    s.txt(64, 1170, 'Quando tudo pode ser IA, provar que não é vira argumento de venda.', 'DM', 36, TINTA, w=952, lh=50)
    return s

def t9():
    s = Tela(9, 'o-dado'); papel(s); s.logo(escuro=True)
    s.txt(64, 190, 'ESTUDO · WASHINGTON STATE UNIVERSITY · 2024', 'DX', 24, OURO_ESC)
    titulo(s, 'A PALAVRA “IA”', 'espantou comprador.', y=300)
    d = ImageDraw.Draw(s.fundo)  # etiqueta de produto com sombra
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((150, 560, 950, 830), 28, fill=(60, 35, 15, 90))
    s.fundo.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle((140, 540, 940, 810), 28, fill=(255, 255, 255, 255)); d.ellipse((176, 655, 216, 695), fill=rgba(PAPEL))
    s.txt(260, 640, 'Smart TV 55"', 'DX', 44, TINTA)
    s.txt(260, 720, 'com inteligência artificial', 'DR', 44, TINTA)
    s.frente = Image.new('RGBA', (W, H)); s.corte = (len(s.textos), len(s.blocos), len(s.formas))  # o risco fica na frente do texto
    larg = M.fonte('DR', 44).getlength('com inteligência artificial')
    traco(s, [(250 + (larg + 20) * i / 20, 706 + 4 * math.sin(i / 2)) for i in range(21)], 9, camada=s.frente)
    y = s.txt(64, 930, 'Mais de 1.000 pessoas viram a mesma descrição, com e sem “inteligência artificial”. Com a expressão, menos gente quis comprar.', 'DR', 36, TINTA, w=952, lh=50)
    s.txt(64, y + 90, 'Em compra mais arriscada, o efeito foi ainda maior.', 'DX', 36, TINTA, w=952, lh=50)
    return s

def t10():
    s = Tela(10, 'intencao'); papel(s); s.logo(escuro=True)
    s.txt(64, 235, 'A IA DEIXOU O', 'AN', 112, TINTA, grande=True)
    s.txt(64, 355, 'BONITO BARATO.', 'AN', 112, TINTA, grande=True)
    s.txt(64, 470, 'Caro agora é a intenção.', 'NW', caber('Caro agora é a intenção.', 'NW', 96, 952), OURO_ESC, grande=True)
    p = impresso(s, (600, 520, 820, 820), 616, 540, 400)
    cx, cy = p(701, 663); circulo(s, cx, cy, 100, 80, seed=11)
    s.txt(64, 700, 'Ninguém pinta um Pinóquio num tronco por acaso.', 'NW', 56, TINTA, w=500, lh=68)
    s.forma(64, 1150, 952, 130, TINTA, raio=65)
    t = 'Manda pro amigo que jura que reconhece IA de longe.'
    s.txt(540, 1227, t, 'DX', caber(t, 'DX', 34, 880), '#FFFFFF', ali='c')
    return s

TELAS = [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10]
if __name__ == '__main__':
    sel = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else range(1, 11)
    for i in sel: TELAS[i - 1]().render(); print('tela', i, 'ok')
    if '--so-png' not in sys.argv:
        M.juntar(list(sel))
        pc = os.path.join(AQUI, 'photocraft'); nome = 'gerado-tela-' + '-'.join(f'{i:02d}' for i in sel) + '.pcraft'
        if list(sel) == list(range(1, 11)):
            final = os.path.join(pc, 'voce-nao-reconhece-ia.pcraft')
            if os.path.exists(final): raise SystemExit(f'{final} já existe (é o arquivo do fundador): o novo ficou em {nome}')
            shutil.move(os.path.join(pc, nome), final); print(final)

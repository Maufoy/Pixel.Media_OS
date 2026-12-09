# Monta as 10 telas do carrossel "Você não reconhece mais IA" como HISTÓRIA (v3, 30/11/2026).
# Cada tela tem uma imagem própria em tela cheia (cenas/ do Higgsfield + o pôster real) e o mesmo sistema:
# palavra-capítulo gigante em Anton no alto, cartão de vidro com o texto embaixo, recorte do pôster real como "prova".
# Reviravolta na tela 9: as imagens do post são de IA, menos o pôster.
# Versões anteriores: _v1-revista/ e _v2-museu/ (reprovadas).
# Uso: python montar.py            -> todas as telas + .pcraft
#      python montar.py 1,5 --so-png -> só as prévias PNG dessas telas
import math, os, random, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'por-dentro-da-pixel'))
import montar as M
from montar import Tela, rgba, W, H

M.FOT, M.OUT_PNG, M.OUT_SVG = AQUI, os.path.join(AQUI, 'telas'), os.path.join(AQUI, 'svg')
POSTER = Image.open(os.path.join(AQUI, 'poster', 'artificial-poster.png')).convert('RGB')
CREME, OURO = '#FFF4E0', '#F2C14E'
PAD = 64

def cena(n):
    """Cena final (2k) se existir; senão a de teste."""
    for nome in (f'cena-{n:02d}.png', f'cena-{n:02d}-teste.png'):
        p = os.path.join(AQUI, 'cenas', nome)
        if os.path.exists(p): return Image.open(p).convert('RGB')
    raise SystemExit(f'falta cenas/cena-{n:02d}.png')

def camada(s, img, x, y, nome):
    """Elemento em camada própria no PhotoCraft (PNG transparente), nunca no Fundo: dá pra mover."""
    pasta = os.path.join(AQUI, 'photocraft', '_camadas', 'soltas'); os.makedirs(pasta, exist_ok=True)
    arq = os.path.join(pasta, f'tela-{s.n:02d} {nome}.png'); img.save(arq)
    s.logos.append(dict(arq=arq, esc=1, centro=[x + img.width / 2, y + img.height / 2], img=img, pos=(round(x), round(y))))

def cobre_mapa(im, foco_y=0.5):
    """Ponto da imagem original -> ponto da tela, para o mesmo corte que cobre() faz."""
    k = max(W / im.width, H / im.height); x0 = (round(im.width * k) - W) // 2; y0 = round((round(im.height * k) - H) * foco_y)
    return lambda px, py: (px * k - x0, py * k - y0)

def cobre(im, foco_y=0.5):
    """Preenche 1080x1350 sem distorcer (corta o que sobra)."""
    k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = round((im.height - H) * foco_y)
    return im.crop((x0, y0, x0 + W, y0 + H))

def fundo(s, im, topo=150, base=210):
    """Imagem em tela cheia + escurecido no alto (capítulo) e embaixo (cartão) + grão."""
    a = np.asarray(im).astype(float)
    y = np.linspace(0, 1, H)[:, None, None]
    escuro = np.clip((0.38 - y) / 0.38, 0, 1) * topo / 255 + np.clip((y - 0.42) / 0.58, 0, 1) ** 1.3 * base / 255
    a = a * (1 - escuro) + np.array([20, 12, 8]) * escuro + np.random.default_rng(s.n).normal(0, 6, (H, W, 1))
    s.fundo = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')

def capitulo(s, palavra, y=345, sz=215):
    while M.fonte('AN', sz).getlength(palavra) > W - 2 * PAD: sz -= 4
    s.txt(PAD, y, palavra, 'AN', sz, CREME, grande=True)

def altura_cartao(blocos, w, pad=36, gap=14):
    alt = pad
    for t, k, sz, c in blocos: alt += len(M.quebra(t, k, sz, w - 2 * pad)) * round(sz * 1.36) + gap
    return alt + pad - gap

def cartao_base(s, blocos, base=1290, w=W - 2 * PAD):
    """Cartão de vidro escuro ancorado embaixo."""
    return s.cartao(PAD, base - altura_cartao(blocos, w), w, blocos, esc=True, a=0.42)

def prova(s, box, x, y, w, gira=4, legenda='no pôster original', gira_recorte=0, clarear=1.0):
    """Recorte do pôster real como foto colada, com legenda: ancora a teoria no que existe de verdade."""
    c = POSTER.crop(box)
    if gira_recorte: c = c.rotate(gira_recorte, expand=True)
    if clarear != 1: c = ImageEnhance.Brightness(c.filter(ImageFilter.GaussianBlur(0.8))).enhance(clarear)
    h = round(c.height * w / c.width); c = c.resize((w, h), Image.LANCZOS)
    b = 12; f = Image.new('RGBA', (w + 2 * b, h + 2 * b), (250, 246, 238, 255)); f.paste(c, (b, b))
    m = 50; L = Image.new('RGBA', (f.width + 2 * m, f.height + 2 * m))
    L.alpha_composite(Image.new('RGBA', f.size, (0, 0, 0, 150)), (m + 8, m + 16)); L = L.filter(ImageFilter.GaussianBlur(14))
    L.alpha_composite(f, (m, m)); L = L.rotate(gira, Image.BICUBIC, expand=True)
    camada(s, L, x + f.width / 2 - L.width / 2, y + f.height / 2 - L.height / 2, 'Prova do pôster')
    s.txt(x + 6, y + f.height + 44, legenda, 'DX', 24, CREME)

MARCA = '#E5372A'
def traco(s, pts, larg=8, cor=MARCA, onde=None):
    S = 3; L = Image.new('RGBA', (W * S, H * S)); d = ImageDraw.Draw(L)
    d.line([(x * S, y * S) for x, y in pts], fill=rgba(cor, 240), width=larg * S, joint='curve')
    for x, y in (pts[0], pts[-1]): r = larg * S / 2; d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=rgba(cor, 240))
    (onde if onde is not None else s.fundo).alpha_composite(L.resize((W, H), Image.LANCZOS))

def circulo(s, cx, cy, rx, ry, seed=1, larg=8, onde=None):
    """Círculo de marcador: torto, passa um pouco do ponto de partida."""
    r = random.Random(seed); a0 = r.uniform(0, 6.28); fz = [r.uniform(0, 6.28) for _ in range(2)]; pts = []
    for i in range(121):
        t = a0 + (2 * math.pi + 0.6) * i / 120
        k = 1 + 0.05 * math.sin(2 * t + fz[0]) + 0.03 * math.sin(3 * t + fz[1]) + 0.08 * i / 120
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    traco(s, pts, larg, onde=onde)

def numero(s, cx, cy, n, r=22):
    caixa = [round(cx - r), round(cy - r), 2 * r, 2 * r]
    s.formas.append(dict(r=caixa, cor=MARCA, poli=[(cx + r * math.cos(a / 20 * math.pi), cy + r * math.sin(a / 20 * math.pi)) for a in range(40)],
                         cmd=dict(kind='ellipse', rect=caixa, fill=MARCA, stroke=None, name=f'Número {n}')))
    s.txt(cx, cy + round(r * 0.42), str(n), 'DX', round(r * 1.1), '#FFFFFF', ali='c')

ROTULOS = [  # (área creme do rótulo x0,y0,x1,y1, topo do selo verde) na cena-08, 896x1120
    ((292, 482, 600, 735), 606), ((633, 487, 767, 715), 626), ((127, 525, 272, 715), 638), ((0, 520, 120, 710), 634),
    ((789, 527, 896, 710), 636), ((711, 228, 845, 325), 276), ((461, 265, 578, 330), 294), ((585, 265, 690, 330), 294),
    ((217, 258, 330, 335), 292), ((335, 258, 448, 335), 292), ((0, 975, 105, 1085), 1026), ((113, 975, 263, 1085), 1026),
    ((268, 985, 483, 1090), 1030), ((497, 970, 718, 1085), 1018), ((722, 970, 896, 1085), 1018)]
PRECOS = [(18, 378, 'R$ 49,90'), (150, 378, 'R$ 79,90'), (726, 378, 'R$ 129,90')]  # na beira da prateleira de cima: a de baixo fica atrás do cartão

def rotular(im):
    """Escreve ORGÂNICO / PREMIUM nos rótulos vazios e põe etiquetas de preço salgado (texto em código, não da IA)."""
    im = im.copy(); d = ImageDraw.Draw(im); verde = (31, 77, 43); k = im.width / 896  # medidas na cena de 896px
    for caixa, selo in ROTULOS:
        (x0, y0, x1, y1), selo = [v * k for v in caixa], selo * k
        w = (x1 - x0) * 0.8; banda = selo - y0 - 10
        sz = max(10, min(round(banda * 0.55), round(80 * k)))
        while M.fonte('NW', sz).getlength('Orgânico') > w and sz > 8: sz -= 1
        cx = (x0 + x1) / 2
        d.text((cx, y0 + 8 * k + sz * 0.95), 'Orgânico', font=M.fonte('NW', sz), fill=verde, anchor='ms')
        sp = max(8, round(sz * 0.32))
        if banda > sz * 1.25 + sp: d.text((cx, y0 + 14 * k + sz * 1.05 + sp), 'P R E M I U M', font=M.fonte('DX', sp), fill=verde, anchor='ms')
    return im

def precos(s, im, foco_y=0.5):
    """Etiquetas de preço como forma + texto editável, no lugar certo da prateleira depois do corte."""
    mapa = cobre_mapa(im, foco_y); k = im.width / 896
    for x, y, t in PRECOS:
        X, Y = mapa(x * k, y * k); w = round(M.fonte('DX', 26).getlength(t) + 24)
        caixa = [round(X), round(Y), w, 46]
        s.formas.append(dict(r=caixa, cor='#FFD640', cmd=dict(kind='rect', rect=caixa, fill='#FFD640', stroke=None, name=f'Etiqueta {t}')))
        s.txt(round(X) + 12, round(Y) + 34, t, 'DX', 26, '#1C140E')

def virar_aviao(im):
    """Na cena-06 o avião saiu normal: gira só o recorte dele 180° (com borda suave) pra voar de cabeça pra baixo."""
    k = im.width / 896  # coordenadas medidas na cena de teste (896x1120); a ampliada é proporcional
    im = im.copy(); box = tuple(round(v * k) for v in (578, 198, 650, 250))
    p = im.crop(box).rotate(180); m = Image.new('L', p.size, 0); ImageDraw.Draw(m).ellipse((4 * k, 4 * k, p.width - 4 * k, p.height - 4 * k), fill=255)
    im.paste(p, box[:2], m.filter(ImageFilter.GaussianBlur(5 * k))); return im

def selo_ia(s, x, y):
    """Selo 'Informações de IA' no jeito do Instagram, todo em camadas editáveis no PhotoCraft:
    pílula (forma), brilho de 4 pontas (forma estrela) e texto. Dá pra mover as três juntas."""
    w, h, tinta = 470, 82, '#1C1510'
    s.formas.append(dict(r=[x, y, w, h], cor='#FFFFFF', raio=h // 2,
                         cmd=dict(kind='roundedRect', rect=[x, y, w, h], radii=h // 2, fill='#FFFFFF', stroke=None, name='Selo IA · pílula')))
    cx, cy, r = x + 46, y + h // 2, 21; ri = 6
    pts = [(cx + (r if i % 2 == 0 else ri) * math.cos(math.radians(-90 + 45 * i)), cy + (r if i % 2 == 0 else ri) * math.sin(math.radians(-90 + 45 * i))) for i in range(8)]
    s.formas.append(dict(r=[cx - r, cy - r, 2 * r, 2 * r], cor=tinta, poli=pts,
                         cmd=dict(kind='star', sides=4, starRatio=ri / r, rect=[cx - r, cy - r, 2 * r, 2 * r], fill=tinta, stroke=None, name='Selo IA · brilho')))
    s.txt(x + 84, y + 54, 'Informações de IA', 'DM', 40, tinta)

def nova(n, nome, im, **kw):
    s = Tela(n, nome); fundo(s, im, **kw); s.logo(); return s

def meta(t): return (t, 'DM', 24, '#E9D9BF')
def corpo(t): return (t, 'DR', 32, CREME)
def fala(t): return (t, 'NW', 40, OURO)

# ---------------- telas ----------------
def t1():
    s = nova(1, 'capa', cobre(POSTER.crop((430, 370, 1250, 1395)), 0.0), topo=120, base=235)
    selo_ia(s, PAD, 700)  # abaixo da mão: não cobre o rosto nem o Pinóquio do tronco
    # capa 30/11: "6 secrets are hidden in this Sam Altman poster. You missed all 6." = 81.6 no hookscore
    s.txt(PAD, 1015, 'ESSE PÔSTER ESCONDE', 'AN', 112, CREME, grande=True)
    s.txt(PAD, 1180, '6 segredos.', 'NW', 170, OURO, grande=True)
    s.txt(PAD, 1262, 'É o filme do Sam Altman. E você não viu nenhum. Arrasta.', 'DM', 30, CREME)
    return s

def t2():
    s = nova(2, 'antes', cobre(POSTER.crop((0, 380, 1290, 1877)), 0.0), topo=170)
    s.txt(PAD, 270, 'antes de qualquer coisa:', 'NW', 92, CREME, grande=True)
    cartao_base(s, [corpo('Esse é o pôster de Artificial, o filme sobre a OpenAI. O Andrew Garfield, o ex-Homem-Aranha, faz o Sam Altman, o dono do ChatGPT.'),
                    corpo('A Neon soltou o pôster em 19/11. E a internet jurou que era IA.')])
    return s

def t3():
    s = nova(3, 'plot-twist', cobre(cena(3), 0.5))
    capitulo(s, 'PLOT TWIST')
    cartao_base(s, [corpo('Não era IA. A Neon chamou o ilustrador Mike Thompson pra pintar um pôster com cara de IA ruim. De propósito.'),
                    corpo('Caneta digital, Photoshop e Corel. Nenhum prompt.'),
                    fala('“Um humano imitando a IA, que imita humanos.” Mike Thompson')])
    return s

def t4():
    s = nova(4, 'pinoquio', cobre(cena(4), 0.5))
    capitulo(s, 'PINÓQUIO')
    prova(s, (640, 590, 775, 760), 720, 400, 250)
    cartao_base(s, [corpo('Segredo nº 1: tem um rosto de Pinóquio no tronco, do lado do Garfield.'),
                    corpo('A teoria da galera: é um recado sobre a demissão do Altman em 2023. O conselho da OpenAI disse que ele “não foi consistentemente sincero”.'),
                    meta('Teoria dos fãs. A Neon não confirmou.')])
    return s

def t5():
    s = nova(5, 'agua', cobre(cena(5), 0.5))
    capitulo(s, 'ÁGUA')
    prova(s, (0, 520, 470, 720), 600, 400, 400, gira=-3)
    cartao_base(s, [corpo('Segredo nº 2: a Golden Gate está meio afundada.'),
                    corpo('A nossa teoria: é a sede da IA. Servidor esquenta e é resfriado com água. Cada 20 a 50 perguntas ao ChatGPT gastam cerca de meio litro.'),
                    meta('Estimativa: UC Riverside, 2023. A leitura é nossa.')])
    return s

def t6():
    s = nova(6, 'cobras', cobre(virar_aviao(cena(6)), 0.5))
    capitulo(s, 'COBRAS')
    prova(s, (300, 0, 620, 230), 620, 400, 380, gira=3)
    cartao_base(s, [corpo('Segredos 3, 4 e 5: os galhos são cobras, o símbolo mais velho de tentação e engano.'),
                    corpo('O avião voa de cabeça pra baixo. E a estrada acaba num morro: pra onde a IA vai, ninguém sabe.'),
                    meta('Leituras nossas. A arte não veio com legenda.')])
    return s

def t7():
    s = nova(7, 'fraude', cobre(cena(7), 0.5))
    capitulo(s, 'FRAUDE')
    prova(s, (1222, 1700, 1290, 1877), 560, 410, 440, gira=-3, gira_recorte=-90, clarear=2.3)
    cartao_base(s, [corpo('Segredo nº 6: na borda, em letra miúda, está escrito “Artwork made by humans”.'),
                    corpo('Mesmo assim, chamaram o artista de fraude e pediram prova. Ele resumiu assim:'),
                    fala('“Ou eu era o maior artista de todos os tempos, ou uma fraude.”')])
    return s

def t8():
    im = cena(8); s = nova(8, 'organico', cobre(rotular(im), 0.5)); precos(s, im)
    capitulo(s, 'ORGÂNICO')
    cartao_base(s, [corpo('“Feito por humanos” virou selo, igual “orgânico”: o produto premium, que custa mais e é pra quem pode pagar.'),
                    corpo('A Dove jurou não usar IA pra mostrar mulheres. A Aerie também, e virou o post mais curtido da marca.'),
                    corpo('E num estudo de 2024, escrever “inteligência artificial” no produto fez menos gente querer comprar.'),
                    meta('Estudo: Washington State University.')])
    return s

ELEMENTOS = [((701, 663), 70, 90, 'O Pinóquio'), ((206, 600), 215, 75, 'A ponte'), ((470, 75), 140, 85, 'As cobras'),
             ((282, 152), 55, 40, 'O avião'), ((370, 960), 120, 95, 'A estrada'), ((1262, 1790), 40, 110, 'A assinatura')]

def t9():
    s = Tela(9, 'percebeu'); s.fundo = Image.new('RGBA', (W, H), (24, 15, 10, 255)); s.logo()
    s.txt(PAD, 250, 'PERCEBEU?', 'AN', 150, CREME, grande=True)
    ph = 1030; pw = round(1290 * ph / 1877); px, py = 40, 295  # pôster inteiro, sem cortar a assinatura
    m = 40; P = Image.new('RGBA', (pw + 2 * m, ph + 2 * m))
    ImageDraw.Draw(P).rectangle((m + 8, m + 14, m + pw + 8, m + ph + 14), fill=(0, 0, 0, 160)); P = P.filter(ImageFilter.GaussianBlur(16))
    P.alpha_composite(POSTER.resize((pw, ph), Image.LANCZOS).convert('RGBA'), (m, m))
    camada(s, P, px - m, py - m, 'Pôster original')
    marc = Image.new('RGBA', (W, H)); k = pw / 1290
    for i, ((x, y), rx, ry, _) in enumerate(ELEMENTOS):
        cx, cy = px + x * k, py + y * k; circulo(s, cx, cy, rx * k + 10, ry * k + 10, seed=i + 3, onde=marc)
        nx = cx - rx * k - 26 if i == 5 else cx + rx * k + 22
        numero(s, min(nx, px + pw - 10), max(cy - ry * k - 6, py + 26), i + 1)
    bb = marc.getbbox(); camada(s, marc.crop(bb), bb[0], bb[1], 'Marcações')
    x0 = px + pw + 34; y = 360
    for i, (_, _, _, nome) in enumerate(ELEMENTOS):
        numero(s, x0 + 22, y - 10, i + 1, r=20); s.txt(x0 + 54, y, nome, 'DM', 28, CREME); y += 66
    y = s.txt(x0, y + 50, 'Tava tudo aí.', 'NW', 40, OURO)
    s.txt(x0, y + 70, 'E o resto das imagens deste post? Tudo feito por IA. Só o pôster é humano.', 'DR', 29, CREME, w=W - x0 - 30, lh=40)
    return s

def t10():
    s = nova(10, 'intencao', cobre(POSTER.crop((0, 380, 1290, 1877)), 0.0), topo=200, base=225)
    capitulo(s, 'INTENÇÃO')
    s.txt(PAD, 450, 'A IA deixou o bonito barato.', 'NW', 64, CREME, grande=True)
    s.txt(PAD, 530, 'Caro agora é a intenção.', 'NW', 64, OURO, grande=True)
    cartao_base(s, [corpo('Ninguém pinta um Pinóquio num tronco por acaso.'),
                    fala('Salva e manda pro amigo que jura que reconhece IA de longe.')])
    return s

TELAS = [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10]
if __name__ == '__main__':
    sel = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else range(1, 11)
    for i in sel: TELAS[i - 1]().render(); print('tela', i, 'ok')
    if '--so-png' not in sys.argv:
        M.juntar(list(sel))
        pc = os.path.join(AQUI, 'photocraft'); nome = 'gerado-tela-' + '-'.join(f'{i:02d}' for i in sel) + '.pcraft'
        if list(sel) == list(range(1, 11)):
            final = os.path.join(pc, 'voce-nao-reconhece-ia-historia.pcraft')
            if os.path.exists(final): raise SystemExit(f'{final} já existe (é o arquivo do fundador): o novo ficou em {nome}')
            shutil.move(os.path.join(pc, nome), final); print(final)

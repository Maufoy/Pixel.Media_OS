# Monta as 10 telas do carrossel "Você não reconhece mais IA" no mundo MUSEU (v2, 30/11/2026).
# O pôster vira obra exposta: parede vinho, moldura dourada, luminária de quadro, plaquinhas de museu,
# audioguia numerado e uma corda de veludo que atravessa todas as telas na mesma altura (emenda o arrasto).
# Reaproveita a classe Tela e o juntar() de por-dentro-da-pixel (texto editável no PhotoCraft).
# A versão revista (reprovada) está em _v1-revista/.
# Uso: python montar.py            -> todas as telas + .pcraft
#      python montar.py 1,5 --so-png -> só as prévias PNG dessas telas
import os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'por-dentro-da-pixel'))
import montar as M
from montar import Tela, rgba, W, H

M.FOT, M.OUT_PNG, M.OUT_SVG = AQUI, os.path.join(AQUI, 'telas'), os.path.join(AQUI, 'svg')
POSTER = Image.open(os.path.join(AQUI, 'poster', 'artificial-poster.png')).convert('RGBA')

PAREDE = (90, 30, 34)                # vinho de galeria
VINIL, OURO = '#F3E6CF', '#F2C14E'   # letra de parede e destaque
TINTA, CINZA = '#2A1E14', '#6B5A48'  # texto da plaquinha (marrom, nunca preto)
PLACA = (247, 243, 234)
PONTO = '#D93A2B'                    # bolinha vermelha de "vendido"
ROD, CHAO = 1222, 1240               # rodapé e piso

# ---------------- mundo ----------------
def parede(s):
    rng = np.random.default_rng(s.n)
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(PAREDE, float) * (1.05 - 0.25 * y) + rng.normal(0, 4.5, (H, W, 1))  # escurece pra baixo + reboco
    s.fundo = Image.fromarray(np.broadcast_to(a, (H, W, 3)).clip(0, 255).astype(np.uint8)).convert('RGBA')

def holofote(s, cx, cy, rx, ry, forca=0.55):
    """Poça de luz quente na parede (clareia o que já está lá)."""
    yy, xx = np.mgrid[0:H, 0:W]
    k = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * 1.6)[..., None] * forca
    a = np.asarray(s.fundo).astype(float)
    a[..., :3] = a[..., :3] * (1 + k * 0.9) + np.array([255, 190, 120]) * k * 0.18
    s.fundo = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')

def sombra(s, box, off=(10, 22), blur=22, alpha=150):
    L = Image.new('RGBA', (W, H)); x0, y0, x1, y1 = box
    ImageDraw.Draw(L).rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), fill=(20, 6, 6, alpha))
    s.fundo.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur)))

def moldura(s, box, x, y, w, gira=0, luminaria=True):
    """Recorte do pôster numa moldura dourada, com holofote e luminária de quadro. Devolve (pôster -> tela, caixa)."""
    c = POSTER.crop(box)
    if gira: c = c.rotate(gira, expand=True)
    if box[0] > 1200: c = ImageEnhance.Brightness(c.filter(ImageFilter.GaussianBlur(0.8))).enhance(2.3)  # a assinatura é quase preta no original
    h = round(c.height * w / c.width); c = c.resize((w, h), Image.LANCZOS)
    f = 26 if w > 380 else 18
    X0, Y0, X1, Y1 = x - f, y - f, x + w + f, y + h + f
    holofote(s, (X0 + X1) / 2, Y0 + (Y1 - Y0) * 0.35, (X1 - X0) * 0.95, (Y1 - Y0) * 0.85)
    sombra(s, (X0, Y0, X1, Y1))
    d = ImageDraw.Draw(s.fundo)
    tons = ['#5E4314', '#B8892E', '#F2D27A', '#D9AE4C', '#8A6420', '#4A3410']  # de fora pra dentro: friso, brilho, sombra
    for i, t in enumerate(tons):
        o = round(i * f / len(tons)); d.rectangle((X0 + o, Y0 + o, X1 - o - 1, Y1 - o - 1), fill=rgba(t))
    s.fundo.alpha_composite(c, (x, y))
    d.rectangle((x - 1, y - 1, x + w, y + h), outline=(40, 25, 8, 255), width=2)
    if luminaria:  # barra de latão acima do quadro, com o facho caindo na obra
        lw = round((X1 - X0) * 0.42); lx = (X0 + X1) // 2 - lw // 2
        facho = Image.new('RGBA', (W, H))
        ImageDraw.Draw(facho).polygon([(lx + 10, Y0 - 16), (lx + lw - 10, Y0 - 16), (X1 - 20, Y0 + (Y1 - Y0) // 3), (X0 + 20, Y0 + (Y1 - Y0) // 3)], fill=(255, 220, 160, 34))
        s.fundo.alpha_composite(facho.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(s.fundo)
        d.line((lx + lw // 2, Y0 - 18, lx + lw // 2, Y0 - 2), fill=rgba('#8A6420'), width=6)
        d.rounded_rectangle((lx, Y0 - 32, lx + lw, Y0 - 16), 8, fill=rgba('#C9A24A'))
        d.rounded_rectangle((lx + 4, Y0 - 30, lx + lw - 4, Y0 - 25), 3, fill=rgba('#F2D27A'))
    k = w / (box[2] - box[0])  # só vale sem giro
    return (lambda px, py: (x + (px - box[0]) * k, y + (py - box[1]) * k)), (X0, Y0, X1, Y1)

def chao(s):
    """Rodapé, piso de madeira e a corda de veludo: postes nas emendas das telas, a corda cai no meio de cada uma."""
    d = ImageDraw.Draw(s.fundo)
    d.rectangle((0, ROD, W, CHAO), fill=(38, 24, 17, 255))
    rng = np.random.default_rng(99 + s.n); yy = np.arange(H - CHAO)[:, None, None]
    piso = np.array([70, 46, 30], float) * (0.75 + 0.25 * yy / (H - CHAO)) + rng.normal(0, 5, (H - CHAO, W, 1))
    for t in (22, 52, 92): piso[t:t + 2] *= 0.6  # emendas das tábuas, mais espaçadas perto da câmera
    s.fundo.alpha_composite(Image.fromarray(np.broadcast_to(piso, (H - CHAO, W, 3)).clip(0, 255).astype(np.uint8)).convert('RGBA'), (0, CHAO))
    S = 3; L = Image.new('RGBA', (W * S, H * S)); dl = ImageDraw.Draw(L)
    curva = [(x * S, (1112 + 62 * (1 - ((x - 540) / 540) ** 2)) * S) for x in range(-20, W + 21, 6)]
    for larg, cor, dy in ((30, (60, 8, 12, 255), 4), (24, (150, 24, 34, 255), 0), (7, (215, 80, 80, 200), -6)):  # veludo
        dl.line([(x, y + dy * S) for x, y in curva], fill=cor, width=larg * S, joint='curve')
    s.fundo.alpha_composite(L.resize((W, H), Image.LANCZOS))
    d = ImageDraw.Draw(s.fundo)
    for px in (0, W):  # postes de latão, metade em cada tela
        d.ellipse((px - 58, 1282, px + 58, 1312), fill=rgba('#6E5220'))
        d.rectangle((px - 15, 1105, px + 15, 1296), fill=rgba('#B8892E'))
        d.rectangle((px - 6, 1105, px + 2, 1296), fill=rgba('#F2D27A'))
        d.ellipse((px - 26, 1072, px + 26, 1124), fill=rgba('#C9A24A'))
        d.ellipse((px - 14, 1080, px + 4, 1098), fill=rgba('#F8E2A0'))

def badge(s, cx, cy, n, claro=False, r=30):
    """Número do audioguia."""
    d = ImageDraw.Draw(s.fundo)
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=rgba(TINTA if claro else VINIL))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(VINIL if claro else TINTA))
    s.txt(cx, cy + round(r * 0.42), str(n), 'DX', round(r * 1.15), TINTA if claro else VINIL, ali='c')

def placa(s, x, y, w, titulo=None, meta=None, corpo=None, ponto=False, pad=30):
    """Plaquinha de museu: título em itálico, ficha técnica, texto. Altura calculada pelo conteúdo."""
    partes = []  # (texto, fonte, tamanho, cor, entrelinha, espaço antes)
    if titulo: partes.append((titulo, 'NW', 40, TINTA, 46, 0))
    if meta: partes.append((meta, 'DM', 24, CINZA, 32, 12))
    for i, c in enumerate([corpo] if isinstance(corpo, str) else corpo or []):
        partes.append((c, 'DR', 30, TINTA, 40, 22 if i == 0 else 14))
    larg = w - 2 * pad; alt = pad; lay = []
    for t, k, sz, c, lh, esp in partes:
        alt += esp; n = len(M.quebra(t, k, sz, larg)); lay.append((t, k, sz, c, lh, alt + round(sz * 0.92))); alt += n * lh
    alt += pad - 8
    sombra(s, (x, y, x + w, y + alt), off=(6, 12), blur=14, alpha=170)
    ImageDraw.Draw(s.fundo).rectangle((x, y, x + w, y + alt), fill=PLACA + (255,))
    for t, k, sz, c, lh, off in lay: s.txt(x + pad, y + off, t, k, sz, c, w=larg, lh=lh)
    if ponto: ImageDraw.Draw(s.fundo).ellipse((x + w - 44, y + 18, x + w - 18, y + 44), fill=rgba(PONTO))
    return y + alt

def vinil(s, x, y, l1, l2=None, s1=96, s2=150, ali='l', w=952):
    """Letreiro de parede: linha creme + linha dourada (encolhe até caber)."""
    while M.fonte('NW', s1).getlength(l1) > w: s1 -= 2
    s.txt(x, y, l1, 'NW', s1, VINIL, ali=ali, grande=True)
    if not l2: return y
    while M.fonte('NW', s2).getlength(l2) > w: s2 -= 2
    s.txt(x, y + round(s2 * 0.98), l2, 'NW', s2, OURO, ali=ali, grande=True)
    return y + round(s2 * 0.98)

def seta(s, x0, y, x1, cor=VINIL, larg=5):
    d = ImageDraw.Draw(s.fundo); d.line((x0, y, x1, y), fill=rgba(cor), width=larg)
    d.line((x1, y, x1 - 18, y - 14), fill=rgba(cor), width=larg); d.line((x1, y, x1 - 18, y + 14), fill=rgba(cor), width=larg)

def nova(n, nome):
    s = Tela(n, nome); parede(s); s.logo(); return s

# ---------------- telas ----------------
def t1():
    s = nova(1, 'capa')
    vinil(s, 64, 200, 'Você não reconhece', 'mais IA.', s1=92, s2=150)
    moldura(s, (0, 0, 1290, 1877), 120, 470, 430)
    placa(s, 640, 610, 376, titulo='Sem título (IA?)', meta='2026 · Técnica: adivinha', corpo='Esse pôster do filme do Sam Altman prova.', ponto=True)
    s.txt(842, 1010, 'Arrasta', 'DX', 30, VINIL, ali='r'); seta(s, 860, 1000, 980)
    chao(s); return s

def t2():
    s = nova(2, 'pintado-a-mao')
    vinil(s, 64, 230, 'Foi pintado', 'à mão.', s1=104, s2=170)
    moldura(s, (640, 560, 1160, 1080), 600, 470, 390)
    placa(s, 64, 470, 470, titulo='Mike Thompson', meta='Ilustrador · Netflix, Marvel', corpo=['Caneta digital, Photoshop e Corel. Nenhum prompt.', 'Encomenda da Neon pro filme sobre o Sam Altman, o dono do ChatGPT. Estreia 25/12 nos EUA.'])
    s.txt(64, 990, '“Um humano imitando a IA,', 'NW', 46, VINIL)
    s.txt(64, 1046, 'que imita humanos.” Mike Thompson', 'NW', 46, VINIL)
    chao(s); return s

def t3():
    s = nova(3, 'desafio')
    vinil(s, 540, 190, 'Ache os 6 segredos', 'antes de passar.', s1=96, s2=104, ali='c')
    moldura(s, (0, 0, 1290, 1877), 285, 395, 510)
    chao(s); return s

ALVOS = [((701, 663), 'O Pinóquio'), ((206, 600), 'A ponte'), ((470, 70), 'As cobras'),
         ((282, 152), 'O avião'), ((400, 960), 'A estrada'), ((1262, 1790), 'A assinatura')]

def t4():
    s = nova(4, 'guia')
    vinil(s, 64, 190, 'Guia da obra.', 'Confere o placar.', s1=96, s2=104)
    p, _ = moldura(s, (0, 0, 1290, 1877), 90, 395, 480)
    for i, ((px, py), _) in enumerate(ALVOS):
        cx, cy = p(px, py); badge(s, min(cx, 90 + 480 - 22), min(cy, 395 + 698 - 22), i + 1, claro=True, r=22)
    y = 460
    for i, (_, nome) in enumerate(ALVOS):
        badge(s, 680, y - 12, i + 1, r=26); s.txt(726, y, nome, 'DM', 36, VINIL); y += 88
    s.txt(650, y + 20, 'Os significados estão nas próximas salas.', 'NW', 40, OURO, w=370, lh=48)
    chao(s); return s

def t5():
    s = nova(5, 'pinoquio')
    badge(s, 94, 196, 1, r=30); vinil(s, 144, 220, 'O Pinóquio', s1=110)
    moldura(s, (600, 520, 820, 820), 90, 340, 380)
    placa(s, 560, 380, 456, titulo='A teoria da galera', meta='Fãs nas redes · a Neon não confirmou',
          corpo=['O boneco que mente seria um recado sobre a demissão do Altman, em 2023.', 'O conselho da OpenAI disse que ele “não foi consistentemente sincero”.'])
    chao(s); return s

def t6():
    s = nova(6, 'ponte')
    badge(s, 94, 196, 2, r=30); vinil(s, 144, 220, 'A ponte afundada', s1=100)
    moldura(s, (0, 520, 470, 720), 90, 330, 900)
    placa(s, 64, 760, 952, titulo='Nossa teoria: a sede da IA', meta='Estimativa: UC Riverside, 2023',
          corpo='Servidor de IA esquenta e é resfriado com água. Cada 20 a 50 perguntas ao ChatGPT gastam cerca de meio litro.')
    chao(s); return s

def t7():
    s = nova(7, 'mais-recados')
    vinil(s, 64, 220, 'E os outros recados.', s1=100)
    itens = [((300, 0, 620, 230), 3, 'As cobras', 'Serpente: o símbolo mais velho de tentação e engano.'),
             ((222, 112, 342, 192), 4, 'O avião', 'De cabeça pra baixo, como a IA que não entende física.'),
             ((240, 860, 500, 1060), 5, 'A estrada', 'Acaba num morro. Pra onde a IA vai, ninguém sabe.')]
    for i, (box, n, t, c) in enumerate(itens):
        x = 64 + i * 330
        moldura(s, box, x + 18, 350, 262, luminaria=False)
        placa(s, x, 600, 300, titulo=f'{n}. {t}', corpo=c, pad=24)
    s.txt(64, 1040, 'Leituras nossas. A arte não veio com legenda.', 'DM', 28, VINIL)
    chao(s); return s

def t8():
    s = nova(8, 'assinatura')
    badge(s, 94, 196, 6, r=30); vinil(s, 144, 220, 'A assinatura', s1=110)
    moldura(s, (1222, 1712, 1290, 1877), 140, 330, 800, gira=-90, luminaria=False)
    placa(s, 64, 720, 952, titulo='“Artwork made by humans”', meta='Na borda do pôster, em letra de contrato',
          corpo='Arte feita por humanos. Mesmo assim, acusaram o artista de usar IA e pediram prova.', ponto=True)
    s.txt(64, 1005, '“Ou eu era o maior artista de todos os tempos,', 'NW', 38, VINIL)
    s.txt(64, 1052, 'ou uma fraude.” Mike Thompson, sobre os comentários', 'NW', 38, VINIL)
    chao(s); return s

def t9():
    s = nova(9, 'selo')
    vinil(s, 64, 215, '“Feito por humanos”', 'virou selo, igual “orgânico”.', s1=92, s2=80)
    y = 400
    for marca, c in (('Dove', 'Jurou nunca usar IA pra mostrar mulheres.'), ('Aerie', 'Prometeu o mesmo. Virou o post mais curtido da marca.'), ('iHeartRadio', 'Vende rádio “garantido humano”.')):
        y = placa(s, 64, y, 470, titulo=marca, corpo=c, pad=24) + 26
    s.txt(600, 470, 'E num estudo', 'NW', 52, OURO)
    y = s.txt(600, 530, 'de 2024, com mais de 1.000 pessoas,', 'NW', 52, OURO, w=416, lh=62)
    y = s.txt(600, y + 90, 'escrever “inteligência artificial” no produto fez menos gente querer comprar.', 'DR', 34, VINIL, w=416, lh=46)
    s.txt(600, y + 60, 'Washington State University', 'DM', 24, VINIL)
    chao(s); return s

def t10():
    s = nova(10, 'saida')
    brilho = Image.new('RGBA', (W, H)); ImageDraw.Draw(brilho).rounded_rectangle((760, 30, 1020, 118), 12, fill=(60, 255, 140, 90))
    s.fundo.alpha_composite(brilho.filter(ImageFilter.GaussianBlur(22))); d = ImageDraw.Draw(s.fundo)  # placa de SAÍDA acesa
    d.rounded_rectangle((776, 44, 1004, 104), 8, fill=rgba('#0E7A45')); d.rounded_rectangle((782, 50, 998, 98), 6, outline=rgba('#BFF5D2'), width=2)
    s.txt(860, 90, 'SAÍDA', 'DX', 34, '#EFFFF4', ali='c'); seta(s, 928, 75, 978, cor='#EFFFF4', larg=5)
    vinil(s, 64, 250, 'A IA deixou o bonito barato.', 'Caro agora é a intenção.', s1=82, s2=92)
    moldura(s, (600, 520, 820, 820), 90, 470, 300)
    for i, l in enumerate(('Ninguém pinta', 'um Pinóquio num', 'tronco por acaso.')): s.txt(470, 560 + 62 * i, l, 'NW', 54, VINIL)
    placa(s, 470, 760, 546, titulo='Antes de sair', corpo='Manda pro amigo que jura que reconhece IA de longe.', ponto=True)
    chao(s); return s

TELAS = [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10]
if __name__ == '__main__':
    sel = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else range(1, 11)
    for i in sel: TELAS[i - 1]().render(); print('tela', i, 'ok')
    if '--so-png' not in sys.argv:
        M.juntar(list(sel))
        pc = os.path.join(AQUI, 'photocraft'); nome = 'gerado-tela-' + '-'.join(f'{i:02d}' for i in sel) + '.pcraft'
        if list(sel) == list(range(1, 11)):
            final = os.path.join(pc, 'voce-nao-reconhece-ia-museu.pcraft')
            if os.path.exists(final): raise SystemExit(f'{final} já existe (é o arquivo do fundador): o novo ficou em {nome}')
            shutil.move(os.path.join(pc, nome), final); print(final)

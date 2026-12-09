# Monta as 9 telas do carrossel "Do anúncio à venda" (por-dentro-da-pixel).
# Saída: v3-colorida/telas/tela-NN.png (prévia) e v3-colorida/figma/tela-NN.svg (camadas: Fundo, Vidro, Textos editáveis).
# Uso: python montar.py [telas, ex.: 1,3]
import base64, glob, io, json, os, sys
import numpy as np
from html import escape
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FOT = os.path.join(AQUI, 'v3-colorida')
OUT_PNG, OUT_SVG = os.path.join(FOT, 'telas'), os.path.join(FOT, 'figma')
FONTES = os.path.expanduser('~/carousels-on-steroids/motion/oi-somos-a-pixel/fonts')
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'marca', 'logo', 'pixel-media-logo-{}.png')  # negativo (claro) ou mono-tinta (escuro)
W, H = 1080, 1350
OURO, CREME, TINTA = '#F2C14E', '#FFE08A', '#141414'
# nome interno -> (arquivo, família no Figma, peso, estilo)
F = {'AN': ('Anton.woff2', 'Anton', 400, 'normal'), 'NW': ('Newsreader-MediumItalic.ttf', 'Newsreader', 500, 'italic'),
     'DR': ('DMSans-Regular.ttf', 'DM Sans', 400, 'normal'), 'DM': ('DMSans-Medium.ttf', 'DM Sans', 500, 'normal'),
     'DX': ('DMSans-ExtraBold.ttf', 'DM Sans', 800, 'normal')}
_cache = {}
def fonte(k, s):
    if (k, s) not in _cache: _cache[k, s] = ImageFont.truetype(os.path.join(FONTES, F[k][0]), s)
    return _cache[k, s]

def rgba(c, a=255):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)

def quebra(txt, k, s, w):
    linhas, cur = [], ''
    for p in txt.split(' '):
        t = (cur + ' ' + p).strip()
        if cur and fonte(k, s).getlength(t) > w: linhas.append(cur); cur = p
        else: cur = t
    return linhas + [cur]

class Tela:
    def __init__(s, n, nome, suf=''):
        s.n, s.nome, s.suf = n, nome, suf
        s.fundo = Image.new('RGBA', (W, H)); s.vidros = []; s.textos = []
        s.blocos = []  # uma camada de texto editável por bloco (PhotoCraft)
        s.formas = []; s.logos = []; s.frente = None; s.corte = None  # retângulos editáveis; recorte que fica na frente dos textos anteriores

    # ---- fundo ----
    def cor(s, c): s.fundo.paste(Image.new('RGBA', (W, H), rgba(c)))
    def foto(s, arq, esc=1.0, dx=0, dy=0):
        """Foto de estúdio liso. Reduzida ou deslocada, o resto da tela é preenchido esticando a borda da foto e desfocando."""
        im = Image.open(os.path.join(FOT, arq)).convert('RGB')
        w, h = round(W * esc), round(H * esc); im = im.resize((w, h), Image.LANCZOS)
        x0, y0 = (W - w) // 2 + dx if dx != 'dir' else W - w, H - h + dy  # ancorada embaixo
        a = np.asarray(im)
        pad = ((max(0, y0), max(0, H - y0 - h)), (max(0, x0), max(0, W - x0 - w)), (0, 0))
        big = np.pad(a, pad, mode='edge')
        big = big[max(0, -y0):max(0, -y0) + H, max(0, -x0):max(0, -x0) + W]
        cheia = Image.fromarray(big).filter(ImageFilter.GaussianBlur(40))
        m = Image.new('L', (W, H), 0); m.paste(255, (max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)))
        m = m.filter(ImageFilter.GaussianBlur(30)) if (esc < 1 or dy or dx) else m
        cheia.paste(Image.fromarray(big), (0, 0), m)
        s.fundo.paste(cheia.convert('RGBA'))
        s._pos = (w, h, x0, y0)
    def recorte(s, arq):
        """Recorte (PNG transparente) da mesma foto, com o mesmo enquadramento: os textos criados até aqui ficam atrás dele."""
        w, h, x0, y0 = s._pos
        s.frente = Image.new('RGBA', (W, H)); s.frente.alpha_composite(Image.open(os.path.join(FOT, arq)).convert('RGBA').resize((w, h), Image.LANCZOS), (x0, y0))
        s.corte = (len(s.textos), len(s.blocos), len(s.formas))
    def forma(s, x, y, w, h, cor, raio=0): s.formas.append(dict(r=[x, y, w, h], cor=cor, raio=raio))
    def logo(s, x=64, y=52, h=40, escuro=False):
        """Logo em camada própria no PhotoCraft (o PNG da marca), para o fundador poder mover."""
        arq = os.path.normpath(LOGO.format('mono-tinta' if escuro else 'negativo'))
        lg = Image.open(arq).convert('RGBA'); bb = lg.getbbox(); esc = h / (bb[3] - bb[1])
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2  # centro do desenho dentro do PNG (tem margem)
        s.logos.append(dict(arq=arq, esc=esc, centro=[x + (lg.width / 2 - bb[0]) * esc, y + (lg.height / 2 - bb[1]) * esc],
                            img=lg.crop(bb).resize((round((bb[2] - bb[0]) * esc), h), Image.LANCZOS), pos=(x, y)))
    def icone(s, nome, cx, cy, larg, desf=0, gira=0):
        """Ícone 3D recortado (v3-colorida/icones-3d) com sombra suave, em camada própria no PhotoCraft. Ordem de chamada = ordem de empilhamento."""
        # o recorte deixa o vidro meio transparente (fica manchado): usa a cor da imagem original e fecha os buracos da máscara
        if nome not in CHAVE: a = Image.open(os.path.join(FOT, 'icones-3d', f'{nome}-recorte.png')).getchannel('A')
        else:  # recorte pela cor (tudo o que não é a cor lisa do fundo): o removedor apagou o cartão branco do painel
            o = np.asarray(Image.open(os.path.join(FOT, 'icones-3d', f'{nome}.png')).convert('RGB')).astype(int)
            dist = np.abs(o - o[5, 5]).sum(2)
            a = Image.fromarray(np.clip((dist - 60) * 4, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
        m = a.point(lambda v: 255 if v > 40 else 0); ImageDraw.floodfill(m, (0, 0), 128)
        if nome != 'anel': a = Image.fromarray(np.maximum(np.asarray(a), np.where(np.asarray(m) == 0, 255, 0).astype(np.uint8)))
        if nome in ('meta', 'google-ads', 'painel'):  # blocos de vidro: o vazio chega à borda, então a máscara vira o contorno convexo do bloco
            ys, xs = np.nonzero(np.asarray(a) > 60); pts = sorted(set(zip(xs.tolist(), ys.tolist())))
            def meia(ps):
                h = []
                for p in ps:
                    while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
                    h.append(p)
                return h
            casca = meia(pts)[:-1] + meia(pts[::-1])[:-1]
            cheio = Image.new('L', a.size, 0); ImageDraw.Draw(cheio).polygon(casca, fill=255)
            a = Image.fromarray(np.maximum(np.asarray(a), np.asarray(cheio.filter(ImageFilter.MinFilter(5)))))
        im = Image.open(os.path.join(FOT, 'icones-3d', f'{nome}.png')).convert('RGBA'); im.putalpha(a); im = im.crop(a.getbbox())
        bb = a.getbbox(); k = larg / (bb[2] - bb[0])
        if gira: im = im.rotate(gira, Image.BICUBIC, expand=True)
        im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
        m = round(70 + larg * 0.2); c = Image.new('RGBA', (im.width + 2 * m, im.height + 2 * m))  # margem cabe a sombra desfocada
        sombra = Image.new('RGBA', im.size, (110, 0, 45, 0)); sombra.putalpha(im.getchannel('A').point(lambda a: round(a * 0.4)))
        c.alpha_composite(sombra, (m, m + round(larg * 0.1))); c = c.filter(ImageFilter.GaussianBlur(larg * 0.08)); c.alpha_composite(im, (m, m))
        if desf: c = c.filter(ImageFilter.GaussianBlur(desf))
        pasta = os.path.join(FOT, 'icones-3d', '_camadas'); os.makedirs(pasta, exist_ok=True)
        arq = os.path.join(pasta, f'{nome}.png'); c.save(arq)
        x, y = round(cx - c.width / 2), round(cy - c.height / 2)
        s.logos.append(dict(arq=arq, esc=1, centro=[x + c.width / 2, y + c.height / 2], img=c, pos=(x, y)))
        return lambda px, py: (x + m + (px - bb[0]) * k, y + m + (py - bb[1]) * k)  # ponto da imagem original -> tela (sem giro)

    # ---- textos (y = linha de base da 1ª linha) ----
    def txt(s, x, y, txt, k, sz, cor, w=None, lh=None, ali='l', grande=False, contorno=0):
        lh = lh or round(sz * 1.12)
        linhas = quebra(txt, k, sz, w) if w else txt.split('\n')
        for i, l in enumerate(linhas):
            s.textos.append(dict(x=x, y=y + i * lh, t=l, k=k, sz=sz, cor=cor, ali=ali, grande=grande, contorno=contorno))
        if not contorno: s.blocos.append(dict(x=x, y=y, linhas=linhas, k=k, sz=sz, cor=cor, lh=lh, ali=ali, w=w))
        return y + (len(linhas) - 1) * lh
    def numeral(s, x, y, t, cor='#FFFFFF', sz=250, ali='r'):
        s.txt(x, y, t, 'AN', sz, cor, ali=ali, grande=True, contorno=5)

    # ---- cartão de vidro: blocos = [(texto, fonte, tamanho, cor)] ----
    def cartao(s, x, y, w, blocos, pad=36, gap=14, esc=False, a=0.18):
        alt, lay = pad, []
        for t, k, sz, c in blocos:
            ls = quebra(t, k, sz, w - 2 * pad); lh = round(sz * 1.36)
            lay.append((ls, k, sz, c, lh, alt + round(sz * 0.95))); alt += len(ls) * lh + gap
        alt += pad - gap
        s.vidros.append(dict(x=x, y=y, w=w, h=alt, esc=esc, a=a))
        for ls, k, sz, c, lh, off in lay:
            for i, l in enumerate(ls):
                s.textos.append(dict(x=x + pad, y=y + off + i * lh, t=l, k=k, sz=sz, cor=c, ali='l', grande=False, contorno=0))
            s.blocos.append(dict(x=x + pad, y=y + off, linhas=ls, k=k, sz=sz, cor=c, lh=lh, ali='l', w=w - 2 * pad))
        return y + alt

    # ---- PhotoCraft: Fundo (foto + desenhos + numerais), Vidros e um texto editável por bloco ----
    def pcraft(s, fundo_png, vlay):
        """Salva as camadas da tela e guarda os comandos (sem deslocamento) para juntar() montar a prancheta."""
        pasta = os.path.join(FOT, 'photocraft', '_camadas', f'tela-{s.n:02d}{s.suf}'); os.makedirs(pasta, exist_ok=True)
        fundo_png.save(os.path.join(pasta, 'Fundo.png'))
        cmds = [('file.placeEmbedded', dict(path=os.path.join(pasta, 'Fundo.png'), scale=100, fit=False, smartObject=True, center=[W / 2, H / 2]))]
        cmds += [('file.placeEmbedded', dict(path=l['arq'], scale=round(l['esc'] * 100, 3), fit=False, smartObject=True, center=l['centro'])) for l in s.logos]
        for i, (reg, x, y, v) in enumerate(vlay):
            p = os.path.join(pasta, f'Vidro {i + 1}.png'); reg.save(p)
            cmds.append(('file.placeEmbedded', dict(path=p, scale=100, fit=False, smartObject=True, center=[x + v['w'] / 2, y + v['h'] / 2])))
        PESO = {'DR': ('DM Sans', 400, False), 'DM': ('DM Sans', 500, False), 'DX': ('DM Sans', 800, False), 'NW': ('Newsreader', 500, True), 'AN': ('Anton', 400, False)}
        ct, cb, cf = s.corte or (len(s.textos), len(s.blocos), len(s.formas))
        def forma_cmd(f):
            if f.get('cmd'): return ('shape.create', f['cmd'])  # forma livre (estrela, polígono) já com os parâmetros do PhotoCraft
            if f.get('raio'): return ('shape.create', dict(kind='roundedRect', radii=f['raio'], rect=f['r'], fill=f['cor'], stroke=None, name='Pílula'))
            return ('shape.create', dict(kind='rect', rect=f['r'], fill=f['cor'], stroke=None, name='Faixa'))
        cmds += [forma_cmd(f) for f in s.formas[:cf]]
        for i, b in enumerate(s.blocos + [None]):
            if i == cb and s.frente is not None:
                s.frente.save(os.path.join(pasta, 'Recorte.png'))
                cmds.append(('file.placeEmbedded', dict(path=os.path.join(pasta, 'Recorte.png'), scale=100, fit=False, smartObject=True, center=[W / 2, H / 2])))
                cmds += [forma_cmd(f) for f in s.formas[cf:]]
            if b is None: break
            fam, wt, it = PESO[b['k']]
            p = dict(text='\r'.join(b['linhas']), name=' '.join(b['linhas'])[:40], font=fam, weight=wt, italic=it, size=b['sz'], color=b['cor'],
                     leading=b['lh'], align={'l': 'left', 'r': 'right', 'c': 'center'}[b['ali']], x=b['x'], y=b['y'])
            cmds.append(('type.create', p))
        json.dump(cmds, open(os.path.join(pasta, 'comandos.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    # ---- impressão em perspectiva no papel (fica no fundo) ----
    def imprime(s, camada, quad):
        w, h = camada.size
        def coef(dst, src):
            A, B = [], []
            for (X, Y), (u, v) in zip(dst, src):
                A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; B += [u, v]
            return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
        cf = coef(quad, [(0, 0), (w, 0), (w, h), (0, h)])
        warped = camada.transform((W, H), Image.PERSPECTIVE, cf, Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6))
        s.fundo.alpha_composite(warped)

    # ---- saída ----
    def render(s):
        img = s.fundo.copy(); vlay = []
        for v in s.vidros:
            x, y, w, h = v['x'], v['y'], v['w'], v['h']
            reg = img.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(18))
            cor = (20, 20, 20) if v['esc'] else (255, 255, 255)
            reg = Image.alpha_composite(reg, Image.new('RGBA', (w, h), cor + (round(255 * v['a']),)))
            m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=255)
            reg.putalpha(m)
            ImageDraw.Draw(reg).rounded_rectangle((1, 1, w - 2, h - 2), 34, outline=(255, 255, 255, 140), width=3)
            vlay.append((reg, x, y, v)); img.alpha_composite(reg, (x, y))
        fundo_pc = s.fundo.copy()
        for l in s.logos: img.alpha_composite(l['img'], l['pos'])
        d = ImageDraw.Draw(img)
        ct, cb, cf = s.corte or (len(s.textos), len(s.blocos), len(s.formas))
        for f in s.formas[:cf]: x, y, w, h = f['r']; d.polygon(f['poli'], fill=rgba(f['cor'])) if f.get('poli') else d.rounded_rectangle((x, y, x + w - 1, y + h - 1), f.get('raio', 0), fill=rgba(f['cor']))
        for i, t in enumerate(s.textos + [None]):
            if i == ct and s.frente is not None:
                img.alpha_composite(s.frente); d = ImageDraw.Draw(img)
                for f in s.formas[cf:]: x, y, w, h = f['r']; d.polygon(f['poli'], fill=rgba(f['cor'])) if f.get('poli') else d.rounded_rectangle((x, y, x + w - 1, y + h - 1), f.get('raio', 0), fill=rgba(f['cor']))
            if t is None: break
            an = {'l': 'ls', 'r': 'rs', 'c': 'ms'}[t['ali']]
            if t['contorno']:
                camada = Image.new('RGBA', (W, H)); dd = ImageDraw.Draw(camada)
                dd.text((t['x'], t['y']), t['t'], font=fonte(t['k'], t['sz']), anchor=an, fill=(0, 0, 0, 0), stroke_width=t['contorno'], stroke_fill=rgba(t['cor'], 220))
                dd.text((t['x'], t['y']), t['t'], font=fonte(t['k'], t['sz']), anchor=an, fill=(0, 0, 0, 0))
                img.alpha_composite(camada); fundo_pc.alpha_composite(camada)
            else:
                d.text((t['x'], t['y']), t['t'], font=fonte(t['k'], t['sz']), anchor=an, fill=rgba(t['cor']))
        os.makedirs(OUT_PNG, exist_ok=True); os.makedirs(OUT_SVG, exist_ok=True)
        img.convert('RGB').save(os.path.join(OUT_PNG, f'tela-{s.n:02d}-{s.nome}.png'))
        s.svg(vlay)
        s.pcraft(fundo_pc, vlay)

    def svg(s, vlay):
        def b64(im, fmt='JPEG'):
            b = io.BytesIO(); (im.convert('RGB') if fmt == 'JPEG' else im).save(b, fmt, quality=92); return base64.b64encode(b.getvalue()).decode()
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<image id="Fundo" x="0" y="0" width="{W}" height="{H}" xlink:href="data:image/jpeg;base64,{b64(s.fundo)}"/>', '<g id="Vidro">']
        for i, (reg, x, y, v) in enumerate(vlay):
            o.append(f'<image id="Vidro {i + 1} (desfoque)" x="{x}" y="{y}" width="{v["w"]}" height="{v["h"]}" xlink:href="data:image/png;base64,{b64(reg, "PNG")}"/>')
        o.append('</g><g id="Textos">')
        for t in s.textos:
            fam, wt, st = F[t['k']][1:]
            anc = {'l': 'start', 'r': 'end', 'c': 'middle'}[t['ali']]
            pint = (f'fill="none" stroke="{t["cor"]}" stroke-width="{t["contorno"]}"' if t['contorno'] else f'fill="{t["cor"]}"')
            o.append(f'<text id="{escape(t["t"][:40])}" x="{t["x"]}" y="{t["y"]}" font-family="{fam}" font-weight="{wt}" font-style="{st}" font-size="{t["sz"]}" text-anchor="{anc}" {pint} xml:space="preserve">{escape(t["t"])}</text>')
        o.append('</g></svg>')
        open(os.path.join(OUT_SVG, f'tela-{s.n:02d}-{s.nome}.svg'), 'w', encoding='utf-8').write('\n'.join(o))

def pra_voce(t, c=CREME): return ('Pra você: ' + t, 'DX', 28, c)

# ================= telas =================
NL = chr(10)
OURO_ESC = '#A8771C'  # dourado escuro: o ouro da marca some no fundo claro

def capa_textos(s):
    """Capa editorial: título atrás da cabeça (antes do recorte), laterais e rodapé na frente."""
    s.logo(escuro=True)
    s.txt(540, 250, 'Do anúncio', 'NW', 112, OURO_ESC, ali='c', grande=True)
    s.txt(540, 492, 'À VENDA.', 'AN', 236, TINTA, ali='c', grande=True)
    s.recorte('tela-01-recorte.png')
    s.txt(64, 780, 'O anúncio é só', 'DM', 32, TINTA)
    s.forma(58, 800, 196, 50, TINTA); s.txt(70, 836, 'a etapa 4.', 'DX', 32, '#FFFFFF')
    y = s.txt(1016, 780, 'Como funciona' + NL + 'uma campanha' + NL + 'da Pixel, etapa' + NL + 'por etapa.', 'DM', 28, TINTA, lh=46, ali='r')
    for i in range(4): s.forma(812, 792 + i * 46, 204, 2, TINTA)
    s.txt(1016, 1300, 'Arrasta pro lado →', 'DX', 28, TINTA, ali='r')
    return s

def t1():
    # fundo claro: a própria foto de estúdio
    s = Tela(1, 'capa'); s.foto('tela-01-capa.png', esc=0.9)
    return capa_textos(s)

def t2():
    s = Tela(2, 'a-ordem'); s.cor('#F4F1EA')
    s.logo(escuro=True)
    s.txt(64, 250, 'O ANÚNCIO SÓ ENTRA', 'AN', 112, TINTA, grande=True)
    s.txt(64, 390, 'na etapa 4.', 'NW', 140, '#B8862A', grande=True)
    cores = [('#E63B2E', 'diagnóstico'), ('#FFC928', 'proposta'), ('#0E9F6E', 'anúncios'), ('#FF3E8A', 'o anúncio'), ('#FF7A1A', 'relatório'), ('#7B4DFF', 'ajuste')]
    d = ImageDraw.Draw(s.fundo); x = 64
    for i, (c, nome) in enumerate(cores):
        big = i == 3; w = 196 if big else 140; h = 250 if big else 190; y = 690 - h
        if big:
            tile = Image.new('RGBA', (w + 24, h + 24)); dd = ImageDraw.Draw(tile)
            dd.rounded_rectangle((0, 0, w + 23, h + 23), 30, fill=rgba(OURO)); dd.rounded_rectangle((12, 12, w + 11, h + 11), 22, fill=rgba(c))
            tile = tile.rotate(4, expand=True, resample=Image.BICUBIC); s.fundo.alpha_composite(tile, (x - 16, y - 24))
        else:
            d.rounded_rectangle((x, y, x + w, y + h), 22, fill=rgba(c))
        tc = TINTA if c == '#FFC928' else '#FFFFFF'
        s.txt(x + 18, y + (96 if big else 82), f'0{i + 1}', 'AN', 76 if big else 62, tc)
        s.txt(x + 18, y + h - 22, nome, 'DX', 24 if big else 21, tc)
        x += w + 16
    y = s.txt(64, 800, 'Muita empresa começa pelo fim. Impulsiona um post, recebe mensagem no WhatsApp e nunca sabe quantas viraram venda.', 'DR', 36, TINTA, w=952, lh=50)
    s.txt(64, y + 80, 'Na Pixel, antes do anúncio vêm o diagnóstico, a oferta e os anúncios escritos. Depois dele, o relatório e o ajuste. Arrasta que eu te mostro cada uma.', 'DR', 36, TINTA, w=952, lh=50)
    s.txt(1016, 1300, 'Arrasta →', 'DX', 30, TINTA, ali='r')
    return s

def t3():
    s = Tela(3, 'diagnostico'); s.foto('tela-03-diagnostico.png', esc=0.9); s.logo()
    s.numeral(1016, 270, '01')
    s.txt(64, 240, 'ANTES DE INVESTIR,', 'AN', 88, '#FFFFFF', grande=True)
    s.txt(64, 330, 'eu faço o caminho do seu cliente.', 'NW', 72, CREME, w=760, lh=78, grande=True)
    s.cartao(64, 425, 952, [('Começa com uma conversa: você me conta o que vende, pra quem e o que já tentou. Depois eu faço o caminho do seu cliente. Clico no seu anúncio, chamo no seu WhatsApp e olho o que já rodou na sua conta. Aí eu sei em que ponto o cliente desiste.', 'DR', 28, '#FFFFFF'),
                             pra_voce('descobrir onde está perdendo venda antes de colocar mais dinheiro.')], pad=28)
    return s

def t4():
    s = Tela(4, 'proposta'); s.foto('tela-04-proposta.png'); s.logo(escuro=True)
    s.numeral(1016, 240, '02', cor=TINTA)
    # planta azul: x 395-1055, y 276-1103 (medido)
    x0 = 440
    s.txt(x0, 400, 'VOCÊ VÊ A CAMPANHA', 'AN', 66, '#FFFFFF', grande=True)
    s.txt(x0, 480, 'antes dela existir.', 'NW', 76, CREME, grande=True)
    s.txt(x0, 540, 'PLANTA DA CAMPANHA', 'DX', 20, '#FFFFFF')
    y = s.txt(x0, 600, 'A gente monta a oferta junto: o que vender, pra quem, com qual condição e até quando. A proposta já leva a verba, os canais e por onde a pessoa vai comprar ou chamar. Se alguma condição apertar a sua operação, a gente ajusta aqui, ainda no papel.', 'DR', 29, '#FFFFFF', w=570, lh=42)
    s.txt(x0, y + 70, 'Pra você: aprovar sabendo quanto vai investir e onde.', 'DX', 28, CREME, w=570, lh=38)
    return s

def t5():
    s = Tela(5, 'anuncios'); s.foto('tela-05-anuncios.png'); s.logo()
    s.txt(64, 190, 'CADA ANÚNCIO TESTA', 'AN', 76, '#FFFFFF', grande=True)
    s.txt(64, 270, 'um argumento.', 'NW', 76, CREME, grande=True)
    s.numeral(1016, 262, '03', sz=200)
    # placas: (32-349) (384-700) (736-1056), y 299-746
    for (a, b), (l1, k1, s1, c1), (l2, k2, s2, c2) in [((32, 349), ('Óculos', 'AN', 74, TINTA), ('no rosto, na rua, no sol.', 'DM', 26, TINTA)),
                                                       ((384, 700), ('2º PAR', 'AN', 96, '#E63B2E'), ('com desconto, só neste mês.', 'DM', 26, TINTA)),
                                                       ((736, 1056), ('Aceita convênio?', 'NW', 58, TINTA), ('Aceita. Chama no WhatsApp.', 'DX', 26, '#0E9F6E'))]:
        cx = (a + b) // 2
        s.txt(cx, 470, l1, k1, s1, c1, ali='c', w=b - a - 40, lh=round(s1 * 1.0)) if k1 == 'NW' else s.txt(cx, 470, l1, k1, s1, c1, ali='c')
        s.txt(cx, 620, l2, k2, s2, c2, ali='c', w=b - a - 50, lh=34)
    s.cartao(40, 800, 330, [('Numa ótica, por exemplo.', 'DX', 25, CREME), ('Eu escrevo os roteiros, a gente grava quando o projeto inclui gravação, e eu monto as peças.', 'DR', 25, '#FFFFFF'),
                            pra_voce('nada vai pro ar sem a sua aprovação.')], pad=26, esc=True, a=0.25)
    return s

def t6():
    s = Tela(6, 'no-ar'); s.foto('tela-06-fundo.png'); s.logo()
    # ícones 3D voando (os de trás menores e desfocados); a coluna da esquerda e as etiquetas ficam livres
    for nome, cx, cy, larg, desf, gira in [('alvo', 1000, 420, 140, 2.5, 0), ('chatgpt', 990, 1245, 190, 1.5, -8),
                                           ('google-ads', 640, 830, 240, 0, 0), ('whatsapp', 975, 790, 230, 0, 6),
                                           ('meta', 790, 520, 330, 0, 0), ('hotmart', 860, 1060, 260, 0, 0),
                                           ('tiktok', 575, 1185, 230, 0, 8), ('site', 255, 1200, 300, 0, -6)]:
        s.icone(nome, cx, cy, larg, desf, gira)
    s.numeral(64, 270, '04', ali='l', sz=170)
    s.txt(64, 390, 'LIGAR O\nANÚNCIO', 'AN', 100, '#FFFFFF', lh=100, grande=True)
    s.txt(64, 568, 'é a parte fácil.', 'NW', 70, '#FFF3A0', grande=True)
    s.cartao(40, 605, 410, [('Antes de ativar no Meta e no Google, eu configuro o rastreio: pixel e, quando o projeto permite, API de conversão. Depois faço o caminho de quem clica. Anúncio bom que cai num atendimento lento vira verba perdida.', 'DR', 24, '#FFFFFF'),
                            pra_voce('cada contato chega dizendo de qual anúncio veio.', '#FFF3A0')], pad=26, esc=True, a=0.22)
    for i, q in enumerate(['A página abre rápido?', 'O WhatsApp responde?']):
        y = 150 + i * 86; w = round(fonte('DX', 28).getlength(q)) + 110
        d = ImageDraw.Draw(s.fundo); d.rounded_rectangle((1016 - w, y, 1016, y + 66), 33, fill=rgba('#FFFFFF'))
        cx = 1016 - 44; d.ellipse((cx - 20, y + 13, cx + 20, y + 53), fill=rgba('#0E9F6E'))
        d.line([(cx - 10, y + 34), (cx - 3, y + 42), (cx + 11, y + 25)], fill=rgba('#FFFFFF'), width=5, joint='curve')
        s.txt(1016 - w + 28, y + 43, q, 'DX', 28, TINTA)
    return s

def t7():
    s = Tela(7, 'relatorio'); s.foto('tela-07-fundo.png'); s.logo()
    # curtida pequena e desfocada lá atrás; as métricas que pagam o boleto grandes na frente
    for nome, cx, cy, larg, desf, gira in [('coracao', 870, 330, 130, 2.5, 0), ('joinha', 995, 560, 140, 2.5, 0),
                                           ('funil', 830, 760, 230, 0, 0), ('painel', 770, 1060, 320, 0, 0),
                                           ('barras', 300, 970, 400, 0, 0), ('cupom', 530, 1245, 210, 0, -6),
                                           ('moedas', 175, 1235, 220, 0, 0), ('calculadora', 985, 1225, 230, 0, 6)]:
        s.icone(nome, cx, cy, larg, desf, gira)
    s.txt(64, 290, 'CURTIDA', 'AN', 190, '#FFFFFF', grande=True)
    s.txt(64, 380, 'não paga boleto.', 'NW', 80, '#3A1200', grande=True)
    s.cartao(64, 420, 600, [('O relatório mostra quanto você investiu, quantos contatos chegaram e quantos viraram orçamento e venda. Quando a sua equipe marca quem comprou, eu calculo quanto custou cada venda.', 'DR', 26, '#FFFFFF'),
                            pra_voce('saber quanto custou cada cliente que entrou.', '#3A1200')], pad=28)
    s.numeral(1016, 230, '05', sz=200)
    return s

def t8():
    s = Tela(8, 'ajuste'); s.foto('tela-08-fundo.png'); s.logo()
    # anel 3D das 6 etapas (setas no sentido horário); número em cima de cada botão e o nome numa pílula logo abaixo, tudo editável
    pt = s.icone('anel', 540, 722, 720)
    for (bx, by), num, nome, cor in [((512, 180), '01', 'Diagnóstico', '#FFFFFF'), ((855, 320), '02', 'Proposta', TINTA), ((857, 608), '03', 'Anúncios', '#FFFFFF'),
                                     ((512, 750), '04', 'No ar', '#FFFFFF'), ((168, 608), '05', 'Relatório', '#FFFFFF'), ((168, 320), '06', 'Ajuste', '#FFFFFF')]:
        x, y = pt(bx, by); y -= 8  # o topo do botão fica um pouco acima do centro da elipse
        s.txt(round(x), round(y + 18), num, 'AN', 50, cor, ali='c')
        w = round(fonte('DX', 22).getlength(nome)) + 36
        s.forma(round(x - w / 2), round(y + 52), w, 40, TINTA, raio=20); s.txt(round(x), round(y + 80), nome, 'DX', 22, '#FFFFFF', ali='c')
    s.numeral(1016, 290, '06', sz=220)
    s.cartao(64, 120, 640, [('Qual anúncio trouxe gente que comprou? Qual só trouxe curioso? O que vendeu fica e ganha mais verba. O que não vendeu sai, e um teste novo entra no lugar.', 'DR', 27, '#FFFFFF'),
                            pra_voce('uma campanha que melhora a cada mês com base no que vendeu.')], pad=28)
    s.txt(64, 1150, 'E O CICLO', 'AN', 150, '#FFFFFF', grande=True)
    s.txt(64, 1280, 'recomeça.', 'NW', 150, CREME, grande=True)
    return s

def t9():
    s = Tela(9, 'resumo-pedido'); s.cor('#1A47D6'); s.logo()
    s.txt(64, 240, 'AS 6 ETAPAS', 'AN', 120, '#FFFFFF', grande=True)
    s.txt(64, 370, 'da Pixel.', 'NW', 130, OURO, grande=True)
    itens = [('#E63B2E', 'Diagnóstico:', 'descubro onde o cliente desiste'), ('#FFC928', 'Proposta:', 'você vê a campanha antes do anúncio'),
             ('#0E9F6E', 'Anúncios:', 'cada um testa um argumento'), ('#FF3E8A', 'No ar:', 'rastreio e teste do caminho'),
             ('#FF7A1A', 'Relatório:', 'quanto custou cada venda'), ('#7B4DFF', 'Ajuste:', 'fica o que vendeu')]
    d = ImageDraw.Draw(s.fundo)
    for i, (c, a, b) in enumerate(itens):
        y = 440 + i * 92
        d.rounded_rectangle((64, y, 140, y + 76), 16, fill=rgba(c))
        s.txt(102, y + 58, f'0{i + 1}', 'AN', 44, TINTA if c == '#FFC928' else '#FFFFFF', ali='c')
        s.txt(166, y + 50, a, 'DX', 32, '#FFFFFF'); s.txt(166 + round(fonte('DX', 32).getlength(a)) + 12, y + 50, b, 'DR', 32, '#FFFFFF')
    s.cartao(64, 1010, 952, [('Quer saber onde a sua empresa está perdendo venda?', 'NW', 46, OURO),
                             ('Me chama no Direct e conta o que você vende. Eu começo pelo diagnóstico.', 'DM', 30, '#FFFFFF')], pad=36)
    return s

EXE = r'C:\Program Files\ArtCraft\PhotoCraft\photocraft-cli.exe'
GAP = 120  # espaço entre as pranchetas

def juntar(sel):
    """Monta só as telas pedidas num .pcraft À PARTE (gerado-tela-NN.pcraft), uma prancheta por tela, e exporta em PNG.
    Nunca grava no do-anuncio-a-venda.pcraft: esse é o arquivo do fundador, com os ajustes manuais dele."""
    import subprocess
    nome = 'gerado-tela-' + '-'.join(f'{i:02d}' for i in sel)
    pastas = [os.path.join(FOT, 'photocraft', '_camadas', f'tela-{i:02d}') for i in sel]
    arg = [EXE, 'run', '--new', json.dumps(dict(width=W, height=H, background='transparent', artboard=True, name=nome))]
    def cmd(c, p): arg.extend(['--cmd', c, '--params', json.dumps(p, ensure_ascii=False)])
    for k, pasta in enumerate(pastas):
        ox = k * (W + GAP); rot = 'Tela ' + os.path.basename(pasta)[5:]
        if k == 0: cmd('layer.renameLayer', dict(name=rot))
        else: cmd('layer.new.artboard', dict(rect=[ox, 0, W, H], name=rot, background='transparent'))
        for c, p in json.load(open(os.path.join(pasta, 'comandos.json'), encoding='utf-8')):
            p = dict(p)
            if 'center' in p: p['center'] = [p['center'][0] + ox, p['center'][1]]
            if 'x' in p: p['x'] += ox
            if 'rect' in p: p['rect'] = [p['rect'][0] + ox] + p['rect'][1:]
            cmd(c, p)
    out = os.path.join(FOT, 'photocraft', f'{nome}.pcraft')
    # o Windows limita a linha de comando a ~32 mil caracteres: roda em lotes, abrindo o arquivo salvo no lote anterior
    base, resto, lote = arg[:4], arg[4:], []
    for i in range(0, len(resto), 4):
        lote += resto[i:i + 4]
        if len(' '.join(lote)) > 24000 or i + 4 >= len(resto):
            r = subprocess.run(base + lote + ['--out', out], capture_output=True, text=True, encoding='utf-8')
            if r.returncode: raise SystemExit(f'PhotoCraft falhou: {r.stderr[-1500:]}')
            base, lote = [EXE, 'run', out, '--in-place'], []
    exp = os.path.join(FOT, 'photocraft', 'exportadas-geradas'); os.makedirs(exp, exist_ok=True)
    r = subprocess.run([EXE, 'run', out, '--cmd', 'file.export.artboardsToFiles', '--params', json.dumps(dict(dir=exp, format='png', prefix=''))], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: raise SystemExit(f'Exportação falhou: {r.stderr[-1500:]}')
    for f in glob.glob(os.path.join(exp, '*_Tela *.png')):  # "0008_Tela 01.png" -> "tela-01.png"
        os.replace(f, os.path.join(exp, 'tela-' + f.split('_Tela ')[-1]))
    print(out)

CHAVE = ('painel', 'anel')  # ícones recortados pela cor do fundo, não pelo removedor
ARQ_FUNDADOR = os.path.join(FOT, 'photocraft', 'do-anuncio-a-venda.pcraft')

def trocar(n):
    """Troca SÓ a imagem da prancheta n no arquivo do fundador: as camadas de imagem (Fundo, ícones, Vidro), menos o logo.
    Textos, logo e as outras pranchetas ficam exatamente como ele deixou. Guarda uma cópia antes."""
    import subprocess, shutil
    aberto = subprocess.run(['tasklist', '/v', '/fo', 'csv', '/fi', 'imagename eq photocraft.exe'], capture_output=True, text=True, errors='ignore').stdout
    if os.path.basename(ARQ_FUNDADOR) in aberto:
        raise SystemExit('O arquivo está aberto no PhotoCraft: salve e feche antes de trocar a tela (senão o PhotoCraft recarrega e perde o que não foi salvo).')
    shutil.copy(ARQ_FUNDADOR, ARQ_FUNDADOR.replace('.pcraft', f'-antes-da-tela-{n:02d}.pcraft'))
    info = json.loads(subprocess.run([EXE, 'info', ARQ_FUNDADOR], capture_output=True, text=True, encoding='utf-8').stdout)
    g = next(l for l in info['layers'] if l.get('name') == f'Tela {n:02d}')
    filhos = g.get('children', g.get('layers', []))
    kind = lambda c: c.get('kind', c.get('type', ''))
    velhos = [c for c in filhos if kind(c) == 'Smart Object' and not c['name'].startswith('pixel-media-logo')]
    fundo = next(c for c in velhos if c['name'] == 'Fundo'); ox = (fundo.get('bounds') or fundo.get('rect'))[0]
    pasta = os.path.join(FOT, 'photocraft', '_camadas', f'tela-{n:02d}')
    novos = [p for c, p in json.load(open(os.path.join(pasta, 'comandos.json'), encoding='utf-8'))
             if c == 'file.placeEmbedded' and 'pixel-media-logo' not in p['path']]  # de baixo pra cima: Fundo, ícones, Vidro
    arg = [EXE, 'run', ARQ_FUNDADOR, '--in-place', '--out', ARQ_FUNDADOR, '--cmd', 'layer.select', '--params', json.dumps({'layer': fundo['id']})]
    for p in novos:
        arg += ['--cmd', 'file.placeEmbedded', '--params', json.dumps(dict(p, center=[p['center'][0] + ox, p['center'][1]]), ensure_ascii=False)]
    # textos e formas novos (que ainda não existem na prancheta dele) entram por cima; os que já existem ficam como ele deixou
    nomes = {c['name'] for c in filhos}; tem_forma = any(kind(c) not in ('Type', 'Smart Object') for c in filhos)
    for c, p in json.load(open(os.path.join(pasta, 'comandos.json'), encoding='utf-8')):
        if (c == 'type.create' and p['name'] not in nomes) or (c == 'shape.create' and not tem_forma):
            p = dict(p)
            if 'x' in p: p['x'] += ox
            if 'rect' in p: p['rect'] = [p['rect'][0] + ox] + p['rect'][1:]
            arg += ['--cmd', c, '--params', json.dumps(p, ensure_ascii=False)]
    for c in velhos: arg += ['--cmd', 'layer.delete', '--params', json.dumps({'layer': c['id']})]
    r = subprocess.run(arg, capture_output=True, text=True, encoding='utf-8')
    if r.returncode: raise SystemExit(f'PhotoCraft falhou: {r.stderr[-1500:]}')
    exp = os.path.join(FOT, 'photocraft', 'exportadas'); os.makedirs(exp, exist_ok=True)
    r = subprocess.run([EXE, 'run', ARQ_FUNDADOR, '--cmd', 'file.export.artboardsToFiles', '--params', json.dumps(dict(dir=exp, format='png', prefix=''))], capture_output=True, text=True, encoding='utf-8')
    for f in glob.glob(os.path.join(exp, '*_Tela *.png')): os.replace(f, os.path.join(exp, 'tela-' + f.split('_Tela ')[-1]))
    print('trocada a imagem da tela', n, f'({len(velhos)} camadas saíram, {len(novos)} entraram)')

TELAS = [t1, t2, t3, t4, t5, t6, t7, t8, t9]
if __name__ == '__main__':
    # python montar.py 7 --trocar  -> refaz a tela 7 e troca só a imagem dela no arquivo do fundador
    # python montar.py 7           -> gera a tela 7 num arquivo à parte (gerado-tela-07.pcraft)
    sel = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(1, 10)
    for i in sel: TELAS[i - 1]().render(); print('tela', i, 'ok')
    if '--trocar' in sys.argv:
        for i in sel: trocar(i)
    else: juntar(list(sel))

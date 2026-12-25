# Transforma uma página de modelos num .pcraft com uma prancheta por tela e tudo editável.
# Uso: python photocraft.py modelos/posts.html saida.pcraft
import json, os, re, subprocess, sys, urllib.parse
from exportar import chrome
EXE = 'C:/Program Files/ArtCraft/PhotoCraft/photocraft-cli.exe'
AQUI = os.path.dirname(os.path.abspath(__file__))
VERSAO = {('#101214', '#ff5a3c'): 'fundo-claro', ('#ffffff', '#ff5a3c'): 'fundo-escuro', ('#ffffff', '#c9e0ff'): 'fundo-azul'}
GAP = 120

def comandos(tela, ox):
    """Comandos do PhotoCraft para uma tela; ox é onde a prancheta começa."""
    sai = []; cmd = lambda c, **p: sai.append((c, p))
    def forma(c, nome):
        if c.get('corte'): cmd('shape.create', kind='path', path=dict(subpaths=[dict(closed=True, knots=[[x + ox, y] for x, y in c['corte']])]), fill=c.get('cor', '#1f5fe0'), stroke=None, name=nome)
        else: x, y, w, h = c['r']; cmd('shape.create', kind='rect', rect=[x + ox, y, w, h], fill=c['cor'], stroke=None, name=nome)
    for i, c in enumerate(tela['camadas']):
        t = c['tipo']
        if t == 'forma': forma(c, 'Fundo' if i == 0 else 'Bloco de cor' if c.get('corte') else 'Pixel' if c['r'][2] == 74 else 'Caixa')
        elif t == 'linha':
            x, y, w, h = c['r']
            if c['tracejada']: cmd('shape.create', kind='path', path=dict(subpaths=[dict(closed=False, knots=[[x + ox, y + h / 2], [x + ox + w, y + h / 2]])]), fill=None, stroke=dict(width=h, color=c['cor'], align='center', dashes=[2, 2]), name='Linha')
            else: forma(c, 'Linha')
        elif t == 'foto':
            if c.get('corte'): forma(c, 'Recorte da foto')
            cmd('file.placeEmbedded', path=urllib.parse.unquote(c['url'].replace('file:///', '')), scale=c['escala'], fit=False, smartObject=True, center=[c['centro'][0] + ox, c['centro'][1]])
            if c.get('corte'): cmd('layer.createClippingMask')
        elif t == 'logo':
            x, y, w, h = c['r']; larg = 1536 if c['com'] == 'simbolo' else 2438; k = h / (1536 if c['com'] == 'simbolo' else 384)
            cmd('file.placeEmbedded', path=os.path.join(AQUI, 'logo', f"{c['com']}-{VERSAO[tuple(c['cores'])]}.png"), scale=k * 100, fit=False, smartObject=True, center=[x + larg * k / 2 + ox, y + h / 2])
        elif t == 'texto':
            cmd('type.create', x=c['x'] + ox, y=c['y'], text=c['txt'], name=c['txt'].replace('\r', ' ')[:40], align='center' if c['centro'] else 'left', font='Archivo', weight=int(c['peso']), size=c['tam'], color=c['cor'], tracking=round(c['entre']), leading=c['linha'])
            for r in c['trechos']: cmd('type.setStyle', range=[r['de'], r['ate']], weight=int(r['peso']), color=r['cor'])
    return sai

def rodar(*a):
    r = subprocess.run([EXE, 'run', *a], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: raise SystemExit(f'PhotoCraft falhou: {(r.stderr or r.stdout)[-1500:]}')

def montar(pagina, saida):
    if os.path.exists(saida): raise SystemExit(f'{saida} já existe e pode ter ajustes feitos à mão. Escolha outro nome.')
    dom = chrome(pagina, '--dump-dom', ancora='#camadas')
    telas = json.loads(re.search(r'<script type="application/json" id="camadas">(.*?)</script>', dom, re.S)[1])
    novo = saida.replace('.pcraft', '-montando.pcraft')
    lote, base = [], ['--new', json.dumps(dict(width=1080, height=telas[0]['alt'], background='transparent', artboard=True, name=os.path.basename(saida)))]
    for i, t in enumerate(telas):
        ox = i * (1080 + GAP)
        ini = ('layer.renameLayer', dict(name=t['nome'])) if i == 0 else ('layer.new.artboard', dict(rect=[ox, 0, 1080, t['alt']], name=t['nome'], background='transparent'))
        for c, p in [ini] + comandos(t, ox): lote += ['--cmd', c, '--params', json.dumps(p, ensure_ascii=False)]
        # uma tela por vez: o Windows limita o tamanho da linha de comando
        rodar(*base, *lote, '--out', novo); lote, base = [], [novo, '--in-place']
    os.rename(novo, saida); print(len(telas), 'pranchetas em', saida)

if __name__ == '__main__':
    montar(sys.argv[1], os.path.abspath(sys.argv[2]))

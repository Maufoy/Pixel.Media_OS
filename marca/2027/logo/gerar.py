# Gera os logos e as fotos de perfil da marca 2027 em SVG e PNG. Uso: python gerar.py
# O nome vem em curvas (nome-em-curvas.txt), então nenhum arquivo depende da Archivo instalada.
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
from exportar import foto
PERFIL = os.path.join(AQUI, '..', 'perfil')
NOME = open(os.path.join(AQUI, 'nome-em-curvas.txt')).read()
P = 'M0 0H192V128H72V192H0ZM72 40V88H120V40Z'
PIXEL = 'M144 144H192V192H144Z'
CORES = {  # versão: (P e nome, pixel)
    'fundo-claro': ('#101214', '#ff5a3c'), 'fundo-escuro': ('#ffffff', '#ff5a3c'), 'fundo-azul': ('#ffffff', '#c9e0ff'),
    'uma-cor-grafite': ('#101214', '#101214'), 'uma-cor-branco': ('#ffffff', '#ffffff')}

def salvar(pasta, nome, caixa, corpo, larg, alt):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{caixa}"><title>Pixel Media</title>{corpo}</svg>'
    base = os.path.join(pasta, nome)
    open(base + '.svg', 'w', encoding='utf-8').write(svg)
    foto(base + '.svg', base + '.png', larg, alt)

for v, (c, px) in CORES.items():
    simb = f'<path fill="{c}" fill-rule="evenodd" d="{P}"/><path fill="{px}" d="{PIXEL}"/>'
    salvar(AQUI, f'simbolo-{v}', '0 0 192 192', simb, 1536, 1536)
    salvar(AQUI, f'logo-{v}', '0 0 1219 192', simb + f'<path fill="{c}" d="{NOME}"/>', 2438, 384)
# foto de perfil: o símbolo ocupa 46% e cabe inteiro no corte redondo
for nome, fundo, v in (('avatar', '#1f5fe0', 'fundo-azul'),):
    c, px = CORES[v]; m = 192 * (1 / .46 - 1) / 2; t = 192 + 2 * m
    salvar(PERFIL, nome, f'{-m:.2f} {-m:.2f} {t:.2f} {t:.2f}', f'<path fill="{fundo}" d="M{-m:.2f} {-m:.2f}h{t:.2f}v{t:.2f}h-{t:.2f}Z"/><path fill="{c}" fill-rule="evenodd" d="{P}"/><path fill="{px}" d="{PIXEL}"/>', 1080, 1080)

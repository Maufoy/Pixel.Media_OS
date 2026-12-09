"""Gera o logo do Pixel Motion em SVG (texto em curvas, DM Sans Bold).

Uso: python gerar-logo.py <caminho da DMSans-VariableFont_opsz,wght.ttf>
Saída: ../logo/*.svg
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OURO, TINTA, PAPEL, FUNDO_ICONE = "#C4962A", "#0A0909", "#F8F7F6", "#15100C"
TEXTO = "Pixel Motion"
TAM = 100            # tamanho da fonte em unidades do SVG
TRACK = -0.035 * TAM # espaçamento -3,5%, igual ao CSS da marca
PIXEL, PIXEL_R = 18, 3.24      # o ponto final: o pixel da Pixel (cantos 18%)
COLC_TRACO, COLC_BRACO = 7, 13 # alças de corte: espessura e braço
ALTO, BAIXO = -88, 20          # topo e pé das alças (linha de base = 0)
FOLGA_ESQ, FOLGA_DIR = 34, 30

fonte = TTFont(sys.argv[1])
fonte = instantiateVariableFont(fonte, {"wght": 700, "opsz": 14})
escala = TAM / fonte["head"].unitsPerEm
gs, cmap, hmtx = fonte.getGlyphSet(), fonte.getBestCmap(), fonte["hmtx"]


def texto_em_curvas(x0):
    pen, x = SVGPathPen(gs), x0
    for ch in TEXTO:
        nome = cmap[ord(ch)]
        gs[nome].draw(TransformPen(pen, (escala, 0, 0, -escala, x, 0)))
        x += hmtx[nome][0] * escala + TRACK
    return pen.getCommands(), x - TRACK


def alca(x, lado, ALTO=ALTO, BAIXO=BAIXO, t=COLC_TRACO, b=COLC_BRACO):
    """Colchete de corte: a alça que marca o começo e o fim de um clipe."""
    if lado == "esq":
        d = f"M{x+b} {ALTO} H{x+4} Q{x} {ALTO} {x} {ALTO+4} V{BAIXO-4} Q{x} {BAIXO} {x+4} {BAIXO} H{x+b} V{BAIXO-t} H{x+t} V{ALTO+t} H{x+b} Z"
    else:
        d = f"M{x-b} {ALTO} H{x-4} Q{x} {ALTO} {x} {ALTO+4} V{BAIXO-4} Q{x} {BAIXO} {x-4} {BAIXO} H{x-b} V{BAIXO-t} H{x-t} V{ALTO+t} H{x-b} Z"
    return f'<path fill="{OURO}" d="{d}"/>'


def logo(cor_texto, titulo):
    curvas, fim = texto_em_curvas(FOLGA_ESQ)
    px = fim + 6
    dir_ = px + PIXEL + FOLGA_DIR
    larg, alt = dir_, BAIXO - ALTO
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {ALTO} {larg:.1f} {alt}" width="{larg*4:.0f}" height="{alt*4}">'
            f'<title>{titulo}</title>{alca(0, "esq")}<path fill="{cor_texto}" d="{curvas}"/>'
            f'<rect x="{px:.2f}" y="{-PIXEL}" width="{PIXEL}" height="{PIXEL}" rx="{PIXEL_R}" fill="{OURO}"/>'
            f'{alca(dir_, "dir")}</svg>')


def simbolo(fundo, agulha, borda=None, titulo="Pixel Motion · ícone"):
    """A agulha da timeline: cabeça em pixel ouro sobre três clipes nas cores das trilhas."""
    s = 512
    clipes = [(96, 196, 236, "#8E82D6"), (196, 268, 190, "#5B8DEF"), (124, 340, 220, "#D9719A")]
    corpo = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="48" rx="12" fill="{c}"/>' for x, y, w, c in clipes)
    ax, cab = 300, 96  # x da agulha e lado da cabeça (o pixel, cantos 18%)
    corpo += f'<rect x="{ax-9}" y="150" width="18" height="268" rx="9" fill="{agulha}"/>'
    corpo += f'<rect x="{ax-cab/2}" y="86" width="{cab}" height="{cab}" rx="{cab*0.18:.1f}" fill="{agulha}"/>'
    traco = f' stroke="{borda}" stroke-width="4"' if borda else ""
    bg = f'<rect x="2" y="2" width="{s-4}" height="{s-4}" rx="{s*0.22:.0f}" fill="{fundo}"{traco}/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" width="{s}" height="{s}"><title>{titulo}</title>{bg}{corpo}</svg>'


saida = Path(__file__).resolve().parent.parent / "logo"
saida.mkdir(exist_ok=True)
arquivos = {
    "pixel-motion-logo-cor.svg": logo(TINTA, "Pixel Motion · logo (fundos Papel e branco)"),
    "pixel-motion-logo-negativo.svg": logo(PAPEL, "Pixel Motion · logo (fundos Tinta)"),
    "pixel-motion-icone.svg": simbolo(FUNDO_ICONE, OURO, titulo="Pixel Motion · ícone (escuro)"),
    "pixel-motion-icone-claro.svg": simbolo(PAPEL, "#A07820", "#E6E1DA", "Pixel Motion · ícone (claro)"),
}
for nome, svg in arquivos.items():
    assert svg.startswith("<svg") and "nan" not in svg, nome
    (saida / nome).write_text(svg, encoding="utf-8")
    print(nome)

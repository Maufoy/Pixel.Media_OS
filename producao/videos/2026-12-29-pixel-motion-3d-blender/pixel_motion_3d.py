"""
PIXEL MOTION · "Não olhe para o pixel" · filme 3D vertical (1080 x 1920, 30 fps, 21 s)

COMO USAR
  1. Blender 4.5 LTS ou mais novo > aba Scripting > Open > este arquivo > Run (Alt+P).
     ATENÇÃO: o script apaga a cena aberta. Rode num arquivo novo.
  2. Barra de espaço toca a prévia. Ctrl+F12 renderiza o vídeo em //render/.

Pela linha de comando:
  blender -b --factory-startup -P pixel_motion_3d.py -- --salvar filme.blend

Escala: 1 unidade = 100 px do vídeo, no plano Y = 0 (x: -5.4 a 5.4 · z: -9.6 a 9.6).
"""
import bpy, math, os, random, re, sys
from mathutils import Vector

# ═════════════════════════ 1. O QUE VOCÊ PODE MUDAR ═════════════════════════
MOTOR = "EEVEE"          # "EEVEE" (rápido, usa a placa de vídeo) ou "CYCLES" (mais realista, lento)
AMOSTRAS = 64            # qualidade: 32 rascunho · 64 bom · 128 ou mais, final
ESCALA_RENDER = 100      # 50 = metade do tamanho, para testar rápido
BORRAO = True            # borrão de movimento

# Cada frase: lista de linhas; cada linha: lista de (texto, estilo)
# estilos: "papel" (DM Sans, claro) · "ouro" (Newsreader itálico, uma palavra por título)
T_GANCHO  = [[("Não olhe", "papel")], [("para o", "papel")], [("pixel.", "ouro")]]
T_PIADA   = [[("Olhou,", "papel")], [("né?", "ouro")]]
T_MOTION  = [[("Isso é", "papel")], [("motion.", "ouro")]]
T_MARCA   = [[("Agora, com", "papel")], [("a ", "papel"), ("sua", "ouro"), (" marca.", "papel")]]
T_OFERTA  = [[("5 vídeos", "papel")], [("sem ", "papel"), ("gravar.", "ouro")]]
T_PRAZO   = [[("Prontos em", "papel")], [("3 dias úteis.", "papel")]]
T_BOTAO   = "Chama no WhatsApp"

# Vídeos mostrados no celular: (arquivo, proporção altura/largura, cor de fundo, cor da luz)
# Para um cliente, troque pelos vídeos dele. São 6,5 s cada, a 30 fps.
VIDEOS = [
    ("clinica.mp4",     1.0,    "#102A46", "#5B9BE8"),
    ("loja.mp4",        16 / 9, "#E51A5B", "#FF4D86"),
    ("imobiliaria.mp4", 16 / 9, "#FFFFFF", "#5672E0"),
]

OURO, PAPEL, TINTA = "#C4962A", "#F8F7F6", "#0A0909"
FUNDO, PAINEL = "#15100C", "#211913"
LILAS, AZUL, ROSA = "#8E82D6", "#5B8DEF", "#D9719A"

FPS, FIM = 30, 630
# ═════════════════════════════════════════════════════════════════════════════

# ───────── arquivos
def _pasta():
    if "__file__" in globals() and os.path.isfile(__file__):
        return os.path.dirname(os.path.abspath(__file__))
    for t in bpy.data.texts:            # aberto pelo editor de texto do Blender
        if t.filepath and "pixel_motion_3d" in t.filepath:
            return os.path.dirname(bpy.path.abspath(t.filepath))
    return bpy.path.abspath("//") or os.getcwd()

PASTA = _pasta()
if PASTA.endswith(".blend"):
    PASTA = os.path.dirname(PASTA)
MARCA = os.path.normpath(os.path.join(PASTA, "..", "..", "..", "marca"))

def achar(nome):
    """Procura em assets/ e, se não achar, na pasta marca/ do repositório."""
    nicho = os.path.splitext(nome)[0]
    for c in (os.path.join(PASTA, "assets", nome),
              os.path.join(MARCA, "motion", "modelo-nicho", nicho, "film", "assets", "shots", "video.mp4")
              if nome.endswith(".mp4") else "",
              os.path.join(MARCA, "ferramentas", nome)):
        if c and os.path.isfile(c):
            return c
    raise FileNotFoundError(f"Não achei '{nome}'. Deixe a pasta 'assets' ao lado do script ({PASTA}).")

# ───────── cena limpa
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for bloco in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights,
              bpy.data.cameras, bpy.data.actions, bpy.data.images):
    for d in list(bloco):
        if not d.users:
            bloco.remove(d)

cena = bpy.context.scene
col = cena.collection
cena.frame_start, cena.frame_end = 1, FIM
cena.render.fps = FPS
R = random.Random(7)                    # sorteio com semente: sai igual toda vez

# ───────── cor e materiais
def lin(h, a=1.0):
    v = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (a,)

def material(nome, cor, rug=.4, metal=0., brilho=0., verniz=0.):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = lin(cor)
    p.inputs["Roughness"].default_value = rug
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = verniz
    p.inputs["Emission Color"].default_value = lin(cor)
    p.inputs["Emission Strength"].default_value = brilho
    m.diffuse_color = lin(cor)
    return m

M_OURO   = material("Ouro", "#EDB740", .26, .85, .30)
M_PAPEL  = material("Papel", PAPEL, .38, 0., .30)
M_TINTA  = material("Tinta", TINTA, .22, 0., 0., .6)
M_PAINEL = material("Painel", PAINEL, .35, 0., .15, .3)
M_CHAO   = material("Chao", FUNDO, .30, 0., .10)
M_PAREDE = material("Parede", FUNDO, .9, 0., .35)
M_REGUA  = material("Regua", "#6E5C48", .6, 0., .3)
M_TRILHA = {c: material("Trilha " + c, c, .32, 0., .22, .5) for c in (LILAS, AZUL, ROSA, OURO)}
M_ESTILO = {"papel": M_PAPEL, "ouro": M_OURO}

def material_imagem(nome, arquivo, inicio=None, deslocar=0):
    """Imagem ou vídeo que emite a própria cor (não depende da luz da cena)."""
    img = bpy.data.images.load(achar(arquivo), check_existing=True)
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex, emi = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission")
    transp, mix = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    sai = nt.nodes.new("ShaderNodeOutputMaterial")
    tex.image, tex.extension = img, "EXTEND"
    if inicio is not None:
        u = tex.image_user
        u.frame_duration, u.frame_start = 195, inicio
        u.frame_offset, u.use_cyclic, u.use_auto_refresh = deslocar, True, True
    nt.links.new(tex.outputs["Color"], emi.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(emi.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], sai.inputs["Surface"])
    return m

# ───────── animação
def curvas(alvo):
    ad = alvo.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, "fcurves"):   # Blender 4.x
        return ad.action.fcurves
    return [f for cam in ad.action.layers for s in cam.strips for b in s.channelbags for f in b.fcurves]

def chave(alvo, prop, quadro, valor, tipo="EXPO", ease="EASE_OUT"):
    """Grava uma chave. 'tipo' e 'ease' valem DESTA chave até a próxima."""
    setattr(alvo, prop, valor)
    alvo.keyframe_insert(prop, frame=quadro)
    for f in curvas(alvo):
        if f.data_path == prop:
            for k in f.keyframe_points:
                if abs(k.co.x - quadro) < .01:
                    k.interpolation, k.easing = tipo, ease

def visivel(o, de=None, ate=None):
    """Aparece no quadro 'de' e some no quadro 'ate'."""
    for prop in ("hide_render", "hide_viewport"):
        if de and de > 1:
            chave(o, prop, 1, True, "CONSTANT")
            chave(o, prop, de, False, "CONSTANT")
        if ate:
            if not de or de <= 1:
                chave(o, prop, 1, False, "CONSTANT")
            chave(o, prop, ate, True, "CONSTANT")

def estalo(o, quadro, dur=14, final=1.):
    """Nasce do zero, passa um pouco do tamanho e assenta."""
    chave(o, "scale", quadro, (.001,) * 3, "BACK")
    chave(o, "scale", quadro + dur, (final,) * 3)

# ───────── formas
def ligar(nome, dados, pai=None, pos=(0, 0, 0), rot=(0, 0, 0), mat=None):
    o = bpy.data.objects.new(nome, dados)
    col.objects.link(o)
    o.location, o.rotation_euler, o.parent = pos, rot, pai
    if mat:
        dados.materials.append(mat)
    return o

def contorno(w, h, r, n=10):
    r = min(r, w / 2, h / 2)
    return [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a))
            for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
            for a in (math.pi / 2 * (q + i / n) for i in range(n + 1))]

def poligono(nome, pontos, esp, mat, pai=None, pos=(0, 0, 0), bisel=.05, rot=(math.pi / 2, 0, 0)):
    c = bpy.data.curves.new(nome, "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.extrude, c.bevel_depth, c.bevel_resolution = max(esp / 2 - bisel, .001), bisel, 3
    c.offset = -bisel
    s = c.splines.new("POLY")
    s.points.add(len(pontos) - 1)
    for p, (x, y) in zip(s.points, pontos):
        p.co = (x, y, 0, 1)
    s.use_cyclic_u = True
    return ligar(nome, c, pai, pos, rot, mat)

def placa(nome, w, h, r, esp, mat, pai=None, pos=(0, 0, 0), bisel=.05):
    return poligono(nome, contorno(w, h, r), esp, mat, pai, pos, bisel)

def tela(nome, w, h, r, mat, pai, pos, prop=None):
    """Face plana com cantos redondos e UV. 'prop' = altura/largura da imagem (corta, nunca estica)."""
    pts = contorno(w, h, r)
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(x, 0, z) for x, z in pts], [], [list(range(len(pts)))])
    alvo, prop = h / w, prop or h / w
    ku, kv = (prop / alvo, 1) if alvo > prop else (1, alvo / prop)
    uv = me.uv_layers.new(name="UV")
    for l in me.loops:
        x, z = pts[l.vertex_index]
        uv.data[l.index].uv = (.5 + x / w * ku, .5 + z / h * kv)
    return ligar(nome, me, pai, pos, mat=mat)

def cubo(nome, lado, mat, pai=None, pos=(0, 0, 0), rot=(0, 0, 0)):
    m = lado / 2
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(x, y, z) for x in (-m, m) for y in (-m, m) for z in (-m, m)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    for p in me.polygons:
        p.use_smooth = True
    o = ligar(nome, me, pai, pos, rot, mat)
    b = o.modifiers.new("Cantos", "BEVEL")
    b.width, b.segments = lado * .17, 5
    return o

def vazio(nome, pos=(0, 0, 0), pai=None):
    o = bpy.data.objects.new(nome, None)
    o.empty_display_size = .5
    col.objects.link(o)
    o.location, o.parent = pos, pai
    return o

# ───────── texto 3D, uma letra por objeto
FONTE = {"papel": bpy.data.fonts.load(achar("DMSans-ExtraBold.ttf"), check_existing=True),
         "ouro": bpy.data.fonts.load(achar("Newsreader-Italico.ttf"), check_existing=True)}
_regua = bpy.data.objects.new("_regua", bpy.data.curves.new("_regua", "FONT"))
col.objects.link(_regua)

def direita(txt, estilo):
    """Borda direita do texto em tamanho 1. Espaço no fim não tem tinta, então mede com um ponto."""
    _regua.data.font, _regua.data.body = FONTE[estilo], txt
    bpy.context.view_layer.update()
    return max(v[0] for v in _regua.bound_box) if txt else 0.

def avanco(txt, estilo):
    return direita(txt + ".", estilo) - direita(".", estilo)

AR = .018                               # respiro entre letras: em 3D elas engordam e se encostam
def frase(nome, linhas, pai, topo, tam, larg=9.2, entre=.98, esp=.5, y=0):
    """Monta a frase centralizada. 'topo' é a altura (z) da primeira linha de base."""
    letras, z = [], topo
    for nl, linha in enumerate(linhas):
        # a Newsreader entra maior: a altura do x dela é menor que a da DM Sans
        fat = {"papel": 1., "ouro": 1.22}
        x, plano = 0., []
        for txt, est in linha:
            for i, ch in enumerate(txt):
                if ch != " ":
                    plano.append((ch, est, x + (direita(txt[:i + 1], est) - direita(ch, est) + i * AR) * fat[est]))
            x += (avanco(txt, est) + len(txt) * AR) * fat[est]
        t = min(tam, larg / x)
        if nl:
            z -= tam * entre * (1.08 if any(e == "ouro" for _, e in linha) else 1)
        for ch, est, dx in plano:
            c = bpy.data.curves.new(f"{nome} {ch}", "FONT")
            c.body, c.font, c.size = ch, FONTE[est], t * fat[est]
            c.extrude, c.bevel_depth, c.bevel_resolution = esp / 2, .016 * t, 3
            c.offset = -.012 * t            # o bisel engorda a letra; isto devolve o peso original
            letras.append(ligar(f"{nome} {ch}", c, pai, ((dx - x / 2) * t, y, z), (math.pi / 2, 0, 0), M_ESTILO[est]))
    return letras

def entra(letras, q, passo=1.2, dur=16):
    """Cada letra sobe girando do chão da frase e assenta parada."""
    for i, o in enumerate(letras):
        f, p = round(q + i * passo), o.location.copy()
        visivel(o, f)
        chave(o, "location", f, p + Vector((0, 3.5, -1.6)))
        chave(o, "location", f + dur, p)
        chave(o, "rotation_euler", f, (math.pi / 2 + 1.7, 0, .25))
        chave(o, "rotation_euler", f + dur, (math.pi / 2, 0, 0))

# ───────── mundo: parede, chão e pixels fora de foco
SX = 34.                                # distância entre as estações
EST = [vazio(f"Estacao {i + 1}", (SX * i, 0, 0)) for i in range(5)]
meio = SX * 2

def plano(nome, w, h, mat, pos, rot):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    return ligar(nome, me, None, pos, rot, mat)

plano("Chao", SX * 8, 120, M_CHAO, (meio, 20, -9.2), (0, 0, 0))
plano("Parede", SX * 8, 90, M_PAREDE, (meio, 46, 20), (math.pi / 2, 0, 0))

for i, e in enumerate(EST):
    # nas bordas da tela, atrás e à frente: nunca atrás do texto
    for k in range(7):
        lado = -1 if k % 2 else 1
        frente = k > 4
        y = R.uniform(-13, -10) if frente else R.uniform(9, 26)
        abre = (24 + y) / 24
        x = lado * (R.uniform(5.2, 6.0) if frente else R.uniform(3.6, 6.4)) * abre
        z = R.choice((R.uniform(7.2, 9.4), R.uniform(-8.6, -5.4))) * abre
        z = max(z, -8.2) if not frente else z
        c = cubo(f"Pixel fundo {i + 1}.{k}", R.uniform(.5, .8) if frente else R.uniform(1., 2.2), M_OURO, e,
                 (x, y, z), [R.uniform(0, 3) for _ in range(3)])
        r = c.rotation_euler.copy()
        chave(c, "rotation_euler", 1, r, "LINEAR")
        chave(c, "rotation_euler", FIM, (r.x + R.uniform(-3, 3), r.y + R.uniform(-3, 3), r.z + 4), "LINEAR")

# ───────── luz: um jogo por estação
def luz(nome, pai, pos, alvo, tam, forca, cor="#FFFFFF"):
    d = bpy.data.lights.new(nome, "AREA")
    d.shape, d.size, d.energy, d.color = "SQUARE", tam, forca, lin(cor)[:3]
    o = ligar(nome, d, pai, pos)
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return d

CONTRA = []
for i, e in enumerate(EST):
    luz(f"Principal {i + 1}", e, (-8, -13, 13), (0, 0, 0), 9, 2600, "#FFF1DC")
    luz(f"Recorte {i + 1}", e, (9, 9, 9), (0, 0, 0), 7, 3200, "#F2C166")
    CONTRA.append(luz(f"Fundo {i + 1}", e, (0, 24, -4), (0, 46, 4), 14, 5200, "#B9822B"))

mundo = bpy.data.worlds.new("Mundo")
cena.world = mundo
mundo.use_nodes = True
fundo = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
fundo.inputs[0].default_value, fundo.inputs[1].default_value = lin("#6B5238"), .55

# ───────── o protagonista
PIXEL = cubo("PIXEL", 1.5, M_OURO)
def pixel(q, est, pos, rot=None, esc=None, tipo="EXPO", ease="EASE_OUT"):
    chave(PIXEL, "location", q, (SX * (est - 1) + pos[0], pos[1], pos[2]), tipo, ease)
    if rot is not None:
        chave(PIXEL, "rotation_euler", q, rot, tipo, ease)
    if esc is not None:
        chave(PIXEL, "scale", q, (esc,) * 3, tipo, ease)

# ═══ CENA 1 · 0 a 5 s · "Não olhe para o pixel." / "Olhou, né?"
gancho = frase("Gancho", T_GANCHO, EST[0], 4.6, 2.35)
IMPACTO = 78
pixel(1, 1, (-3.1, -1.6, 7.3), (.5, .3, .2), 1, "SINE", "EASE_IN_OUT")
pixel(16, 1, (3.4, -2.4, 6.6), (.9, 1.6, .5), 1, "SINE", "EASE_IN_OUT")
pixel(32, 1, (3.6, -2.8, -2.6), (2.1, 2.2, 1.6), 1, "SINE", "EASE_IN_OUT")
pixel(48, 1, (-3.3, -2.8, -3.0), (3., 3.5, 2.6), 1, "SINE", "EASE_IN_OUT")
pixel(64, 1, (-4.6, -8., 4.4), (4., 4.4, 3.4), 1.1, "EXPO", "EASE_IN")      # toma impulso
pixel(IMPACTO, 1, (0, .4, 2.2), (6., 7., 5.), 1.1)                          # atravessa a frase
for o in gancho:
    p, r = o.location.copy(), o.rotation_euler.copy()
    d = Vector((p.x + .4, 0, p.z - 1.6)).normalized()
    atraso = round((p - Vector((0, 0, 2.2))).length * .5)
    chave(o, "location", IMPACTO + atraso, p, "CUBIC")
    chave(o, "location", IMPACTO + 30, p + d * R.uniform(8, 13) + Vector((0, R.uniform(-12, 4), 0)))
    chave(o, "rotation_euler", IMPACTO + atraso, r, "CUBIC")
    chave(o, "rotation_euler", IMPACTO + 30, [r[k] + R.uniform(-5, 5) for k in range(3)])
    visivel(o, ate=IMPACTO + 31)
piada = frase("Piada", T_PIADA, EST[0], 2.6, 2.9)
entra(piada, 92, 1.5, 13)
pixel(94, 1, (0, 0, -3.6), (2 * math.pi, 2 * math.pi, 2 * math.pi + .5), 1.25)
pixel(112, 1, (0, 0, -3.6), (2 * math.pi, 2 * math.pi, 2 * math.pi + .5), 1.25, "QUAD")
pixel(120, 1, (0, 0, -2.7), (2 * math.pi, 2 * math.pi, 3 * math.pi), 1.25, "BOUNCE")   # pulinho de quem foi pego
pixel(136, 1, (0, 0, -3.6), (2 * math.pi, 2 * math.pi, 4 * math.pi), 1.25, "EXPO", "EASE_IN_OUT")

# ═══ CENA 2 · 5 a 9,5 s · o pixel vira a agulha da timeline
entra(frase("Motion", T_MOTION, EST[1], 5.2, 2.7), 147, 1.2)
mesa = vazio("Timeline", (0, 0, -2.6), EST[1])
mesa.rotation_euler = (-.16, 0, 0)
placa("Mesa", 10., 7.6, .5, .5, M_PAINEL, mesa, (0, .6, 0), .08)
for k in range(21):
    placa("Tique", .05, .42 if k % 5 == 0 else .22, .02, .06, M_REGUA, mesa, (-4.4 + k * .44, .3, 3.1), .01)
DE, ATE, XA, XB = 172, 262, -4.4, 4.4
CLIPES = [(1.9, LILAS, [(-4.4, 1.9), (-2.35, 3.3), (1.1, 2.6)]),
          (.45, AZUL, [(-3.7, 2.8), (-.75, 1.7), (1.1, 3.2)]),
          (-1., ROSA, [(-4.4, 3.2), (-1.05, 2.5), (1.6, 2.3)]),
          (-2.45, OURO, [(-3.2, 4.2), (1.2, 3.)])]
for z, cor, itens in CLIPES:
    for x0, w in itens:
        c = placa("Clipe", w, 1.12, .2, .5, M_TRILHA[cor], mesa, (x0 + w / 2, .1, z), .07)
        q = round(DE + (x0 - XA) / (XB - XA) * (ATE - DE))
        p = c.location.copy()
        chave(c, "location", q, p, "BACK")
        chave(c, "location", q + 12, p + Vector((0, -.95, 0)))
haste = placa("Agulha", .11, 6.9, .05, .11, M_OURO, mesa, (XA, -1.5, .1), .03)
estalo(haste, 160, 12)
chave(haste, "location", DE, (XA, -1.5, .1), "LINEAR")
chave(haste, "location", ATE, (XB, -1.5, .1), "LINEAR")

def topo_agulha(x):                     # a cabeça acompanha a inclinação da mesa
    c, s = math.cos(-.16), math.sin(-.16)
    return (x, -1.5 * c - 3.75 * s, -2.6 - 1.5 * s + 3.75 * c)
G = 4 * math.pi
pixel(160, 2, topo_agulha(XA), (2 * math.pi - .16, 2 * math.pi, G), .62)
pixel(DE, 2, topo_agulha(XA), (2 * math.pi - .16, 2 * math.pi, G), .62, "LINEAR")
pixel(ATE, 2, topo_agulha(XB), (2 * math.pi - .16, 2 * math.pi, G), .62, "EXPO", "EASE_IN_OUT")

# ═══ CENA 3 · 9,5 a 15 s · o celular gira e cada volta é outra marca
entra(frase("Marca", T_MARCA, EST[2], 6.3, 1.75, esp=.4), 293, .8)
fone = vazio("Celular", (0, 0, -2.0), EST[2])
LW, LH = 6.1, 11.4
placa("Corpo", LW + .5, LH + .5, .95, .8, M_TINTA, fone, (0, 0, 0), .12)
placa("Aro", LW + .62, LH + .62, 1., .34, M_OURO, fone, (0, 0, 0), .06)
placa("Camera do fone", 1.9, 1.9, .5, .3, M_PAINEL, fone, (1.7, .45, 4.2), .06)
VIRADAS = [346, 392]
limites = [None] + VIRADAS + [None]
for k, (arq, prop, base, brilho) in enumerate(VIDEOS):
    de, ate = limites[k], limites[k + 1]
    m = material_imagem(f"Video {arq}", arq, [296, VIRADAS[0], VIRADAS[1]][k], [60, 45, 0][k])
    objs = [tela(f"Fundo {arq}", LW, LH, .7, material(f"Base {arq}", base, .5, 0, .8), fone, (0, -.415, 0))]
    alt = LW * prop if prop < 1.5 else LH
    objs.append(tela(f"Tela {arq}", LW - (.0 if prop > 1.5 else .02), alt, .7 if prop > 1.5 else .01,
                     m, fone, (0, -.43, 0), prop))
    for o in objs:
        visivel(o, de, ate)
chave(fone, "location", 290, (0, 0, -16), "EXPO")
chave(fone, "location", 312, (0, 0, -2.0))
chave(fone, "rotation_euler", 290, (.2, 0, -1.6), "EXPO")
chave(fone, "rotation_euler", 312, (0, 0, -.30), "SINE", "EASE_IN_OUT")
volta = 0
for v in VIRADAS:
    chave(fone, "rotation_euler", v - 11, (0, 0, volta + .22), "CUBIC", "EASE_IN_OUT")
    volta += 2 * math.pi
    chave(fone, "rotation_euler", v + 11, (0, 0, volta - .26), "SINE", "EASE_IN_OUT")
chave(fone, "rotation_euler", 440, (0, 0, volta + .22))
# a luz do cenário muda para a cor de cada marca
chave(CONTRA[2], "color", 300, lin(VIDEOS[0][3])[:3], "CONSTANT")
for v, vid in zip(VIRADAS, VIDEOS[1:]):
    ant = VIDEOS[VIDEOS.index(vid) - 1]
    chave(CONTRA[2], "color", v - 6, lin(ant[3])[:3], "SINE", "EASE_IN_OUT")
    chave(CONTRA[2], "color", v + 6, lin(vid[3])[:3], "CONSTANT")
CONTRA[2].energy = 9000
# o pixel dá a volta no celular e comanda cada virada
A = 4 * math.pi
pixel(300, 3, (-4.4, -2, 2.6), (.3, A, A), .7, "SINE", "EASE_IN_OUT")
pixel(330, 3, (-4.4, -2, 1.2), (.3, A + 1, A), .7, "CUBIC", "EASE_IN_OUT")
pixel(352, 3, (4.4, -3, -1.4), (.3, A + 4, A + 3), .7, "SINE", "EASE_IN_OUT")
pixel(378, 3, (4.4, -3, 0.), (.3, A + 5, A + 3), .7, "CUBIC", "EASE_IN_OUT")
pixel(400, 3, (-4.4, -3, -2.4), (.3, A + 8, A), .7, "SINE", "EASE_IN_OUT")
pixel(434, 3, (-4.4, -3, -1.2), (.3, A + 9, A), .7, "EXPO", "EASE_IN_OUT")

# ═══ CENA 4 · 15 a 17,5 s · cinco vídeos, um por toque
entra(frase("Oferta", T_OFERTA, EST[3], 5.4, 2.4), 440, .8, 14)
for k in range(5):
    arq, prop, base, _ = VIDEOS[k % 3]
    v = vazio(f"Video {k + 1}", ((k - 2) * 1.62, abs(k - 2) * .9 - 1.2, -2.2 - abs(k - 2) * .38), EST[3])
    v.rotation_euler = (0, (k - 2) * .10, (k - 2) * -.16)
    w, h = 2.75, 4.9
    placa(f"Cartao {k + 1}", w + .2, h + .2, .42, .3, M_PAPEL, v, (0, 0, 0), .05)
    tela(f"Base cartao {k + 1}", w, h, .34, material(f"Base cartao {k + 1}", base, .5, 0, .8), v, (0, -.16, 0))
    m = material_imagem(f"Video cartao {k + 1}", arq, 440, [75, 150, 95, 110, 60][k])
    tela(f"Tela cartao {k + 1}", w - .02, w * prop if prop < 1.5 else h, .01 if prop < 1.5 else .34, m, v, (0, -.175, 0), prop)
    q = 448 + k * 8
    estalo(v, q, 14)
    p = v.location.copy()
    chave(v, "location", q, p + Vector((0, -6, -5)))
    chave(v, "location", q + 14, p)
    # o pixel quica de cartão em cartão
    pixel(q, 4, ((k - 2) * 1.62, -2.4, 1.6), (.4, A + 9 + k, A), .55, "SINE")
    if k < 4:
        pixel(q + 3, 4, ((k - 1.5) * 1.62, -2.4, 2.3), None, None, "SINE", "EASE_IN")
pixel(512, 4, (3.24, -2.4, 1.6), (.4, A + 15, A), .55, "EXPO", "EASE_IN_OUT")

# ═══ CENA 5 · 17,5 a 21 s · o pixel pousa como o ponto da logo
def logo_svg(pai, larg, z):
    svg = open(achar("logo.svg"), encoding="utf-8").read()
    x0, y0, w, h = map(float, re.search(r'viewBox="([^"]+)"', svg)[1].split())
    k, cx, cy = larg / w, x0 + w / 2, y0 + h / 2
    P = lambda x, y: ((x - cx) * k, (cy - y) * k)
    partes = []
    for n, (cor, d) in enumerate(re.findall(r'<path fill="([^"]+)" d="([^"]+)"', svg)):
        c = bpy.data.curves.new(f"Logo {n}", "CURVE")
        c.dimensions, c.fill_mode, c.resolution_u = "2D", "BOTH", 1
        c.extrude, c.bevel_depth, c.bevel_resolution = .16, .02, 2
        tok = re.findall(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?", d)
        i, cmd, cur, pts = 0, "", (0., 0.), []
        def fechar(pts):
            limpo = [p for j, p in enumerate(pts) if math.dist(p, pts[j - 1]) > 1e-4]
            if len(limpo) > 2:
                s = c.splines.new("POLY")
                s.points.add(len(limpo) - 1)
                for sp, p in zip(s.points, limpo):
                    sp.co = (*P(*p), 0, 1)
                s.use_cyclic_u = True
        while i < len(tok):
            if tok[i].isalpha():
                cmd = tok[i]
                i += 1
                if cmd == "Z":
                    fechar(pts)
                    pts = []
                    continue
            ler = lambda q: [float(v) for v in tok[i:i + q]]
            if cmd in "ML":
                cur = tuple(ler(2)); i += 2
                if cmd == "M":
                    pts, cmd = [], "L"
            elif cmd == "H":
                cur = (ler(1)[0], cur[1]); i += 1
            elif cmd == "V":
                cur = (cur[0], ler(1)[0]); i += 1
            elif cmd == "Q":
                a, b, e, f = ler(4); i += 4
                pts += [((1 - t) ** 2 * cur[0] + 2 * t * (1 - t) * a + t * t * e,
                         (1 - t) ** 2 * cur[1] + 2 * t * (1 - t) * b + t * t * f) for t in (.2, .4, .6, .8)]
                cur = (e, f)
            else:
                raise ValueError("Comando SVG não previsto: " + cmd)
            pts.append(cur)
        partes.append(ligar(f"Logo {n}", c, pai, (0, 0, z), (math.pi / 2, 0, 0), M_OURO if cor == OURO else M_PAPEL))
    rx, ry, rl = map(float, re.search(r'<rect x="([\d.]+)" y="(-?[\d.]+)" width="([\d.]+)"', svg).groups())
    px, pz = P(rx + rl / 2, ry + rl / 2)
    return partes, (px, pz + z), rl * k

ZL = 4.7                                # altura da logo
(alca_e, nome_logo, alca_d), PONTO, LADO = logo_svg(EST[4], 9.5, ZL)
POUSO = 544
visivel(nome_logo, 523)
chave(nome_logo, "location", 523, (0, 6, ZL))
chave(nome_logo, "location", 538, (0, 0, ZL))
chave(nome_logo, "rotation_euler", 523, (math.pi / 2 + 1.2, 0, 0))
chave(nome_logo, "rotation_euler", 538, (math.pi / 2, 0, 0))
for o, s in ((alca_e, 1), (alca_d, -1)):    # as alças fecham na palavra quando o pixel pousa
    visivel(o, POUSO - 4)
    chave(o, "location", POUSO - 4, (s * 3.6, 0, ZL), "BACK")
    chave(o, "location", POUSO + 10, (0, 0, ZL))
volta_final = 6 * math.pi
pixel(526, 5, (4.2, -9, 7.5), (1.2, volta_final - 3, A - 2), .8, "QUAD", "EASE_IN")
pixel(POUSO, 5, (PONTO[0], 0, PONTO[1]), (0, volta_final, A), LADO / 1.5)
entra(frase("Prazo", T_PRAZO, EST[4], 1.75, 1.55, 8.6, esp=.35), 548, .5, 12)

botao = vazio("Botao", (0, 0, -2.3), EST[4])
placa("Pilula", 8.6, 1.75, .87, .6, M_OURO, botao, (0, 0, 0), .12)
let = []
M_ESTILO["tinta"], FONTE["tinta"] = M_TINTA, FONTE["papel"]
_orig = M_ESTILO["papel"]; M_ESTILO["papel"] = M_TINTA
let = frase("CTA", [[(T_BOTAO, "papel")]], botao, -.26, .74, 6.3, esp=.05, y=-.33)
M_ESTILO["papel"] = _orig
for o in let:
    o.location.x += .62
tela("Icone WhatsApp", 1.12, 1.12, .01, material_imagem("WhatsApp", "whatsapp.png"), botao, (-3.4, -.36, 0))
estalo(botao, 562, 16)
CLIQUE = 602
seta = [(0, 0), (0, -1.45), (.34, -1.13), (.56, -1.62), (.79, -1.52), (.57, -1.04), (1.02, -1.0)]
cursor = poligono("Cursor", seta, .22, M_PAPEL, EST[4], (7, -2, -7), .04)
chave(cursor, "location", 580, (7, -2, -7), "EXPO", "EASE_OUT")
chave(cursor, "location", 598, (3.75, -1.4, -2.75), "SINE")
chave(cursor, "location", CLIQUE, (3.75, -.9, -2.75), "SINE")
chave(cursor, "location", CLIQUE + 5, (3.75, -1.4, -2.75))
chave(botao, "scale", CLIQUE - 2, (1,) * 3, "SINE")
chave(botao, "scale", CLIQUE, (.93,) * 3, "BACK")
chave(botao, "scale", CLIQUE + 10, (1,) * 3)

# ───────── câmera contínua: um trilho que nunca para de todo
trilho = vazio("Trilho da camera")
cd = bpy.data.cameras.new("Camera")
cam = ligar("Camera", cd, trilho, (0, -24, 0), (math.pi / 2, 0, 0))
cena.camera = cam
cd.sensor_fit, cd.sensor_height, cd.lens = "VERTICAL", 24, 30    # 1 unidade = 100 px em Y = 0
cd.clip_end = 300
cd.dof.use_dof, cd.dof.focus_object, cd.dof.aperture_fstop = True, trilho, .09

def camera(q, est, rx, rz, dist, tipo="SINE", ease="EASE_IN_OUT"):
    chave(trilho, "location", q, (SX * (est - 1), 0, 0), tipo, ease)
    chave(trilho, "rotation_euler", q, (rx, 0, rz), tipo, ease)
    chave(cam, "location", q, (0, -dist, 0), tipo, ease)

camera(1, 1, -.02, -.10, 24.6)
camera(IMPACTO, 1, -.04, .07, 23.8, "EXPO", "EASE_OUT")
camera(IMPACTO + 12, 1, -.02, -.05, 25.5)
camera(139, 1, -.02, .05, 24.4, "EXPO", "EASE_IN_OUT")
camera(159, 2, -.05, -.20, 25.0)
camera(284, 2, -.02, .13, 24.6, "EXPO", "EASE_IN_OUT")
camera(304, 3, -.03, -.07, 25.2)
camera(434, 3, -.01, .07, 24.6, "EXPO", "EASE_IN_OUT")
camera(454, 4, -.05, -.09, 25.2)
camera(516, 4, -.02, .06, 24.6, "EXPO", "EASE_IN_OUT")
camera(538, 5, -.04, -.08, 26.)
camera(FIM - 24, 5, 0, 0, 25.0)         # o último quase-segundo fica parado, para servir de capa

bpy.data.objects.remove(_regua, do_unlink=True)

# ───────── render
r = cena.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, ESCALA_RENDER
cena.view_settings.view_transform = "Standard"      # mantém as cores exatas da marca
def pronto_motor():
    if MOTOR == "CYCLES":
        try:
            r.engine = "CYCLES"
        except TypeError:
            bpy.ops.preferences.addon_enable(module="cycles")
            r.engine = "CYCLES"
        cena.cycles.samples, cena.cycles.use_denoising = AMOSTRAS, True
    else:
        for nome in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):    # o nome muda entre as versões
            try:
                r.engine = nome
                break
            except TypeError:
                pass
        cena.eevee.taa_render_samples = AMOSTRAS
        cena.eevee.use_raytracing = True
pronto_motor()
r.use_motion_blur, r.motion_blur_shutter = BORRAO, .5
if hasattr(r.image_settings, "media_type"):         # Blender 5
    r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
r.filepath = os.path.join(PASTA, "render", "pixel-motion-3d.mp4")
r.ffmpeg.audio_codec, r.ffmpeg.audio_bitrate = "AAC", 192

# ───────── som: se existir assets/trilha.wav, ela entra na linha do tempo e no render
trilha_som = os.path.join(PASTA, "assets", "trilha.wav")
ed = cena.sequence_editor_create()
faixas = ed.strips if hasattr(ed, "strips") else ed.sequences
for f in list(faixas):
    faixas.remove(f)
if os.path.isfile(trilha_som):
    faixas.new_sound("Trilha", trilha_som, 1, 1)
    cena.sync_mode = "AUDIO_SYNC"           # a prévia pula quadros para não sair do som
    r.use_sequencer = True
cena.frame_set(1)

for janela in getattr(bpy.context.window_manager, "windows", []):   # já abre vendo pela câmera
    for area in janela.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"

_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--salvar" in _args:
    destino = os.path.abspath(_args[_args.index("--salvar") + 1])
    # o Blender não embute vídeos no .blend: mantenha a pasta assets junto dele
    bpy.ops.wm.save_as_mainfile(filepath=destino, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
print(f"Pixel Motion 3D pronto: {len(bpy.data.objects)} objetos, {FIM} quadros.")

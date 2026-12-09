"""Demo reel Pixel Media 2026: decupagem, corte dos trechos, HTML (HyperFrames) e mix de áudio.

Uso:  python reel.py prep     corta os trechos de cada formato em build/assets/clips/<fmt>/
      python reel.py html     gera build/index-916.html e build/index-45.html
      python reel.py audio    gera build/assets/mix.wav (música + sound FX)
Tudo é cortado na grade da música (Tame Impala, Loser): 85,44 BPM, uma batida a cada 0,70225 s.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "videos")
BUILD = os.path.join(HERE, "build")
SONG = os.path.join(HERE, "Tame_Impala_-_Loser_(mp3.pm).mp3")

B = 0.70225            # uma batida
T0 = 1.90              # a música entra aqui (batida n0)
SONG_IN = 136.438      # a batida da música que cai em T0 (mesmo trecho da referência)
DUR = 30.0
FMTS = {"916": (1080, 1920), "45": (1080, 1350), "169": (1920, 1080)}
def n(k): return round(T0 + k * B, 3)

# 01..20: mesma ordem das folhas de contato originais; os vídeos do Felipe Show (adicionados depois) viram 21..23
_all = sorted(os.listdir(SRC))
FILES = [x for x in _all if "FELIPE" not in x.upper()] + [x for x in _all if "FELIPE" in x.upper()]
def f(i): return FILES[i - 1]

# categoria e cliente de cada vídeo (pelo índice da folha de contato)
TAG = {1: ("VAREJO", "Benoliel"), 2: ("AUTOMOTIVO", "Haval · Betral-e"), 3: ("EDUCAÇÃO", "Fisk"),
       4: ("EDUCAÇÃO", "Fisk"), 5: ("MODA", "Benoliel"), 6: ("FITNESS", "CT Conceito"),
       7: ("AUTOMOTIVO", "GWM Poer"), 8: ("AUTOMOTIVO", "Haval H6 GT"), 9: ("AUTOMOTIVO", "JCAR Veículos"),
       10: ("LIFESTYLE", "Olive"), 11: ("VAREJO", "Benoliel"), 12: ("MODA", "Sergio's"),
       13: ("MODA", "Sergio's"), 14: ("VAREJO", "Benoliel"), 15: ("GASTRONOMIA", "Kopenhagen"),
       16: ("SAÚDE", "Odontologia"), 17: ("EDUCAÇÃO", "Fisk"), 18: ("GASTRONOMIA", "Mustache"),
       19: ("EDUCAÇÃO", "Fisk"), 20: ("LIFESTYLE", "Olive"),
       21: ("POLÍTICA", "Felipe Show"), 22: ("POLÍTICA", "Felipe Show"), 23: ("POLÍTICA", "Felipe Show")}

# ---------- decupagem: (id, vídeo, segundo no vídeo, início na timeline, duração, papel) ----------
def edl():
    c = []
    # intro: 12 flashes no cartão central
    fl = [(1, 21.3), (5, 8.9), (7, 22.0), (13, 23.8), (20, 15.5), (9, 8.8), (18, 35.9), (10, 19.4),
          (2, 56.3), (14, 21.7), (15, 1.3), (12, 46.8)]
    for k, (v, t) in enumerate(fl):
        c.append((f"in{k}", v, t, round(0.12 + k * 0.125, 3), 0.125, "intro"))
    # colagem atrás do logo: 3 cartões em n1, 3 em n2, 2 em n3
    col = [(23, 13.9), (11, 17.4), (19, 19.7), (3, 33.5), (20, 36.2), (8, 46.6), (6, 13.5), (12, 29.0)]
    for k, (v, t) in enumerate(col):
        s = n(1 + (0 if k < 3 else 1 if k < 6 else 2))
        c.append((f"co{k}", v, t, s, round(n(4) - s, 3), "collage"))
    # herói: 8 verticais em tela cheia, uma por batida
    hero = [(2, 8.0), (12, 20.1), (18, 5.1), (20, 25.8), (21, 41.3), (13, 11.3), (6, 9.6), (15, 8.8)]
    for k, (v, t) in enumerate(hero):
        c.append((f"he{k}", v, t, n(4 + k), B, "hero"))
    # filmes horizontais: duas levas de 4 batidas
    films = [[(1, 8.8), (5, 16.6), (9, 8.8)], [(14, 21.7), (22, 1.0), (5, 3.8)]]
    for s, leva in enumerate(films):
        for r, (v, t) in enumerate(leva):
            c.append((f"fi{s}{r}", v, t, n(12 + 4 * s), round(4 * B, 3), "film"))
    # conteúdo: trípticos de verticais, troca a cada 2 batidas
    tri = [[(17, 22.2), (16, 9.7), (19, 10.6)], [(4, 54.7), (13, 1.3), (6, 17.3)],
           [(11, 4.0), (3, 2.6), (12, 11.2)], [(18, 25.6), (7, 26.9), (10, 41.0)]]
    for s, leva in enumerate(tri):
        for r, (v, t) in enumerate(leva):
            d = 2 * B + (0.35 if s < 3 else 0)       # a leva de baixo continua até a próxima cobrir
            c.append((f"tr{s}{r}", v, t, n(20 + 2 * s), round(d, 3), "tri"))
    # aceleração: 16 cortes de meia batida
    fast = [(14, 8.9), (7, 46.4), (15, 18.8), (5, 8.9), (20, 8.6), (18, 32.5), (5, 1.3), (10, 19.4),
            (2, 72.4), (12, 2.2), (9, 6.3), (19, 22.7), (3, 49.0), (21, 50.5), (16, 22.6), (1, 1.3)]
    for k, (v, t) in enumerate(fast):
        c.append((f"fa{k}", v, t, round(n(28) + k * B / 2, 3), round(B / 2, 3), "fast"))
    return c

# ---------- geometria por formato ----------
def geo(fmt):
    W, H = FMTS[fmt]
    tall, wide = fmt == "916", fmt == "169"
    g = {"W": W, "H": H}
    ch = round(H * (0.52 if tall else 0.62) / 2) * 2
    g["intro"] = ((W - ch * 9 // 16) // 2 // 2 * 2, (H - ch) // 2, ch * 9 // 16 // 2 * 2, ch)
    if wide:
        chh = round(H * 0.37 / 2) * 2
        cw = round(chh * 9 / 16 / 2) * 2
        spots = [(.3, .23), (.7, .23), (.9, .27), (.3, .78), (.7, .78), (.1, .74), (.1, .27), (.9, .74)]
    else:
        cw = round(W * (0.24 if tall else 0.19) / 2) * 2
        chh = round(cw * 16 / 9 / 2) * 2
        spots = [(.17, .19), (.5, .14), (.83, .19), (.17, .81), (.5, .86), (.83, .81), (.03, .5), (.97, .5)]
    g["collage"] = [(round(x * W - cw / 2), round(y * H - chh / 2), cw, chh) for x, y in spots]
    g["full"] = (0, 0, W, H)
    if wide:     # dois filmes lado a lado
        fw, fh, gap = 880, 496, 40
        left = (W - 2 * fw - gap) // 2
        g["film"] = [(left + r * (fw + gap), (H - fh) // 2 + 20, fw, fh) for r in range(2)]
    else:
        rows = 3 if tall else 2
        fw, fh, gap = 960, 540, 28
        top = (H - rows * fh - (rows - 1) * gap) // 2
        g["film"] = [((W - fw) // 2, top + r * (fh + gap), fw, fh) for r in range(rows)]
    tw, th, tg = (360, 640, 30) if wide else (320, (902 if tall else 600), 20)  # 9:16 recorta só as laterais
    tl = (W - 3 * tw - 2 * tg) // 2
    tt = (H - th) // 2 + (40 if tall else 30)
    g["tri"] = [(tl + r * (tw + tg), tt, tw, th) for r in range(3)]
    g["label_bottom"] = 400 if tall else 96     # acima da interface do Reels
    return g

def box(fmt, cid, role):
    g = geo(fmt)
    if role == "intro": return g["intro"]
    if role == "collage": return g["collage"][int(cid[2:])]
    if role in ("hero", "fast"): return g["full"]
    if role == "film": return g["film"][int(cid[3])]
    if role == "tri": return g["tri"][int(cid[3])]

def used(fmt, cid, role):
    return not (role == "film" and int(cid[3]) >= len(geo(fmt)["film"]))

# ---------- prep: corta cada trecho já no tamanho em que aparece ----------
def scene_cuts(path, t, d):
    """Cortes de cena dentro de [t, t+d] (para não pegar uma emenda no meio de um trecho)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{max(0, t - 0.05):.3f}", "-t", f"{d + 0.1:.3f}", "-i", path,
                        "-vf", "scale=160:-2,select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = []
    for line in r.stderr.splitlines():
        if "pts_time:" in line:
            out.append(max(0, t - 0.05) + float(line.split("pts_time:")[1].split()[0]))
    return [x for x in out if t + 0.02 < x < t + d - 0.02]

def safe_start(path, t, d):
    for _ in range(3):
        cuts = scene_cuts(path, t, d)
        if not cuts: return t
        c0 = cuts[0]
        t = c0 + 0.04 if c0 - t < d / 2 else c0 - d - 0.04
    return t

def vertical(v):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", os.path.join(SRC, f(v))], capture_output=True, text=True, encoding="utf-8")
    w, h = map(int, r.stdout.split()[0].split(",")[:2])
    return h > w

def prep():
    starts_file = os.path.join(BUILD, "starts.json")
    starts = json.load(open(starts_file)) if os.path.exists(starts_file) else {}
    clips = edl()
    def fix(c):
        cid, v, t, s, d, role = c
        key = f"{cid}|{v}|{t}|{d}"
        if key not in starts:
            starts[key] = round(safe_start(os.path.join(SRC, f(v)), t, d + 0.1), 3)
        return c
    with ThreadPoolExecutor(6) as ex: list(ex.map(fix, clips))
    json.dump(starts, open(starts_file, "w"), indent=1)
    moved = [(k, v) for k, v in starts.items() if abs(float(k.split("|")[2]) - v) > 0.01]
    for k, v in moved: print("ajustado para fugir de corte:", k, "->", v)
    jobs = []
    for fmt in FMTS:
        os.makedirs(os.path.join(BUILD, "assets", "clips", fmt), exist_ok=True)
        for cid, v, t, s, d, role in clips:
            if not used(fmt, cid, role): continue
            x, y, w, h = box(fmt, cid, role)
            out = os.path.join(BUILD, "assets", "clips", fmt, cid + ".mp4")
            if os.path.exists(out): continue
            ss = starts[f"{cid}|{v}|{t}|{d}"]
            vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps=30,format=yuv420p"
            if w > h and role in ("hero", "fast") and vertical(v):
                # vertical em tela larga: inteiro no centro, sobre ele mesmo desfocado
                vf = (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=40:2,eq=brightness=-0.18[bg];"
                      f"[b]scale=-2:{h}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,format=yuv420p")
            jobs.append(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{d + 0.15:.3f}", "-i", os.path.join(SRC, f(v)),
                         "-vf", vf,
                         "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-g", "15", "-movflags", "+faststart", out])
    def run(cmd):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode: print("FALHOU", cmd[-1], r.stderr[-300:])
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
    print(f"{len(jobs)} trechos cortados")

# ---------- áudio: música na grade + sound FX ----------
SFX_PEAK = {"click": 0.001, "hit": 0.116, "pop": 0.034, "swoosh": 2.288, "tap": 0.001, "zoom": 0.792}
def sfx_cues():
    q = [("click", round(0.12 + k * 0.125, 3), 4) for k in range(12)]
    q += [("pop", 1.62, 0), ("hit", n(0), 0)]
    q += [("pop", n(k), -7) for k in (1, 2, 3)]
    q += [("swoosh", n(4), -10), ("swoosh", n(12), -9), ("swoosh", n(16), -13), ("swoosh", n(20), -10)]
    q += [("tap", n(k), -6) for k in (22, 24, 26)]
    q += [("zoom", n(28), -3), ("hit", n(36), 3)]
    return q

def audio():
    mix = os.path.join(BUILD, "assets", "mix.wav")
    pre = 0.03
    inputs = ["-ss", f"{SONG_IN - pre:.3f}", "-t", f"{DUR - T0 + pre:.3f}", "-i", SONG]
    fx = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={DUR - T0 + pre - 1.9:.3f}:d=1.9,"
          f"adelay={int((T0 - pre) * 1000)}|{int((T0 - pre) * 1000)},volume=-2dB[m]"]
    labels = ["[m]"]
    for i, (name, t, db) in enumerate(sfx_cues(), 1):
        inputs += ["-i", os.path.join(BUILD, "assets", "sfx", name + ".mp3")]
        start = t - SFX_PEAK[name]
        trim = max(0.0, -start)
        ms = int(max(0.0, start) * 1000)
        fx.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=start={trim:.3f},asetpts=PTS-STARTPTS,"
                  f"volume={db}dB,adelay={ms}|{ms}[s{i}]")
        labels.append(f"[s{i}]")
    fx.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{DUR},"
              "loudnorm=I=-14:TP=-1.0:LRA=11[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fx), "-map", "[out]",
                    "-ar", "48000", "-c:a", "pcm_s16le", mix], check=True)
    print("mix:", mix)

# ---------- HTML ----------
CSS = """
@font-face{font-family:"DM Sans";src:url(assets/dmsans.woff2) format("woff2");font-weight:100 1000}
:root{--ink:#0A0909;--paper:#F8F7F6;--gold:#C4962A;--gold-l:#E4C98C}
html,body{margin:0;background:var(--ink)}
body{font-family:"DM Sans",sans-serif;color:var(--paper)}
#root{position:relative;overflow:hidden;background:var(--ink)}
.bg{position:absolute;inset:0;background:var(--ink)}
.w{position:absolute;overflow:hidden}
.w video{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.card{border-radius:14px;box-shadow:0 18px 60px rgba(0,0,0,.55)}
.col{position:absolute;overflow:hidden;border-radius:18px;background:#161413}
.px{display:inline-block;width:.42em;height:.42em;border-radius:.08em;background:var(--gold);margin-right:.38em;vertical-align:.08em}
.abs{position:absolute}
.lbl{left:72px;opacity:0}
.lbl .cat{font-weight:800;font-size:58px;letter-spacing:-.02em;line-height:1;text-shadow:0 2px 24px rgba(0,0,0,.45)}
.lbl .cli{font-weight:600;font-size:30px;color:var(--gold-l);margin-top:12px;letter-spacing:.01em;text-shadow:0 2px 16px rgba(0,0,0,.6)}
.head{left:0;right:0;text-align:center;font-weight:800;font-size:40px;letter-spacing:.08em;opacity:0}
.small{font-weight:700;font-size:24px;letter-spacing:.22em;color:rgba(248,247,246,.85)}
.br{position:absolute;width:44px;height:44px;border:0 solid rgba(248,247,246,.7)}
.scrim{position:absolute;left:0;right:0;bottom:0;height:46%;background:linear-gradient(to top,rgba(10,9,9,.72),rgba(10,9,9,0));opacity:0}
.flash{position:absolute;inset:0;background:var(--paper);opacity:0}
.gw{position:absolute;inset:0;background:var(--gold);transform:scaleX(0)}
"""

def html(fmt):
    W, H = FMTS[fmt]
    g = geo(fmt)
    tall = fmt == "916"
    clips = [c for c in edl() if used(fmt, c[0], c[5])]
    el, js = [], []
    A = js.append
    def vid(cid, s, d, extra_cls="", inner=False):
        return (f'<video id="v_{cid}" class="clip" muted playsinline data-start="{s}" data-duration="{d}" '
                f'src="assets/clips/{fmt}/{cid}.mp4"></video>')

    # --- intro ---
    x, y, w, h = g["intro"]
    el.append(f'<div id="introcard" class="w card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
              + "".join(vid(c[0], c[3], c[4]) for c in clips if c[5] == "intro") + "</div>")
    el.append(f'<div id="pixel" class="abs" style="left:{W/2-22}px;top:{H/2-22}px;width:44px;height:44px;border-radius:8px;background:var(--gold);opacity:0"></div>')
    A(f'tl.fromTo("#introcard",{{scale:.9,opacity:0}},{{scale:1,opacity:1,duration:.12,ease:"power2.out"}},0);')
    A(f'tl.to("#introcard",{{scale:.035,borderRadius:"4px",duration:.18,ease:"power3.in"}},1.50);')
    A(f'tl.fromTo("#introcard",{{opacity:1}},{{opacity:0,duration:.01}},1.69);')
    A(f'tl.fromTo("#pixel",{{opacity:0,scale:1}},{{opacity:1,duration:.01}},1.66);')
    A(f'tl.fromTo("#pixel",{{scale:1}},{{scale:.6,duration:.09,ease:"power2.out"}},1.68);')
    A(f'tl.fromTo("#pixel",{{scale:.6}},{{scale:1,duration:.09,ease:"power2.in"}},1.77);')
    # contador e marcas da intro
    el.append(f'<div id="introtxt" class="abs small" style="left:0;right:0;top:{y-70}px;text-align:center;opacity:0">DEMO REEL 2026</div>')
    el.append(f'<div id="introcnt" class="abs small" style="left:0;right:0;top:{y+h+40}px;text-align:center;opacity:0;color:var(--gold)">'
              + "".join(f'<span id="cnt{k}" style="position:absolute;left:0;right:0;opacity:0">{k+1:02d} / 20</span>' for k in range(12)) + "</div>")
    A('tl.fromTo(["#introtxt","#introcnt"],{opacity:0},{opacity:1,duration:.15},.1);')
    A('tl.to(["#introtxt","#introcnt"],{opacity:0,duration:.12},1.5);')
    for k in range(12):
        t = round(0.12 + k * 0.125, 3)
        A(f'tl.fromTo("#cnt{k}",{{opacity:0}},{{opacity:1,duration:.001}},{t});')
        if k < 11: A(f'tl.to("#cnt{k}",{{opacity:0,duration:.001}},{t + 0.125});')

    # --- colagem + logo ---
    for c in clips:
        if c[5] != "collage": continue
        k = int(c[0][2:]); x, y, w, h = g["collage"][k]
        rot = [-5, 3, 6, 4, -3, -6, 7, -7][k]
        el.append(f'<div id="w_{c[0]}" class="w card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:0">{vid(c[0], c[3], c[4])}</div>')
        A(f'tl.fromTo("#w_{c[0]}",{{scale:.3,rotation:{rot*3},opacity:0}},{{scale:1,rotation:{rot},opacity:.92,duration:.42,ease:"back.out(1.6)"}},{c[3]});')
        A(f'tl.to("#w_{c[0]}",{{scale:1.5,opacity:0,filter:"blur(10px)",duration:.26,ease:"power2.in"}},{n(4)-0.26});')
    lw = 820 if tall else 760
    lh = round(lw * 73.7 / 537.5)
    el.append(f'<div id="logowrap" class="abs" style="left:{(W-lw)//2}px;top:{H//2-lh//2-20}px;width:{lw}px;height:{lh}px;opacity:0">'
              f'<img src="assets/pixel-media-logo-negativo.svg" style="width:100%;height:100%;display:block"></div>')
    el.append(f'<div id="logosub" class="abs small" style="left:0;right:0;top:{H//2+lh//2+30}px;text-align:center;color:var(--gold);opacity:0;font-size:28px">DEMO REEL 2026</div>')
    A(f'tl.fromTo("#pixel",{{x:0,y:0,scale:1}},{{x:{-lw/2-50},y:0,scale:1.3,duration:.3,ease:"power4.out"}},{n(0)});')
    A(f'tl.to("#pixel",{{opacity:0,duration:.2}},{n(4)-0.26});')
    A(f'tl.fromTo("#logowrap",{{opacity:0,clipPath:"inset(0 100% 0 0)",filter:"blur(8px)"}},{{opacity:1,clipPath:"inset(0 0% 0 0)",filter:"blur(0px)",duration:.38,ease:"power3.out"}},{n(0)});')
    A(f'tl.fromTo("#logosub",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3,ease:"power2.out"}},{n(0)+0.25});')
    A(f'tl.to(["#logowrap","#logosub"],{{scale:1.6,opacity:0,filter:"blur(12px)",duration:.26,ease:"power2.in"}},{n(4)-0.26});')

    # --- herói em tela cheia ---
    for c in clips:
        if c[5] not in ("hero", "fast"): continue
        el.append(f'<div id="w_{c[0]}" class="w" style="left:0;top:0;width:{W}px;height:{H}px">{vid(c[0], c[3], c[4])}</div>')
        if c[5] == "hero":
            first = c[0] == "he0"
            A(f'tl.fromTo("#w_{c[0]}",{{scale:{1.25 if first else 1.0}}},{{scale:1.07,duration:{c[4]},ease:"{"power3.out" if first else "none"}"}},{c[3]});')
        else:
            A(f'tl.fromTo("#w_{c[0]}",{{scale:1.12}},{{scale:1.02,duration:{c[4]},ease:"power2.out"}},{c[3]});')
    el.append(f'<div id="scrim" class="scrim"></div>')
    A(f'tl.fromTo("#scrim",{{opacity:0}},{{opacity:1,duration:.2}},{n(4)});')
    A(f'tl.to("#scrim",{{opacity:0,duration:.01}},{n(12)});')
    for c in clips:
        if c[5] != "hero": continue
        cat, cli = TAG[c[1]]
        el.append(f'<div id="l_{c[0]}" class="abs lbl" style="bottom:{g["label_bottom"]}px"><div class="cat"><span class="px"></span>{cat}</div><div class="cli">{cli}</div></div>')
        A(f'tl.fromTo("#l_{c[0]}",{{opacity:0,y:26}},{{opacity:1,y:0,duration:.22,ease:"power3.out"}},{c[3]});')
        A(f'tl.to("#l_{c[0]}",{{opacity:0,duration:.001}},{round(c[3]+c[4]-0.001,3)});')

    # --- filmes ---
    el.append(f'<div id="h_film" class="abs head" style="top:{max(40, g["film"][0][1]//2-26)}px"><span class="px"></span>FILMES PUBLICITÁRIOS</div>')
    A(f'tl.fromTo("#h_film",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{n(12)+0.1});')
    A(f'tl.to("#h_film",{{opacity:0,duration:.2}},{n(20)-0.25});')
    for r, (x, y, w, h) in enumerate(g["film"]):
        inner = "".join(vid(c[0], c[3], c[4]) for c in clips if c[5] == "film" and int(c[0][3]) == r)
        el.append(f'<div id="fc{r}" class="w card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}<div id="gw{r}" class="gw"></div>'
                  f'<div id="ft{r}" class="abs" style="left:22px;bottom:18px;font-weight:700;font-size:24px;letter-spacing:.06em;text-shadow:0 2px 12px rgba(0,0,0,.7)"></div></div>')
        side = -1 if r % 2 == 0 else 1
        A(f'tl.fromTo("#fc{r}",{{x:{side*W}}},{{x:0,duration:.42,ease:"power4.out"}},{n(12)+r*0.09});')
        A(f'tl.fromTo("#gw{r}",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.17,ease:"power2.in"}},{n(16)-0.17+r*0.05});')
        A(f'tl.fromTo("#gw{r}",{{scaleX:1,transformOrigin:"100% 50%"}},{{scaleX:0,duration:.2,ease:"power2.out",immediateRender:false}},{n(16)+r*0.05});')
        A(f'tl.to("#fc{r}",{{x:{-side*W},duration:.3,ease:"power3.in"}},{n(20)-0.3+r*0.04});')
        # o nome do cliente no canto de cada filme
        for s in range(2):
            v = [c for c in clips if c[0] == f"fi{s}{r}"][0][1]
            el.append(f'<div id="fn{s}{r}" class="abs" style="left:{x+24}px;top:{y+h-56}px;font-weight:700;font-size:26px;letter-spacing:.04em;opacity:0;text-shadow:0 2px 14px rgba(0,0,0,.8)">'
                      f'<span class="px"></span>{TAG[v][1]}</div>')
            t0 = n(12 + 4 * s) + (0.35 if s == 0 else 0.15)
            A(f'tl.fromTo("#fn{s}{r}",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.25}},{t0+r*0.06});')
            A(f'tl.to("#fn{s}{r}",{{opacity:0,duration:.1}},{n(16 + 4 * s)-0.2});')

    # --- conteúdo (trípticos) ---
    ty = g["tri"][0][1]
    el.append(f'<div id="h_tri" class="abs head" style="top:{ty-(110 if tall else 80)}px"><span class="px"></span>REELS &amp; CONTEÚDO</div>')
    A(f'tl.fromTo("#h_tri",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{n(20)+0.1});')
    A(f'tl.to("#h_tri",{{opacity:0,duration:.2}},{n(28)-0.2});')
    for r, (x, y, w, h) in enumerate(g["tri"]):
        inner = ""
        for s in range(4):
            c = [c for c in clips if c[0] == f"tr{s}{r}"][0]
            inner += f'<div id="w_{c[0]}" class="w" style="left:0;top:0;width:{w}px;height:{h}px">{vid(c[0], c[3], c[4])}</div>'
            if s == 0: continue
            dirn = 1 if (r + s) % 2 else -1
            A(f'tl.fromTo("#w_{c[0]}",{{yPercent:{dirn*100}}},{{yPercent:0,duration:.34,ease:"power4.out"}},{c[3]+r*0.05});')
        el.append(f'<div id="col{r}" class="col" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}</div>')
        A(f'tl.fromTo("#col{r}",{{y:{H},rotation:{(r-1)*4}}},{{y:0,rotation:0,duration:.45,ease:"power4.out"}},{n(20)+r*0.07});')
        A(f'tl.to("#col{r}",{{y:{-H},duration:.3,ease:"power3.in"}},{n(28)-0.3+r*0.04});')
    # clientes de cada leva, embaixo do tríptico
    for s in range(4):
        names = " · ".join(dict.fromkeys(TAG[[c for c in clips if c[0] == f"tr{s}{r}"][0][1]][1] for r in range(3)))
        el.append(f'<div id="tn{s}" class="abs small" style="left:0;right:0;top:{ty+g["tri"][0][3]+40}px;text-align:center;color:var(--gold-l);opacity:0;letter-spacing:.08em;font-size:26px">{names}</div>')
        A(f'tl.fromTo("#tn{s}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.2}},{n(20+2*s)+0.1});')
        A(f'tl.to("#tn{s}",{{opacity:0,duration:.08}},{n(22+2*s)-0.08});')

    # --- clarão na entrada da aceleração ---
    el.append('<div id="flash" class="flash"></div>')
    A(f'tl.fromTo("#flash",{{opacity:.9}},{{opacity:0,duration:.16,ease:"power1.out",immediateRender:false}},{n(28)});')

    # --- marcas de canto nas seções em tela cheia ---
    m = 48
    brs = [("left", "top", "border-left-width:3px;border-top-width:3px"), ("right", "top", "border-right-width:3px;border-top-width:3px"),
           ("left", "bottom", "border-left-width:3px;border-bottom-width:3px"), ("right", "bottom", "border-right-width:3px;border-bottom-width:3px")]
    el.append('<div id="frame" class="abs" style="inset:0;opacity:0">'
              + "".join(f'<div class="br" style="{a}:{m}px;{b}:{m}px;{s}"></div>' for a, b, s in brs)
              + f'<div class="abs small" style="left:{m+66}px;top:{m+8}px">PIXEL MEDIA</div>'
              + f'<div class="abs small" style="right:{m+66}px;top:{m+8}px;color:var(--gold)">DEMO REEL 2026</div></div>')
    for a, b in ((n(4), n(12)), (n(28), n(36))):
        A(f'tl.fromTo("#frame",{{opacity:0}},{{opacity:1,duration:.15}},{a});')
        A(f'tl.to("#frame",{{opacity:0,duration:.001}},{b});')

    # --- final ---
    ew = 760 if tall else 700
    eh = round(ew * 73.7 / 537.5)
    el.append(f'<div id="endpx" class="abs" style="left:{W/2-30}px;top:{H/2-eh-90}px;width:60px;height:60px;border-radius:11px;background:var(--gold);opacity:0"></div>')
    el.append(f'<div id="endlogo" class="abs" style="left:{(W-ew)//2}px;top:{H//2-eh//2}px;width:{ew}px;height:{eh}px;opacity:0">'
              f'<img src="assets/pixel-media-logo-negativo.svg" style="width:100%;height:100%;display:block"></div>')
    el.append(f'<div id="endtag" class="abs" style="left:0;right:0;top:{H//2+eh//2+56}px;text-align:center;font-weight:700;font-size:46px;letter-spacing:-.01em;opacity:0">Vamos criar o próximo?</div>')
    el.append(f'<div id="endsub" class="abs small" style="left:0;right:0;top:{H//2+eh//2+136}px;text-align:center;color:var(--gold);opacity:0">DEMO REEL 2026 · MACAPÁ</div>')
    e = n(36)
    A(f'tl.fromTo("#endpx",{{opacity:0,scale:6,rotation:45}},{{opacity:1,scale:1,rotation:0,duration:.45,ease:"expo.out"}},{e});')
    A(f'tl.fromTo("#endlogo",{{opacity:0,clipPath:"inset(0 100% 0 0)",filter:"blur(10px)"}},{{opacity:1,clipPath:"inset(0 0% 0 0)",filter:"blur(0px)",duration:.5,ease:"power3.out"}},{e+0.15});')
    A(f'tl.fromTo("#endtag",{{opacity:0,y:24}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{e+0.55});')
    A(f'tl.fromTo("#endsub",{{opacity:0}},{{opacity:1,duration:.4}},{e+0.8});')
    A(f'tl.fromTo("#endlogo",{{scale:1}},{{scale:1.04,duration:{DUR-e-0.7},ease:"none"}},{e+0.65});')
    A(f'tl.to(["#endpx","#endlogo","#endtag","#endsub"],{{opacity:0,duration:.5}},{DUR-0.55});')

    # só o primeiro fromTo de cada alvo aplica o estado inicial; os outros esperam a vez (lint: stable baseline)
    seen = set()
    for i, j in enumerate(js):
        if j.startswith('tl.fromTo("'):
            sel = j.split('"')[1]
            if sel in seen and "immediateRender" not in j:
                k = j.rfind("}")
                js[i] = j[:k] + ",immediateRender:false" + j[k:]
            seen.add(sel)

    doc = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<!-- Demo reel Pixel Media 2026 ({fmt}). Gerado por reel.py: edite lá, não aqui. -->
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}
#root{{width:{W}px;height:{H}px}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
<audio id="mix" data-start="0" data-duration="{DUR}" data-volume="1" src="assets/mix.wav"></audio>
<div class="bg"></div>
{chr(10).join(el)}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + j for j in js).strip()}
  tl.set({{}}, {{}}, {DUR});
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    out = os.path.join(BUILD, "index.html")      # um único arquivo de entrada por vez (lint)
    open(out, "w", encoding="utf-8").write(doc)
    print("html:", fmt, out)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prep": prep()
    elif cmd == "audio": audio()
    elif cmd == "html": html(sys.argv[2] if len(sys.argv) > 2 else "916")
    else: print(__doc__)

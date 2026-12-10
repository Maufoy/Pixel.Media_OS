"""Renderiza as cinco peças verticais da Casa Abeto com Pillow e FFmpeg."""

import subprocess
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "materiais-loja"
OUTPUT = ROOT / "videos-casa-abeto"
WIDTH, HEIGHT, FPS = 1080, 1920, 30
PHOTO_BOX = (952, 1056)
PHOTO_POS = (64, 466)
CREAM = "#F6E9D9"
PAPER = "#FBF1E4"
WINE = "#692C3B"
INK = "#33251F"
AMBER = "#B3743B"
LINE = "#D8BFAA"
FONTS = Path("C:/Windows/Fonts")

CLIPS = (
    ("01-abertura-de-natal", 6, (
        ("colecao-natal", "Natal na Casa Abeto", "Presentes e decoração de Natal", "", ""),
    )),
    ("02-guia-de-presentes", 7.5, (
        ("vela-ambar", "Guia de presentes", "Vela Âmbar", "Vidro âmbar", ""),
        ("caneca-canelada", "Guia de presentes", "Caneca Canelada", "Cerâmica", ""),
        ("enfeite-estrela", "Guia de presentes", "Estrela de Tecido", "Enfeite de Natal", ""),
    )),
    ("03-kit-em-destaque", 6, (
        ("kit-aconchego", "Kit Aconchego", "Vela âmbar + caneca de cerâmica", "Em caixa kraft, pronto para presentear.", "Encomende pelo WhatsApp"),
    )),
    ("04-oferta-da-loja", 6, (
        ("kit-aconchego", "Kit Aconchego", "R$ 89,90", "Vela, caneca e embalagem para presente", "Encomende pelo WhatsApp"),
    )),
    ("05-ultima-chamada", 6, (
        ("kit-aconchego", "Última chamada", "Encomendas até 21/12", "Retirada na loja em 23/12", "Encomende pelo WhatsApp"),
    )),
)


@lru_cache(maxsize=None)
def font(filename, size):
    return ImageFont.truetype(str(FONTS / filename), size)


@lru_cache(maxsize=None)
def label(value, filename, maximum, color, max_width=952):
    size = maximum
    while True:
        face = font(filename, size)
        left, top, right, bottom = face.getbbox(value)
        if right - left <= max_width:
            break
        size -= 1
    canvas = Image.new("RGBA", (right - left + 4, bottom - top + 4))
    ImageDraw.Draw(canvas).text((2 - left, 2 - top), value, font=face, fill=color)
    return canvas


@lru_cache(maxsize=None)
def photo(name):
    with Image.open(ASSETS / "fotos" / f"{name}.png") as source:
        return ImageOps.fit(source.convert("RGB"), (1016, 1128), Image.Resampling.LANCZOS,
                            centering=(0.5, 0.51))


def ease(value):
    value = min(max(value, 0), 1)
    return value * value * (3 - 2 * value)


def put(canvas, element, position, opacity=1):
    mask = element.getchannel("A")
    if opacity < 1:
        mask = mask.point([round(index * opacity) for index in range(256)])
    canvas.paste(element, position, mask)


def make_base():
    base = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(base)
    draw.rectangle((0, 0, WIDTH, 23), fill=WINE)
    draw.line((64, 220, 1016, 220), fill=LINE, width=2)
    draw.polygon([(1006, 128), (1017, 142), (1006, 156), (995, 142)], fill=AMBER)
    with Image.open(ASSETS / "casa-abeto-logo.png") as source:
        logo = source.convert("RGBA")
        logo.thumbnail((355, 100), Image.Resampling.LANCZOS)
    put(base, logo, (64, 104))
    return base


def make_frame(base, clip_index, scene, scene_index, count, time, shot_duration):
    name, title, headline, detail, call = scene
    frame = base.copy()
    draw = ImageDraw.Draw(frame)
    draw.rectangle((64, 270, 114, 275), fill=AMBER)
    put(frame, label(title, "georgia.ttf", 97, WINE), (62, 309))

    # O kit começa com o mesmo recorte nos três filmes que reaproveitam a foto.
    motion = ease(time / shot_duration)
    source = photo(name)
    left = round(18 + 14 * motion)
    top = round(29 + 7 * motion)
    crop = source.crop((left, top, left + PHOTO_BOX[0], top + PHOTO_BOX[1]))
    frame.paste(crop, PHOTO_POS)

    if clip_index == 3:
        progress = ease((time - 0.2) / 0.42)
        y = 1549 + round(18 * (1 - progress))
        price = label(headline, "georgiab.ttf", 79, CREAM)
        draw.rounded_rectangle((64, y, 110 + price.width, y + 112), radius=14, fill=WINE)
        put(frame, price, (87, y + (112 - price.height) // 2), progress)
        put(frame, label(detail, "arial.ttf", 33, INK), (64, 1680))
    else:
        progress = ease((time - 0.08) / 0.38)
        y = 1549 + round(18 * (1 - progress))
        size = 68 if clip_index == 4 else 56
        put(frame, label(headline, "georgia.ttf", size, WINE), (62, y), progress)
        if detail:
            put(frame, label(detail, "arial.ttf", 36, INK), (64, 1636), progress)

    if call:
        draw.line((64, 1744, 1016, 1744), fill=LINE, width=2)
        put(frame, label(call, "arialbd.ttf", 37, WINE), (63, 1775))
    if count > 1:
        for index in range(count):
            start = 64 + index * 52
            color = WINE if index == scene_index else LINE
            draw.rounded_rectangle((start, 1732, start + 41, 1738), radius=3, fill=color)
    return frame


def render():
    base = make_base()
    OUTPUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as temp:
        for clip_index, (name, duration, scenes) in enumerate(CLIPS):
            target = Path(temp) / f"{name}.mp4"
            command = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
                "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}",
                "-framerate", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-vf", "scale=out_color_matrix=bt709", "-movflags", "+faststart", str(target),
            ]
            shot_duration = duration / len(scenes)
            shot_frames = round(shot_duration * FPS)
            with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
                for index, scene in enumerate(scenes):
                    for number in range(shot_frames):
                        frame = make_frame(base, clip_index, scene, index, len(scenes),
                                           number / FPS, shot_duration)
                        encoder.stdin.write(frame.tobytes())
                encoder.stdin.close()
                if encoder.wait():
                    raise RuntimeError(f"Falha ao exportar {name}")
            target.replace(OUTPUT / target.name)
            print(f"{name}.mp4 | {duration:g}s", flush=True)


if __name__ == "__main__":
    render()

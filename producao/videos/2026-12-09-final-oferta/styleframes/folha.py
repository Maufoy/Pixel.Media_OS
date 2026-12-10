# Junta os 8 frames numa folha 4x2 com legenda de tempo. Uso: python folha.py [-safe]
import sys, os
from PIL import Image, ImageDraw, ImageFont
d = os.path.dirname(os.path.abspath(__file__))
suf = sys.argv[1] if len(sys.argv) > 1 else ""
caps = ["1 · 0,0s gancho", "2 · 4,0s dor", "3 · 8,5s você manda", "4 · 12,5s a gente monta",
        "5 · 16,0s portfólio", "6 · 19,5s IA + humanos", "7 · 25,0s oferta", "8 · 31,5s CTA"]
W, H, CAP = 405, 720, 56
sheet = Image.new("RGB", (4 * W + 5 * 20, 2 * (H + CAP) + 3 * 20), "#1c1b1a")
try: font = ImageFont.truetype("arialbd.ttf", 26)
except OSError: font = ImageFont.load_default()
dr = ImageDraw.Draw(sheet)
for i in range(8):
    im = Image.open(os.path.join(d, "frames", f"frame-{i+1}{suf}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    x, y = 20 + (i % 4) * (W + 20), 20 + (i // 4) * (H + CAP + 20)
    sheet.paste(im, (x, y)); dr.text((x, y + H + 12), caps[i], fill="#E4C98C", font=font)
out = os.path.join(d, f"styleframes-vsl{suf}.png"); sheet.save(out); print(out)

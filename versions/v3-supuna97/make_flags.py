"""
Draws waving Brazil and Japan flags as looping GIFs (assets/flag-br.gif, assets/flag-jp.gif).
    pip install pillow numpy
    python make_flags.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent / "assets"
W, H = 300, 210          # flag size (Brazil is 10:7)
PAD = 22                 # room for the wave to move
FRAMES, MS = 24, 60
SS = 3                   # supersampling for smooth edges


def brazil():
    w, h = W * SS, H * SS
    img = Image.new("RGB", (w, h), "#009C3B")
    d = ImageDraw.Draw(img)
    mx, my = w * 0.085, h * 0.12
    d.polygon([(w / 2, my), (w - mx, h / 2), (w / 2, h - my), (mx, h / 2)], fill="#FFDF00")
    r = h * 0.25
    cx, cy = w / 2, h / 2
    disc = Image.new("L", (w, h), 0)
    ImageDraw.Draw(disc).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    blue = Image.new("RGB", (w, h), "#002776")
    # white band: a big circle arc crossing the disc
    band = Image.new("L", (w, h), 0)
    bd = ImageDraw.Draw(band)
    R = r * 2.1
    bx, by = cx - r * 0.4, cy + R * 0.92
    bd.ellipse([bx - R, by - R, bx + R, by + R], outline=255, width=int(r * 0.17))
    disc_img = blue.copy()
    disc_img.paste("#FFFFFF", mask=band)
    # stars
    rng = np.random.default_rng(7)
    sd = ImageDraw.Draw(disc_img)
    for _ in range(27):
        a, rr = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0.05, 0.85))
        sx, sy = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9 + r * 0.15
        s = rng.uniform(1.5, 3.4) * SS
        sd.ellipse([sx - s, sy - s, sx + s, sy + s], fill="white")
    img.paste(disc_img, mask=disc)
    return img.resize((W, H), Image.LANCZOS)


def japan():
    w, h = W * SS, H * SS
    img = Image.new("RGB", (w, h), "#FFFFFF")
    r = h * 0.3
    ImageDraw.Draw(img).ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill="#BC002D")
    img = img.resize((W, H), Image.LANCZOS)
    # thin border so the white flag doesn't vanish on light backgrounds
    ImageDraw.Draw(img).rectangle([0, 0, W - 1, H - 1], outline="#d0d7de")
    return img


def wave(flag, name):
    src = np.asarray(flag).astype(np.float32)
    frames = []
    xs = np.arange(W)
    for f in range(FRAMES):
        ph = 2 * math.pi * f / FRAMES
        amp = 4 + 10 * (xs / W)                       # pole side moves less
        dy = amp * np.sin(xs / W * 2.4 * math.pi - ph)
        slope = np.cos(xs / W * 2.4 * math.pi - ph)   # light & shade from the fold
        shade = 1 + 0.16 * slope * (xs / W + 0.3)
        canvas = np.zeros((H + 2 * PAD, W, 4), np.float32)
        for x in xs:
            col = np.clip(src[:, x, :] * shade[x], 0, 255)
            y0 = PAD + dy[x]
            yi = int(math.floor(y0))
            fr = y0 - yi
            canvas[yi:yi + H, x, :3] += col * (1 - fr)
            canvas[yi + 1:yi + 1 + H, x, :3] += col * fr
            canvas[yi:yi + H, x, 3] += 255 * (1 - fr)
            canvas[yi + 1:yi + 1 + H, x, 3] += 255 * fr
        a = np.clip(canvas[..., 3:4], 1e-3, None)
        rgb = np.where(a > 1e-2, canvas[..., :3] / (a / 255), 0)
        im = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), np.clip(a, 0, 255)], -1).astype(np.uint8), "RGBA")
        frames.append(im)
    # GIF has 1-bit transparency: keep pixels that are mostly opaque
    pal = []
    for im in frames:
        alpha = im.getchannel("A").point(lambda v: 255 if v > 110 else 0)
        p = im.convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        p.paste(255, mask=Image.eval(alpha, lambda v: 255 - v))
        p.info["transparency"] = 255
        pal.append(p)
    OUT.mkdir(exist_ok=True)
    pal[0].save(OUT / name, save_all=True, append_images=pal[1:], duration=MS, loop=0,
                transparency=255, disposal=2, optimize=False)
    print("wrote", OUT / name, f"{(OUT / name).stat().st_size // 1024} KB")


if __name__ == "__main__":
    wave(brazil(), "flag-br.gif")
    wave(japan(), "flag-jp.gif")

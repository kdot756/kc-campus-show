"""Draws Roblox-style face decals (transparent PNGs) for the KC Campus Show rigs.

  <voice-lab python> make_faces.py      -> tex/faces/eyes_<style>_<i>.png, tex/faces/mouth_<i>.png

Eyes index: 0 normal, 1 blink, 2 happy, 3 worried, 4 angry, 5 shock, 6 deadpan, 7 look-side
Mouth index: 0 smile, 1 talk small, 2 talk big, 3 laugh/grin, 4 frown, 5 O (shock), 6 wavy (nervous), 7 flat, 8 smirk
Styles: kc (outlined ovals + pupils), mir (classic solid ovals + glint), michael (small ovals), wayne (big friendly
ovals, thick brows), toby (huge sparkly eyes). Drawn 4x and downscaled for clean edges.
"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex", "faces")
os.makedirs(OUT, exist_ok=True)
S = 4
N = 512 * S
K = (12, 10, 10, 255)
W = (255, 255, 255, 255)
T = (220, 70, 90, 255)

STY = {
    "kc": dict(w=58, h=92, sep=118, y=206, outline=False, glint=True, brow=16),  # Kendal: "give me the black eyes"
    "mir": dict(w=56, h=88, sep=112, y=210, outline=False, glint=True, brow=12),
    "michael": dict(w=40, h=60, sep=104, y=212, outline=False, glint=True, brow=11),
    "wayne": dict(w=60, h=80, sep=120, y=212, outline=False, glint=True, brow=24),
    "toby": dict(w=72, h=104, sep=118, y=205, outline=False, glint=True, brow=10, sparkle=True),
    "terry": dict(w=54, h=82, sep=116, y=208, outline=False, glint=True, brow=19),
    "mrm": dict(w=46, h=64, sep=112, y=212, outline=False, glint=True, brow=22),
    "dean": dict(w=40, h=52, sep=108, y=214, outline=False, glint=True, brow=26),
}


def P(*v):
    return [x * S for x in v]


def eyes(style, i):
    st = STY[style]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h, sep, y = st["w"], st["h"], st["sep"], st["y"]
    if i == 5:
        w, h = int(w * 1.25), int(h * 1.2)
    for sx in (-1, 1):
        cx = 256 + sx * sep / 2
        if i == 1:  # blink
            d.line(P(cx - w / 2, y, cx + w / 2, y), fill=K, width=12 * S)
        elif i == 2:  # happy arcs
            d.arc(P(cx - w / 2, y - h / 3, cx + w / 2, y + h / 2), 200, 340, fill=K, width=13 * S)
        elif i == 6:  # deadpan: half-lidded
            d.chord(P(cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), 0, 180, fill=K)
            d.line(P(cx - w / 2 - 6, y, cx + w / 2 + 6, y), fill=K, width=11 * S)
        else:
            box = P(cx - w / 2, y - h / 2, cx + w / 2, y + h / 2)
            px = 14 if i == 7 else 0
            if st.get("outline"):
                d.ellipse(box, fill=W, outline=K, width=11 * S)
                pr = st["pupil"] * (0.6 if i == 5 else 1)
                d.ellipse(P(cx - pr / 2 + px, y - pr / 2 + 10, cx + pr / 2 + px, y + pr / 2 + 10), fill=K)
            else:
                if i == 5:
                    d.ellipse(box, fill=W, outline=K, width=10 * S)
                    pr = w * 0.45
                    d.ellipse(P(cx - pr / 2, y - pr / 2, cx + pr / 2, y + pr / 2), fill=K)
                else:
                    d.ellipse(P(cx - w / 2 + px, y - h / 2, cx + w / 2 + px, y + h / 2), fill=K)
                    if st.get("glint"):
                        g = w * 0.32
                        d.ellipse(P(cx - w * 0.2 + px - g / 2, y - h * 0.22 - g / 2, cx - w * 0.2 + px + g / 2, y - h * 0.22 + g / 2), fill=W)
                    if st.get("sparkle"):
                        g = w * 0.16
                        d.ellipse(P(cx + w * 0.15 - g / 2, y + h * 0.15 - g / 2, cx + w * 0.15 + g / 2, y + h * 0.15 + g / 2), fill=W)
        # brows
        bw, bt = w * 0.9, st["brow"]
        by = y - h / 2 - 26
        if i in (3,):    # worried: inner ends up
            d.line(P(cx - bw / 2, by + 10 * (sx > 0) - 4, cx + bw / 2, by + 10 * (sx < 0) - 4), fill=K, width=bt * S) if False else \
                d.line(P(cx - sx * bw / 2, by - 14, cx + sx * bw / 2, by + 8), fill=K, width=bt * S)
        elif i == 4:     # angry: inner ends down
            d.line(P(cx - sx * bw / 2, by + 16, cx + sx * bw / 2, by - 8), fill=K, width=bt * S)
        elif i == 5:
            d.line(P(cx - bw / 2, by - 22, cx + bw / 2, by - 22), fill=K, width=bt * S)
        elif i == 6:
            d.line(P(cx - bw / 2, by + 12, cx + bw / 2, by + 12), fill=K, width=bt * S)
        else:
            d.arc(P(cx - bw / 2, by - 6, cx + bw / 2, by + 30), 200, 340, fill=K, width=bt * S)
    return im.resize((512, 512), Image.LANCZOS)


def mouth(i):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, y = 256, 365
    if i == 0:      # smile
        d.arc(P(cx - 70, y - 70, cx + 70, y + 30), 25, 155, fill=K, width=13 * S)
    elif i in (1, 2, 3):  # open mouths
        ww, hh = {1: (92, 44), 2: (112, 78), 3: (150, 96)}[i]
        d.chord(P(cx - ww / 2, y - hh * 0.55, cx + ww / 2, y + hh * 0.75), 0, 180, fill=K)
        d.rectangle(P(cx - ww / 2, y - hh * 0.06, cx + ww / 2, y + hh * 0.12), fill=K)
        if i == 3:
            d.rectangle(P(cx - ww / 2 + 10, y - 2, cx + ww / 2 - 10, y + 14), fill=W)  # top teeth
        tw_ = ww * 0.45
        d.ellipse(P(cx - tw_ / 2, y + hh * 0.35, cx + tw_ / 2, y + hh * 0.75), fill=T)
    elif i == 4:    # frown
        d.arc(P(cx - 62, y - 10, cx + 62, y + 70), 205, 335, fill=K, width=13 * S)
    elif i == 5:    # O
        d.ellipse(P(cx - 30, y - 30, cx + 30, y + 46), fill=K)
    elif i == 6:    # wavy nervous
        pts = []
        for k in range(41):
            x = cx - 80 + k * 4
            import math
            pts.append((x * S, (y + 8 + 10 * math.sin(k / 40 * 4 * math.pi)) * S))
        d.line(pts, fill=K, width=11 * S, joint="curve")
    elif i == 7:    # flat
        d.line(P(cx - 55, y + 10, cx + 55, y + 10), fill=K, width=12 * S)
    elif i == 8:    # smirk
        d.line(P(cx - 55, y + 14, cx + 20, y + 14), fill=K, width=12 * S)
        d.arc(P(cx - 10, y - 46, cx + 66, y + 20), 10, 95, fill=K, width=12 * S)
    return im.resize((512, 512), Image.LANCZOS)


for style in STY:
    for i in range(8):
        eyes(style, i).save(os.path.join(OUT, f"eyes_{style}_{i}.png"))
for i in range(9):
    mouth(i).save(os.path.join(OUT, f"mouth_{i}.png"))
# contact sheet for checking
sheet = Image.new("RGBA", (512 * 9, 512 * 6), (190, 140, 105, 255))
for r, style in enumerate(STY):
    for i in range(8):
        sheet.alpha_composite(eyes(style, i), (i * 512, r * 512))
        sheet.alpha_composite(mouth(i), (i * 512, r * 512))
for i in range(9):
    sheet.alpha_composite(mouth(i), (i * 512, 5 * 512))
sheet.convert("RGB").resize((512 * 9 // 4, 512 * 6 // 4)).save(os.path.join(HERE, "renders", "faces_sheet.png"))
print("faces ok")

#!/usr/bin/env python3
"""Linux port of caption-frames.cs (same arguments, same layout/animation), drawn with Pillow.
Mono's libgdiplus on this box draws GraphicsPath.AddString as tiny empty boxes (tofu) for every font,
which is why EP36's caption boxes showed no words. Same args as caption-frames.exe:
<timings.tsv> <png folder or -> <seconds> <fps> <font file> <skip before s> <width> <height> <text px> <box color>"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageColor

POP, FADE_IN, FADE_OUT, SLIDE, LEAD = 0.18, 0.08, 0.12, 0.12, 0.03
clamp = lambda x: 0.0 if x < 0 else (1.0 if x > 1 else x)
def ease_out_back(x): c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_in_out(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

def build(words, fontfile, size, W, H):
    words = [w.upper() for w in words]
    f0 = ImageFont.truetype(fontfile, round(size)); probe = ImageDraw.Draw(Image.new('L', (8, 8)))
    total = size * .38 * (len(words) - 1) + sum(probe.textbbox((0, 0), w, font=f0, anchor='ls')[2] - probe.textbbox((0, 0), w, font=f0, anchor='ls')[0] for w in words)
    fit = min(1.0, (W - 130) / total) if total > 0 else 1.0
    s = size * fit; font = ImageFont.truetype(fontfile, max(1, round(s))); gap = s * .38
    bbs = [probe.textbbox((0, 0), w, font=font, anchor='ls') for w in words]
    x = 0; items = []
    for w, b in zip(words, bbs): items.append([w, x - b[0], b]); x += (b[2] - b[0]) + gap
    left = 0; right = x - gap; top = min(b[1] for b in bbs); bot = max(b[3] for b in bbs)
    ox = W / 2 - (left + right) / 2; oy = H / 2 - (top + bot) / 2
    padX, padY = s * .22, s * .17; boxes = []; draws = []
    for w, dx, b in items:
        gx = ox + dx; draws.append((w, gx, oy))
        boxes.append((gx + b[0] - padX, oy + top - padY, (b[2] - b[0]) + 2 * padX, (bot - top) + 2 * padY))
    return dict(font=font, words=draws, boxes=boxes, pen=s * .15)

def draw(L, k, q, scale, color, W, H, ss=2):
    img = Image.new('RGBA', (W * ss, H * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    b = L['boxes'][k]; a = L['boxes'][k - 1] if k > 0 else b; t = q
    r = [a[i] + (b[i] - a[i]) * t for i in range(4)]
    S = lambda v: v * ss; rad = r[3] * .24
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([S(r[0] + 4), S(r[1] + 7), S(r[0] + 4 + r[2]), S(r[1] + 7 + r[3])], S(rad), fill=(0, 0, 0, 95))
    img = Image.alpha_composite(img, sh); d = ImageDraw.Draw(img)
    d.rounded_rectangle([S(r[0]), S(r[1]), S(r[0] + r[2]), S(r[1] + r[3])], S(rad), fill=color)
    font = L['font'].font_variant(size=max(1, round(L['font'].size * ss))); sw = max(1, round(L['pen'] * ss / 2))
    shl = Image.new('RGBA', img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(shl)
    for w, x, y in L['words']: sd.text((S(x + 3), S(y + 6)), w, font=font, anchor='ls', fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, shl); d = ImageDraw.Draw(img)
    for w, x, y in L['words']: d.text((S(x), S(y)), w, font=font, anchor='ls', fill='white', stroke_width=sw, stroke_fill='black')
    img = img.resize((W, H), Image.Resampling.LANCZOS)
    if abs(scale - 1) > 1e-4:
        nw, nh = max(1, round(W * scale)), max(1, round(H * scale)); sm = img.resize((nw, nh), Image.Resampling.BICUBIC)
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(sm, (round((W - nw) / 2), round((H - nh) / 2))); img = out
    return img

def main(a):
    if len(a) < 10: sys.stderr.write(__doc__ + '\n'); return 1
    gS, gE, words, wS = [], [], [], []
    for line in open(a[0], encoding='utf-8-sig').read().splitlines():
        p = line.split('\t')
        if p[0] == 'G': gS.append(float(p[1])); gE.append(float(p[2])); words.append([]); wS.append([])
        elif p[0] == 'W': wS[-1].append(float(p[1])); words[-1].append(p[2])
    raw = a[1] == '-'; duration, fps, skip = float(a[2]), float(a[3]), float(a[5])
    W, H, size = int(a[6]), int(a[7]), float(a[8]); color = ImageColor.getrgb(a[9]) + (255,)
    layouts = [build(w, a[4], size, W, H) for w in words]; nG = len(gS)
    if not raw: os.makedirs(a[1], exist_ok=True)
    out = sys.stdout.buffer if raw else None; buf = bytes(W * H * 4)
    frames = math.ceil(duration * fps - 1e-9); drawn = 0; gi = 0; prev = None; prevfile = None
    try:
        for f in range(frames):
            t = f / fps
            while gi + 1 < nG and gS[gi + 1] <= t: gi += 1
            vg = gi if (nG and gS[gi] <= t < gE[gi] and gS[gi] >= skip - 1e-6) else -1
            key = 'blank'; scale = alpha = q = 1.0; k = 0
            if vg >= 0:
                since = t - gS[vg]; scale = .72 + .28 * ease_out_back(clamp(since / POP)); alpha = clamp(since / FADE_IN)
                if not (vg + 1 < nG and gS[vg + 1] - gE[vg] < .05): alpha *= clamp((gE[vg] - t) / FADE_OUT)
                for i, ws in enumerate(wS[vg]):
                    if ws - LEAD <= t: k = i
                q = 1.0 if k == 0 else ease_in_out(clamp((t - (wS[vg][k] - LEAD)) / SLIDE))
                key = (vg, k, round(q * 200), round(scale * 500), round(alpha * 100))
            if key != prev:
                if vg >= 0:
                    im = draw(layouts[vg], k, q, scale, color, W, H)
                    if alpha < .999: im.putalpha(im.getchannel('A').point(lambda v: (v * round(alpha * 256)) >> 8))
                    buf = im.tobytes('raw', 'BGRA')
                else: buf = bytes(W * H * 4)
                drawn += 1
            if raw: out.write(buf)
            else:
                fn = os.path.join(a[1], f'{f:05d}.png')
                if key == prev and prevfile: 
                    try: os.link(prevfile, fn)
                    except OSError: import shutil; shutil.copyfile(prevfile, fn)
                else: Image.frombytes('RGBA', (W, H), buf, 'raw', 'BGRA').save(fn)
                prevfile = fn
            prev = key
    except BrokenPipeError: pass
    try:
        if raw: out.flush()
    except BrokenPipeError: pass
    sys.stderr.write(f'{frames} caption frames ({drawn} drawn), font {ImageFont.truetype(a[4], 10).getname()[0]}\n'); return 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

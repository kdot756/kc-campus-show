"""Season recap transition cards (2.2 s, 1080x1920, 30 fps) + the 'SEASON N' logo overlay for the intro's last beat.

Kendal 2026-12-19: redo Grok's transition screens in the current show style (caption fonts of EP43-45, gold pill, word pops).
Usage: py production/season-cards.py            -> Compilations/Season N/cards/card_NN.mp4 (+ logo_overlay/ PNGs)
"""
import json, math, re, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]; SHOW = ROOT.parent; COMP = SHOW / 'Compilations'
FONTS = ROOT / 'kit/fonts'; W, H, FPS, N = 1080, 1920, 30, 66
PILL = ImageFont.truetype(str(FONTS / 'Bungee-Regular.ttf'), 96)
TITLE = ImageFont.truetype(str(FONTS / 'ArchivoBlack-Regular.ttf'), 96)
BADGE = ImageFont.truetype(str(FONTS / 'Bungee-Regular.ttf'), 44)
LOGO = ImageFont.truetype(str(FONTS / 'Bungee-Regular.ttf'), 150)
GOLD, PINK, INK = (255, 183, 3), (230, 32, 200), (14, 14, 22)
SEASON_TINT = {1: (58, 134, 255), 2: (18, 196, 139), 3: (230, 32, 200)}
SR = 48000


def clean(name):
    t = re.sub(r'^\d+ - ', '', name); t = re.sub(r'\s*\[[^\]]*\]$', '', t); t = re.sub(r'#\S+', '', t)
    t = ''.join(ch for ch in t if ord(ch) < 0x2000).replace('＂', '"').strip()
    return re.sub(r'\s+', ' ', t)


def ease_back(u, s=1.7): u = min(1., max(0., u)); u -= 1; return u * u * ((s + 1) * u + s) + 1
def ease_out(u): u = min(1., max(0., u)); return 1 - (1 - u) ** 3
def ease_in(u): u = min(1., max(0., u)); return u ** 3


def wrap(words, font, width):
    lines, cur = [], []
    for w in words:
        t = ' '.join(cur + [w])
        if cur and font.getlength(t) > width: lines.append(cur); cur = [w]
        else: cur.append(w)
    return lines + ([cur] if cur else [])


def stroke_text(img, xy, text, font, fill, stroke, sw, scale=1.):
    if scale <= .01: return
    tw = int(font.getlength(text) + 2 * sw + 8); th = int(font.size * 1.45 + 2 * sw)
    t = Image.new('RGBA', (tw, th)); d = ImageDraw.Draw(t)
    d.text((sw + 4, sw), text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke)
    if abs(scale - 1) > .01: t = t.resize((max(1, int(tw * scale)), max(1, int(th * scale))), Image.LANCZOS)
    img.alpha_composite(t, (int(xy[0] - t.width / 2), int(xy[1] - t.height / 2)))


def pill(img, cx, cy, text, scale, color=GOLD):
    if scale <= .01: return
    tw = PILL.getlength(text); pw, ph = int(tw + 110), 150
    p = Image.new('RGBA', (pw + 24, ph + 24)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((12, 20, pw + 12, ph + 20), 40, fill=(0, 0, 0, 150))                       # drop shadow
    d.rounded_rectangle((12, 12, pw + 12, ph + 12), 40, fill=color + (255,), outline=INK + (255,), width=9)
    d.text((12 + pw / 2, 12 + ph / 2 + 4), text, font=PILL, fill=INK, anchor='mm')
    p = p.resize((max(1, int(p.width * scale)), max(1, int(p.height * scale))), Image.LANCZOS)
    img.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2)))


def background(src, t, tint):
    cap = Path(tempfile.gettempdir()) / 'kc_card_bg.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', str(src), '-frames:v', '1', str(cap)], check=True)
    bg = Image.open(cap).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18))
    bg = Image.blend(bg, Image.new('RGB', (W, H), tint), .38)
    shade = Image.linear_gradient('L').resize((W, H)); bg = Image.composite(bg, Image.new('RGB', (W, H), (8, 8, 20)), shade.point(lambda v: 255 - v * .55))
    return bg


def burst(img, f, tint):
    """comic speed rays behind the title, slowly turning"""
    d = ImageDraw.Draw(img); cx, cy = W / 2, H * .44; a0 = f * .012
    for k in range(18):
        a = a0 + k * math.tau / 18; b = a + math.tau / 36
        d.polygon([(cx, cy), (cx + 1800 * math.cos(a), cy + 1800 * math.sin(a)), (cx + 1800 * math.cos(b), cy + 1800 * math.sin(b))], fill=tint + (34,))


def card_frames(out_dir, ep, title, season, src):
    tint = SEASON_TINT[season]; bg = background(src, 1.0, tint)
    words = title.upper().split(); lines = wrap(words, TITLE, 960)
    lh = 120; y0 = H * .52 - (len(lines) - 1) * lh / 2; slots = []
    for i, ln in enumerate(lines):
        full = ' '.join(ln); x = W / 2 - TITLE.getlength(full) / 2
        for w in ln:
            wl = TITLE.getlength(w); slots.append((w, x + wl / 2, y0 + i * lh)); x += wl + TITLE.getlength(' ')
    pops = [10 + 3 * k for k in range(len(slots))]
    for f in range(N):
        zoom = 1.12 - .12 * ease_out(f / 10); b = bg.resize((int(W * zoom), int(H * zoom)), Image.BILINEAR)
        frame = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H)).convert('RGBA')
        layer = Image.new('RGBA', (W, H)); burst(layer, f, (255, 255, 255))
        shake = (6 * math.sin(f * 2.7) * max(0, 1 - (f - 6) / 6), 4 * math.cos(f * 3.1) * max(0, 1 - (f - 6) / 6)) if 6 <= f < 12 else (0, 0)
        pill(layer, W / 2 + shake[0], H * .2 + shake[1], f'EPISODE {ep}', ease_back((f - 2) / 8))
        for (w, x, y), p0 in zip(slots, pops):
            u = (f - p0) / 5
            if u > 0: stroke_text(layer, (x + shake[0], y + shake[1]), w, TITLE, (255, 255, 255), INK, 11, 1.35 - .35 * ease_out(u) if u < 1 else 1.)
        bu = ease_back((f - 8) / 9, 1.2)
        if bu > 0: stroke_text(layer, (W / 2, H * .82 + 160 * (1 - bu)), f'KC CAMPUS SHOW  •  SEASON {season}', BADGE, GOLD, INK, 7)
        out = Image.alpha_composite(frame, layer)
        if f < 4: out = Image.blend(out, Image.new('RGBA', (W, H), (255, 255, 255, 255)), .7 * (1 - f / 4))     # whip-in flash
        if f >= N - 7:                                                                                         # whip-out to the episode
            u = ease_in((f - (N - 7)) / 6); sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.alpha_composite(out, (int(-W * 1.1 * u), 0))
            out = sh.filter(ImageFilter.BoxBlur(int(28 * u))) if u > .05 else sh
        out.convert('RGB').save(out_dir / f'f{f:03d}.png')
    return pops


def logo_frames(out_dir, season, n=45):
    """transparent 'KC CAMPUS SHOW / SEASON N' slam over the intro's last beat"""
    tint = SEASON_TINT[season]
    for f in range(n):
        img = Image.new('RGBA', (W, H)); s = ease_back(f / 8)
        stroke_text(img, (W / 2, H * .17), 'KC CAMPUS SHOW', BADGE.font_variant(size=70), (255, 255, 255), INK, 9, ease_back((f - 3) / 8))
        if s > .01:
            stroke_text(img, (W / 2, H * .25), f'SEASON {season}', LOGO, GOLD, INK, 14, s)
        img.save(out_dir / f'o{f:03d}.png')


def sfx(path, pops, n=N):
    rnd = np.random.default_rng(7); t = np.arange(int(n / FPS * SR)) / SR; out = np.zeros_like(t)
    def whoosh(t0, dur, up=True, g=.5):
        k = (t >= t0) & (t < t0 + dur); u = (t[k] - t0) / dur; noise = rnd.standard_normal(k.sum())
        env = np.sin(np.pi * u) ** 2; f = 600 + 3800 * (u if up else 1 - u)
        out[k] += g * env * np.convolve(noise, np.ones(6) / 6, 'same') * (f / 4400)
    def pop(t0, g=.35, f0=900):
        k = (t >= t0) & (t < t0 + .07); u = t[k] - t0; out[k] += g * np.sin(2 * np.pi * f0 * u * (1 - 3 * u)) * np.exp(-u * 60)
    def boom(t0, g=.6):
        k = (t >= t0) & (t < t0 + .35); u = t[k] - t0; out[k] += g * np.sin(2 * np.pi * (90 - 120 * u) * u) * np.exp(-u * 11)
    whoosh(0, .3, True, .55); boom(4 / FPS); pop(4 / FPS, .3, 600)
    for p in pops: pop(p / FPS, .22, 1100)
    whoosh((n - 8) / FPS, .27, False, .6)
    out = np.clip(out / max(1e-6, np.abs(out).max()) * .7, -1, 1)
    with wave.open(str(path), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); s = (out * 32767).astype(np.int16); w.writeframes(np.repeat(s, 2).tobytes())


def main(seasons=(1, 2, 3)):
    for s in seasons:
        src_dir = COMP / f'Season {s}/source'; out = COMP / f'Season {s}/cards'; out.mkdir(parents=True, exist_ok=True)
        eps = sorted(src_dir.glob('*.mp4')); meta = []
        for i, src in enumerate(eps, 1):
            title = clean(src.stem); fr = out / f'frames_{i:02d}'; fr.mkdir(exist_ok=True)
            pops = card_frames(fr, i, title, s, src); wav = out / f'card_{i:02d}.wav'; sfx(wav, pops)
            mp4 = out / f'card_{i:02d}.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(fr / 'f%03d.png'), '-i', str(wav), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', str(mp4)], check=True)
            meta.append(dict(ep=i, title=title, card=mp4.name)); print(s, i, title)
        lo = out / 'logo_overlay'; lo.mkdir(exist_ok=True); logo_frames(lo, s)
        (out / 'cards.json').write_text(json.dumps(meta, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main(tuple(int(a) for a in sys.argv[1:]) or (1, 2, 3))

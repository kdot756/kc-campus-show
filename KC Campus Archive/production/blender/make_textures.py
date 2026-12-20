"""Image textures for the EP01 sets (no text, no brands): TV boss fight, night window, posters, game paused screen."""
import os, random, math
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)
R = random.Random(4)


def boss(paused=False):
    W, H = 1280, 720
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):  # dusk arena gradient
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(40 + 60 * t), int(12 + 20 * t), int(70 + 40 * (1 - t))))
    d.polygon([(0, 560), (W, 520), (W, H), (0, H)], fill=(36, 24, 48))
    for i in range(14):  # lava cracks
        x = R.randint(0, W); d.line([(x, 600), (x + R.randint(-80, 80), H)], fill=(255, 120, 40), width=6)
    # the boss: huge blocky horned shadow beast with glowing eyes
    d.rectangle([520, 170, 860, 560], fill=(20, 10, 28))
    d.polygon([(520, 180), (470, 70), (580, 170)], fill=(20, 10, 28))
    d.polygon([(860, 180), (910, 70), (800, 170)], fill=(20, 10, 28))
    d.rectangle([590, 260, 660, 300], fill=(255, 40, 60)); d.rectangle([720, 260, 790, 300], fill=(255, 40, 60))
    d.rectangle([600, 380, 780, 420], fill=(255, 150, 60))
    # player: small blocky hero with a sword
    d.rectangle([250, 430, 300, 540], fill=(30, 30, 34)); d.rectangle([255, 395, 295, 432], fill=(78, 45, 29))
    d.line([(300, 470), (380, 380)], fill=(220, 230, 255), width=10)
    # health bars (no text): boss big red bar top, player hearts bottom-left
    d.rectangle([340, 40, 940, 70], outline=(255, 255, 255), width=4); d.rectangle([344, 44, 380, 66], fill=(230, 30, 40))
    for k in range(3):
        c = (255, 60, 80) if k == 0 else (70, 70, 80)
        d.ellipse([40 + k * 60, 640, 90 + k * 60, 690], fill=c)
    if paused:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 140)); im = im.convert("RGBA"); im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        d.rectangle([560, 280, 610, 440], fill=(255, 255, 255)); d.rectangle([670, 280, 720, 440], fill=(255, 255, 255))
        im = im.convert("RGB")
    return im.filter(ImageFilter.GaussianBlur(0.6))


def night_sky():
    W, H = 1024, 1024
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(8 + 25 * t), int(14 + 40 * t), int(45 + 70 * t)))
    for _ in range(140):
        x, y = R.randint(0, W), R.randint(0, int(H * 0.65)); s = R.choice([1, 1, 2, 3])
        d.ellipse([x, y, x + s, y + s], fill=(255, 255, 230))
    d.ellipse([720, 120, 830, 230], fill=(250, 245, 220))
    # campus silhouette: other dorm with lit windows + trees
    d.rectangle([0, 700, 620, H], fill=(22, 24, 40))
    for cx in range(30, 600, 70):
        for cy in range(730, H, 80):
            if R.random() < 0.55:
                d.rectangle([cx, cy, cx + 34, cy + 40], fill=(255, 214, 120))
    for tx in range(640, W, 90):
        d.ellipse([tx, 740, tx + 130, 900], fill=(14, 30, 26)); d.rectangle([tx + 58, 880, tx + 72, H], fill=(14, 22, 20))
    return im


def poster(seed, palette):
    r = random.Random(seed)
    W, H = 600, 840
    im = Image.new("RGB", (W, H), palette[0]); d = ImageDraw.Draw(im)
    for _ in range(9):
        c = r.choice(palette[1:])
        x, y, s = r.randint(-100, W), r.randint(-100, H), r.randint(80, 300)
        (d.ellipse if r.random() < 0.5 else d.rectangle)([x, y, x + s, y + s], fill=c)
    d.rectangle([0, 0, W - 1, H - 1], outline=(255, 255, 255), width=14)
    return im


boss().save(os.path.join(OUT, "tv_boss.png"))
boss(True).save(os.path.join(OUT, "tv_paused.png"))
night_sky().save(os.path.join(OUT, "night_window.png"))
poster(1, [(30, 30, 60), (255, 90, 90), (255, 200, 60), (90, 200, 255)]).save(os.path.join(OUT, "poster_a.png"))
poster(2, [(250, 240, 220), (40, 160, 120), (240, 120, 40), (30, 60, 120)]).save(os.path.join(OUT, "poster_b.png"))
poster(3, [(20, 20, 20), (200, 40, 200), (40, 220, 220), (250, 250, 250)]).save(os.path.join(OUT, "poster_c.png"))
print("textures ok")

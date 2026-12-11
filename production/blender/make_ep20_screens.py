"""EP20 phone screens: Wayne's "girl from chem class" photo and Terry's space meme for Nia.

  <voice-lab python> make_ep20_screens.py -> tex/ep20/wayne_chem.png, tex/ep20/terry_meme.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FACES = HERE / "tex" / "faces"
OUT = HERE / "tex" / "ep20"
OUT.mkdir(parents=True, exist_ok=True)
FONT = "/opt/kc/fonts/LeelaUIb.ttf"
FONT_R = "/opt/kc/fonts/LeelawUI.ttf"
IMPACT = "/opt/kc/fonts/impact.ttf"


def head(size, skin, hair, top, eyes="eyes_kc_2.png", puffs=True, shirt=(180, 90, 140)):
    w, h = size
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    hw, hh = int(w*.46), int(w*.44)
    d.rounded_rectangle((cx-int(w*.44), top+hh+int(w*.02), cx+int(w*.44), h+40), 40, fill=shirt)
    d.rounded_rectangle((cx-int(w*.06), top+hh-10, cx+int(w*.06), top+hh+int(w*.04)), 8, fill=skin)
    if puffs:
        for dx in (-.55, .55):
            d.ellipse((cx+int(hw*dx)-int(w*.12), top-int(w*.1), cx+int(hw*dx)+int(w*.12), top+int(w*.12)), fill=hair)
    d.rounded_rectangle((cx-hw//2, top, cx+hw//2, top+hh), int(hw*.28), fill=skin)
    d.rounded_rectangle((cx-hw//2-6, top-int(hh*.10), cx+hw//2+6, top+int(hh*.22)), int(hw*.24), fill=hair)
    for name, scale in ((eyes, .92), ("mouth_0.png", .78)):
        part = Image.open(FACES/name).convert("RGBA").resize((int(hw*scale),)*2, Image.LANCZOS)
        im.alpha_composite(part, (cx-part.width//2, top+int(hh*.52)-part.height//2))
    return im


def chem_photo():
    w, h = 540, 960
    bg = Image.new("RGBA", (w, h), (235, 240, 236, 255))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, w, h*.62), fill=(98, 150, 132))
    for i in range(5):  # lab shelves behind her
        d.rectangle((30+i*100, 120, 90+i*100, 300), fill=(220, 230, 225))
        d.ellipse((40+i*100, 230, 80+i*100, 290), fill=(120, 200, 255) if i % 2 else (255, 170, 120))
    bg.alpha_composite(head((w, int(h*.86)), (196, 140, 104), (40, 26, 22), int(h*.28)), (0, int(h*.10)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((20, 20, 300, 70), 24, fill=(0, 0, 0, 120))
    d.text((40, 30), "CHEM 101 · lab partner", font=ImageFont.truetype(FONT, 26), fill=(255, 255, 255))
    d.rounded_rectangle((20, h-90, w-20, h-30), 26, fill=(0, 0, 0, 110))
    d.text((44, h-80), "goggles on, vibes on", font=ImageFont.truetype(FONT_R, 30), fill=(255, 255, 255))
    bg.convert("RGB").save(OUT/"wayne_chem.png")


def meme():
    w, h = 540, 960
    bg = Image.new("RGBA", (w, h), (12, 16, 40, 255))
    d = ImageDraw.Draw(bg)
    import random
    rnd = random.Random(20)
    for _ in range(120):
        x, y, r = rnd.randint(0, w), rnd.randint(0, h), rnd.choice((1, 1, 2, 3))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 235))
    d.ellipse((310, 520, 520, 730), fill=(214, 150, 90))
    d.ellipse((290, 600, 540, 650), outline=(240, 210, 150), width=8)
    # a tiny astronaut doodle floating toward the planet
    d.rounded_rectangle((120, 470, 220, 590), 30, fill=(240, 240, 245))
    d.ellipse((135, 430, 205, 500), fill=(240, 240, 245))
    d.ellipse((150, 445, 192, 485), fill=(60, 90, 140))
    d.rounded_rectangle((105, 500, 125, 560), 8, fill=(240, 240, 245))
    d.rounded_rectangle((215, 500, 235, 560), 8, fill=(240, 240, 245))
    top = ImageFont.truetype(IMPACT, 54)
    for text, y in (("ME AFTER FINISHING", 60), ("MY ASTROPHYSICS MODEL", 125), ("\"I'M BASICALLY NASA\"", 800)):
        d.text((w//2, y), text, font=top, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    bg.convert("RGB").save(OUT/"terry_meme.png")


if __name__ == "__main__":
    chem_photo()
    meme()
    print("screens written to", OUT)

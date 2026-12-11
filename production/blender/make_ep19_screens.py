"""Draw EP19's two phone screens from the show's own face art.

  <voice-lab python> make_ep19_screens.py -> tex/ep19/wayne_story.png, tex/ep19/terry_contact.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FACES = HERE / "tex" / "faces"
OUT = HERE / "tex" / "ep19"
OUT.mkdir(parents=True, exist_ok=True)
SKIN = (138, 90, 68)
HAIR = (24, 18, 18)
DENIM = (78, 110, 156)
FONT = "/opt/kc/fonts/LeelaUIb.ttf"
FONT_R = "/opt/kc/fonts/LeelawUI.ttf"


def portrait(size, background):
    """Nia as an R6 head and shoulders: sleek black hair, high ponytail, denim jacket over a white top."""
    w, h = size
    im = Image.new("RGBA", size, background)
    d = ImageDraw.Draw(im)
    cx = w // 2
    head_w, head_h = int(w * .46), int(w * .44)
    top = int(h * .30)
    # shoulders: denim jacket with a white top in the opening
    d.rounded_rectangle((cx - int(w * .44), top + head_h + int(w * .02), cx + int(w * .44), h + 40), 40, fill=DENIM)
    d.polygon([(cx - int(w * .11), top + head_h + int(w * .02)), (cx + int(w * .11), top + head_h + int(w * .02)),
               (cx, top + head_h + int(w * .2))], fill=(246, 246, 242))
    d.rounded_rectangle((cx - int(w * .06), top + head_h - 10, cx + int(w * .06), top + head_h + int(w * .04)), 8, fill=SKIN)
    # ponytail behind the head
    d.ellipse((cx + int(head_w * .28), top - int(w * .08), cx + int(head_w * .78), top + int(head_h * .95)), fill=HAIR)
    d.rounded_rectangle((cx - head_w // 2, top, cx + head_w // 2, top + head_h), int(head_w * .28), fill=SKIN)
    d.rounded_rectangle((cx - head_w // 2 - 6, top - int(head_h * .12), cx + head_w // 2 + 6, top + int(head_h * .24)),
                        int(head_w * .24), fill=HAIR)
    d.ellipse((cx + int(head_w * .36), top + int(head_h * .02), cx + int(head_w * .56), top + int(head_h * .2)), fill=(70, 105, 170))
    for name, scale in (("eyes_mir_2.png", .92), ("mouth_0.png", .78)):
        part = Image.open(FACES / name).convert("RGBA")
        size_px = int(head_w * scale)
        part = part.resize((size_px, size_px), Image.LANCZOS)
        im.alpha_composite(part, (cx - size_px // 2, top + int(head_h * .52) - size_px // 2))
    return im


def story():
    w, h = 540, 960
    bg = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    grad = Image.linear_gradient("L").resize((w, h))
    warm = Image.new("RGBA", (w, h), (245, 170, 120, 255))
    cool = Image.new("RGBA", (w, h), (120, 170, 230, 255))
    bg = Image.composite(warm, cool, grad)
    bg.alpha_composite(portrait((w, int(h * .86)), (0, 0, 0, 0)), (0, int(h * .14)))
    d = ImageDraw.Draw(bg)
    for i in range(3):
        d.rounded_rectangle((18 + i * 172, 16, 176 + i * 172, 24), 4, fill=(255, 255, 255, 255 if i < 2 else 120))
    d.ellipse((22, 40, 92, 110), fill=(255, 255, 255))
    small = portrait((64, 64), (180, 200, 235, 255)).resize((64, 64))
    mask = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 63, 63), fill=255)
    bg.paste(small, (25, 43), mask)
    d.text((108, 50), "nia.oakridge", font=ImageFont.truetype(FONT, 30), fill=(255, 255, 255))
    d.text((108, 84), "Oakridge State · 2h", font=ImageFont.truetype(FONT_R, 22), fill=(240, 240, 240))
    d.rounded_rectangle((30, h - 110, w - 110, h - 46), 32, outline=(255, 255, 255), width=3)
    d.text((58, h - 96), "Send message", font=ImageFont.truetype(FONT_R, 28), fill=(255, 255, 255))
    d.text((w - 88, h - 102), "♥", font=ImageFont.truetype("/opt/kc/fonts/seguisym.ttf", 46), fill=(255, 255, 255))
    bg.convert("RGB").save(OUT / "wayne_story.png")


def contact():
    w, h = 540, 960
    bg = Image.new("RGBA", (w, h), (243, 240, 236, 255))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, w, 420), fill=(200, 216, 238))
    avatar = portrait((260, 260), (172, 196, 230, 255))
    mask = Image.new("L", (260, 260), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 259, 259), fill=255)
    bg.paste(avatar, ((w - 260) // 2, 70), mask)
    big = ImageFont.truetype(FONT, 64)
    d.text((w // 2, 360), "Nia", font=big, fill=(30, 35, 48), anchor="mm")
    d.text((w // 2, 450), "Friday · 7:00 PM", font=ImageFont.truetype(FONT, 34), fill=(46, 110, 108), anchor="mm")
    for i, (label, colr) in enumerate((("call", (52, 168, 83)), ("text", (66, 133, 244)), ("video", (110, 110, 120)))):
        x = 110 + i * 160
        d.ellipse((x - 46, 500, x + 46, 592), fill=colr)
        d.text((x, 620), label, font=ImageFont.truetype(FONT_R, 26), fill=(60, 60, 70), anchor="mm")
    d.rounded_rectangle((40, 690, w - 40, 790), 28, fill=(220, 236, 255))
    d.text((70, 712), "can't wait for friday :)", font=ImageFont.truetype(FONT_R, 32), fill=(30, 35, 48))
    d.rounded_rectangle((120, 810, w - 40, 900), 28, fill=(46, 110, 108))
    d.text((150, 832), "honey latte on me", font=ImageFont.truetype(FONT_R, 32), fill=(255, 255, 255))
    bg.convert("RGB").save(OUT / "terry_contact.png")


if __name__ == "__main__":
    story()
    contact()
    print("screens written to", OUT)

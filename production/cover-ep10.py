"""Finish the two Episode 10 covers and export their phone-feed crops."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

COVER = Path(__file__).resolve().parents[1] / "Videos" / "EP10" / "cover"
FONT = "/opt/kc/fonts/impact.ttf"


def finish(letter, filename, text, y, accent):
    with Image.open(COVER / f"raw-{letter}.png") as art:
        base = art.convert("RGBA")
    layer = Image.new("RGBA", base.size)
    draw = ImageDraw.Draw(layer)
    for size in range(193, 89, -2):
        font = ImageFont.truetype(FONT, size)
        if draw.textlength(text, font=font) <= 929:
            break
    halo = Image.new("RGBA", base.size)
    ImageDraw.Draw(halo).text((540, y), text, font=font, fill=accent, stroke_width=19, stroke_fill=accent, anchor="mm")
    base.alpha_composite(halo.filter(ImageFilter.GaussianBlur(39)))
    draw.text((540, y + 16), text, font=font, fill="#241333", stroke_width=17, stroke_fill="#241333", anchor="mm")
    draw.text((540, y), text, font=font, fill=accent, stroke_width=9, stroke_fill="#271638", anchor="mm")
    base.alpha_composite(layer)
    final = base.convert("RGB")
    final.save(COVER / filename)
    feed = final.crop((0, 285, 1080, 1635)).resize((200, 250), Image.Resampling.LANCZOS)
    feed.save(COVER / filename.replace(".png", "-feed200.png"))


if __name__ == "__main__":
    finish("A", "Short-cover.png", "NEGATIVE AURA!", 1171, "#FF9BD2")
    finish("B", "alt-cover-confidence-glitch.png", "CHIP GLITCH!", 1191, "#A9F0F4")

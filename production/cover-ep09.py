"""Composite the speed headline over the two native-size Blender cover renders."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

COVER = Path(__file__).resolve().parents[1] / "Videos" / "EP09" / "cover"
FONT = "/opt/kc/fonts/impact.ttf"
SIZE = (1080, 1920)


def composite(letter, filename, words, anchor, accent):
    with Image.open(COVER / f"raw-{letter}.png") as art:
        base = art.convert("RGBA")
    title = Image.new("RGBA", SIZE)
    brush = ImageDraw.Draw(title)
    y = anchor
    size = 196
    while True:
        font = ImageFont.truetype(FONT, size)
        if brush.textlength(words, font=font) <= 915:
            break
        size -= 3
    brush.text((542, y + 16), words, font=font, fill="#152421", stroke_width=18, stroke_fill="#152421", anchor="mm")
    glow = Image.new("RGBA", SIZE)
    ImageDraw.Draw(glow).text((540, y), words, font=font, fill=accent, stroke_width=20, stroke_fill=accent, anchor="mm")
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(35)))
    brush.text((540, y), words, font=font, fill=accent, stroke_width=11, stroke_fill="#102A25", anchor="mm")
    base.alpha_composite(title)
    finished = base.convert("RGB")
    finished.save(COVER / filename)
    preview = finished.crop((0, 285, 1080, 1635)).resize((200, 250), Image.Resampling.LANCZOS)
    preview.save(COVER / filename.replace(".png", "-feed200.png"))


if __name__ == "__main__":
    composite("A", "Short-cover.png", "100X SPEED!", 1245, "#CEF758")
    composite("B", "alt-cover-finals-at-100x.png", "FINALS AT 100X", 1238, "#92EEFF")

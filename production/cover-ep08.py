"""Composite the red prediction display over the two clean Blender cover renders."""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

COVER = Path(__file__).resolve().parents[1] / "Videos" / "EP08" / "cover"
FONT = "/opt/kc/fonts/seguibl.ttf"
WIDTH, HEIGHT = 1080, 1920


def composite(source, target, words, center, color):
    with Image.open(COVER / source) as render:
        art = render.convert("RGB")
    bounds = (68, center - 120, 1012, center + 113)
    light = Image.new("RGB", art.size)
    halo = ImageDraw.Draw(light)
    halo.rounded_rectangle(bounds, radius=82, fill=color)
    light = light.filter(ImageFilter.GaussianBlur(116)).point(lambda value: round(value * .60))
    art = ImageChops.screen(art, light)
    tag = Image.new("RGBA", art.size)
    draw = ImageDraw.Draw(tag)
    draw.rounded_rectangle((72, center - 100, 1018, center + 140), radius=49, fill=(10, 7, 24, 110))
    draw.rounded_rectangle(bounds, radius=48, fill="#2b1427", outline=color, width=10)
    x = 300
    draw.polygon(((x-34, center+109), (x+34, center+109), (x, center+151)), fill=color)
    size = 145
    while size > 75:
        font = ImageFont.truetype(FONT, size)
        if draw.textlength(words, font=font) < 822:
            break
        size -= 2
    draw.text((WIDTH / 2, center - 6), words, font=font, anchor="mm", fill="#fff5db")
    finished = Image.alpha_composite(art.convert("RGBA"), tag).convert("RGB")
    finished.save(COVER / target)
    y = (HEIGHT - 1350) // 2
    crop = finished.crop((0, y, WIDTH, y + 1350)).resize((200, 250), Image.Resampling.LANCZOS)
    crop.save(COVER / target.replace(".png", "-feed200.png"))


if __name__ == "__main__":
    composite("raw-A.png", "Short-cover.png", "FIRED AT 0", 650, "#ff526b")
    composite("raw-B.png", "alt-cover-chat-went-rogue.png", "CHAT WENT ROGUE", 631, "#f96386")

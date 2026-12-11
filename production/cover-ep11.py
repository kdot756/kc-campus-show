"""Finish the upload cover and its alternate on the plaza render."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FOLDER = Path(__file__).resolve().parents[1] / "Videos" / "EP11" / "cover"


def design(raw, filename, text, y, accent):
    with Image.open(FOLDER / raw) as image:
        base = image.convert("RGBA")
    type_layer = Image.new("RGBA", base.size)
    type_draw = ImageDraw.Draw(type_layer)
    for pixels in range(227,88,-3):
        font = ImageFont.truetype("/opt/kc/fonts/impact.ttf",pixels)
        if type_draw.textlength(text,font=font) <= 912:
            break
    glow=Image.new("RGBA",base.size)
    ImageDraw.Draw(glow).text((540,y),text,font=font,fill=accent,anchor="mm",stroke_width=24,stroke_fill=accent)
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(38)))
    type_draw.text((540,y+15),text,font=font,fill="#182D43",anchor="mm",stroke_width=18,stroke_fill="#182D43")
    type_draw.text((540,y),text,font=font,fill=accent,anchor="mm",stroke_width=9,stroke_fill="#14283A")
    base.alpha_composite(type_layer)
    master=base.convert("RGB")
    master.save(FOLDER/filename)
    master.crop((0,285,1080,1635)).resize((200,250),Image.Resampling.LANCZOS).save(
        FOLDER/filename.replace(".png","-feed200.png"))


if __name__ == "__main__":
    design("raw-A.png","Short-cover.png","RIZZ FAIL!",1208,"#FFE389")
    design("raw-B.png","alt-cover-bootcamp-bust.png","BOOTCAMP BUST!",1186,"#A0EDFF")

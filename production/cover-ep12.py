"""Apply a readable headline to the Snow Day cover stills."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FOLDER=Path(__file__).resolve().parents[1]/"Videos"/"EP12"/"cover"
FONT="/opt/kc/fonts/impact.ttf"


def design(source,name,headline,center_y,color,*,folder=FOLDER,glow_color="#82D5FF",ink="#15273D"):
    with Image.open(folder/source) as original:
        canvas=original.convert("RGBA")
    overlay=Image.new("RGBA",canvas.size)
    draw=ImageDraw.Draw(overlay)
    for size in range(217,90,-2):
        font=ImageFont.truetype(FONT,size)
        if draw.textlength(headline,font=font)<=922:
            break
    glow=Image.new("RGBA",canvas.size)
    ImageDraw.Draw(glow).text((540,center_y),headline,font=font,fill=glow_color,anchor="mm",
                              stroke_width=12,stroke_fill=glow_color)
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    draw.text((540,center_y+15),headline,font=font,fill=ink,anchor="mm",
              stroke_width=20,stroke_fill=ink)
    draw.text((540,center_y),headline,font=font,fill=color,anchor="mm",
              stroke_width=9,stroke_fill=ink)
    canvas.alpha_composite(overlay)
    result=canvas.convert("RGB")
    result.save(folder/f"{name}.png")
    result.crop((0,285,1080,1635)).resize((200,250),Image.Resampling.LANCZOS).save(folder/f"{name}-feed200.png")


if __name__=="__main__":
    design("raw-A.png","Short-cover","DORM FROZEN!",1233,"#F2FDFF")
    design("raw-B.png","alt-cover-snow-day","SNOW DAY FAIL!",1410,"#FFEB9A")

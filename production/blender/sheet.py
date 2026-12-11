"""Contact sheet of renders/stills/*.png with frame numbers.  python sheet.py [cols] [out]"""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(HERE, "renders", "stills", "f*.png")))
cols = int(sys.argv[1]) if len(sys.argv) > 1 else 8
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "renders", "contact.png")
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 20))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/opt/kc/fonts/arialbd.ttf", 22)
for i, (f, im) in enumerate(zip(files, ims)):
    x, y = (i % cols) * w, (i // cols) * h
    sheet.paste(im, (x, y))
    d.rectangle([x, y, x + 78, y + 28], fill=(0, 0, 0))
    d.text((x + 4, y + 2), os.path.basename(f)[1:5], fill=(255, 255, 0), font=font)
sheet.save(out)
print(out, sheet.size)

"""Draw the Dean's two angry lip-flap shapes on the shared decal canvas."""
from pathlib import Path

from PIL import Image, ImageDraw

DEST = Path(__file__).resolve().parent / "tex" / "faces"
INK = (13, 9, 11, 255)
TEETH = (242, 229, 226, 255)
MOUTH = (127, 40, 46, 255)
SCALE = 3

for i, shape in enumerate((
    [(201, 374), (212, 354), (238, 349), (279, 349), (303, 358), (312, 374),
     (284, 369), (237, 369), (207, 377)],
    [(192, 379), (209, 349), (231, 339), (282, 339), (303, 351), (320, 379),
     (307, 391), (283, 396), (228, 396), (208, 391)],
), start=1):
    im = Image.new("RGBA", (512*SCALE, 512*SCALE))
    d = ImageDraw.Draw(im)
    coords = [(x*SCALE,y*SCALE) for x,y in shape]
    d.polygon(coords, fill=INK)
    d.line(coords+[coords[0]], fill=INK, width=5*SCALE, joint="curve")
    row = (222, 352, 292, 360) if i == 1 else (214, 345, 297, 357)
    d.rounded_rectangle(tuple(u*SCALE for u in row), radius=3*SCALE, fill=TEETH)
    if i == 2:
        d.ellipse((240*SCALE, 375*SCALE, 278*SCALE, 391*SCALE), fill=MOUTH)
    im.resize((512,512),Image.Resampling.LANCZOS).save(DEST/f"mouth_ep05_dean_{i}.png")

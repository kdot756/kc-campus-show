from pathlib import Path
from PIL import Image,ImageDraw
import hashlib
H=Path('production/blender');W=H/'renders/EP22/fix-review';digest=hashlib.sha256((H/'ep22_fix_clear.blend').read_bytes()).hexdigest()
paths=sorted((W/('proof_'+digest[:12])).glob('f*.jpg'))
s=Image.new('RGB',(1000,380*((len(paths)+4)//5)),'#201b25');d=ImageDraw.Draw(s)
for i,p in enumerate(paths):
 im=Image.open(p);im.thumbnail((195,350));x=i%5*200;y=i//5*380;s.paste(im,(x,y));d.text((x+3,y+350),p.stem,fill='white')
s.save(W/'clear-proof-review.jpg');print(len(paths))

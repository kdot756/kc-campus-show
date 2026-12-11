from pathlib import Path
import json,shutil,hashlib
from PIL import Image
W=Path(__file__).resolve().parent/'blender/renders/EP22/smooth-review';p=json.loads((W/'picture-provenance.json').read_text());E=W.parents[2];src=E/('frames_ep22_smooth_'+p['previous_scene_sha256'][:12]);dst=E/('frames_ep22_smooth_'+p['scene_sha256'][:12]);dst.mkdir(exist_ok=True);rows=[]
for path in sorted(src.glob('f*.jpg')):
 f=int(path.stem[1:])
 if any(a<=f<z for a,z in p['changed_picture_ranges']):continue
 b=path.read_bytes()
 if len(b)<3000 or b[-2:]!=b'\xff\xd9':continue
 with Image.open(path) as im:im.verify()
 target=dst/path.name
 if target.exists():continue
 shutil.copy2(path,target);assert target.read_bytes()==b
 rows.append(dict(frame=f,sha256=hashlib.sha256(b).hexdigest()))
p['reused_native_frames']=rows;(W/'picture-provenance.json').write_text(json.dumps(p,indent=2));print('Reused',len(rows),'unchanged native frames. Complete:',len(list(dst.glob('*.jpg'))))


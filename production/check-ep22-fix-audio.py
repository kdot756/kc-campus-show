import json,re
from pathlib import Path
import numpy as np,soundfile as sf
W=Path('production/blender/renders/EP22/fix-review');p=json.loads((W/'fixed-timeline.json').read_text())
a,sr=sf.read(W/'audio/bed.wav');b,sr2=sf.read(W/'audio/EP22-fixed-mix.wav')
assert sr==sr2==48000 and len(b)==round(p['frames']/30*sr)
def oldframe(f):return p['keep_frames'][f-1]
rows=[]
for r in p['lines']:
 f0,f1=r['f0'],r['f1'];old=oldframe(f0)
 expected=list(range(old,old+f1-f0));assert p['keep_frames'][f0-1:f1-1]==expected,r['id']
 x=a[round((old-1)/30*sr):round((old-1+f1-f0)/30*sr)];y=b[round((f0-1)/30*sr):round((f1-1)/30*sr)]
 err=float(np.max(np.abs(x-y)));assert err<1e-5,(r['id'],err)
 rows.append(dict(id=r['id'],max_sample_error=err))
g=[]
for line in (W/'audio/captions-timings.tsv').read_text().splitlines():
 v=line.split('\t')
 if v[0]=='G':g.append((float(v[1]),float(v[2])))
assert min(z-a for a,z in g)>=.4499
out=dict(passed=True,dialogue_lines=len(rows),caption_groups=len(g),minimum_caption_group=min(z-a for a,z in g),dialogue_sample_comparison=rows)
(W/'timing-audio-check.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='dialogue_sample_comparison'}))

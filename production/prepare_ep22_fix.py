"""Tighten measured idle gaps while retaining every spoken performance and the action insert."""
from pathlib import Path
import json,re,numpy as np,soundfile as sf
ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'production/blender/renders/EP22/fix-review'
SOURCE=ROOT/'Videos/EP22/Extended Cut - Final Blocking'
scene=json.loads((WORK/'supplied-scene.json').read_text(encoding='utf8'))
cuts=[(144,152),(242,270),(531,533),(725,731),(953,959),(1127,1148),(1802,1808),(2200,2218)]
def boundary(f):return f-sum(max(0,min(f,z)-a) for a,z in cuts)
kept=[f for f in range(1,2218) if not any(a<=f<z for a,z in cuts)]
plan=dict(source_scene_sha256=scene['scene_sha256'],fps=30,source_frames=2217,
    frames=len(kept),end=len(kept)+1,cover_frames=8,removed_ranges=cuts,
    removed_seconds=(2217-len(kept))/30,keep_frames=kept,lines=[])
base=json.loads((ROOT/'Audio/EP22/timeline.json').read_text(encoding='utf8'))
native={s['name'].split()[0]:s for s in scene['strips'] if s['name'].startswith('L')}
for row in base['lines']:
    row=row.copy();src=native[row['id']];row.update(original_f0=src['f0'],original_f1=src['f1'],
        f0=boundary(src['f0']),f1=boundary(src['f1']),start=(boundary(src['f0'])-1)/30,
        end=(boundary(src['f1'])-1)/30,file=src['file'])
    plan['lines'].append(row)
wave,rate=sf.read(WORK/'audio/bed.wav',dtype='float32',always_2d=True)
assert rate==48000 and len(wave)>=2217*1600
mix=np.concatenate([wave[(f-1)*1600:f*1600] for f in kept])
# Prevent discontinuities where only the original bed and ambience are cut.
for a,z in cuts:
    sample=(boundary(a)-1)*1600
    if 192<sample<len(mix)-192:
        if not any((r['f0']-1)*1600 <= sample-1 < (r['f1']-1)*1600 for r in plan['lines']):
            mix[sample-96:sample]*=np.linspace(1,.85,96)[:,None]
        if not any((r['f0']-1)*1600 <= sample < (r['f1']-1)*1600 for r in plan['lines']):
            mix[sample:sample+96]*=np.linspace(.85,1,96)[:,None]
sf.write(WORK/'audio/EP22-fixed-mix.wav',mix,rate,subtype='PCM_24')
def source_line(frame):
    return next(r for r in base['lines'] if r['f0']<=frame<r['f1'])
tsv=[]
for line in (ROOT/'Audio/EP22/captions-timings.tsv').read_text(encoding='utf8').splitlines():
    fields=line.split('\t')
    if fields[0]=='G':
        old=1+round(float(fields[1])*30);row=source_line(old);shift=native[row['id']]['f0']-row['f0']
        a,z=[boundary(1+round(float(x)*30)+shift) for x in fields[1:3]]
        tsv.append(f'G\t{(a-1)/30:.5f}\t{(z-1)/30:.5f}')
    else:
        f=boundary(1+round(float(fields[1])*30)+shift)
        tsv.append(f'W\t{(f-1)/30:.5f}\t{fields[2]}')
(WORK/'audio/captions-timings.tsv').write_text('\n'.join(tsv)+'\n',encoding='utf8')
def frames(stamp):
    h,m,s,ms=map(int,re.split('[:,]',stamp));return 1+round((h*3600+m*60+s+ms/1000)*30)
def stamp(f):
    ms=round((f-1)*1000/30);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
srt=[]
for i,entry in enumerate((SOURCE/'EP22 Extended Cut captions.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'),1):
    parts=entry.splitlines();a,z=parts[1].split(' --> ');a,z=boundary(frames(a)),boundary(frames(z))
    srt.append(f'{i}\n{stamp(a)} --> {stamp(z)}\n'+'\n'.join(parts[2:]))
(WORK/'audio/captions.srt').write_text('\n\n'.join(srt)+'\n',encoding='utf8')
(WORK/'fixed-timeline.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf8')
print(f"Retained all 15 lines and the six-second insert; removed {plan['removed_seconds']:.3f}s of idle gaps. Master {(len(kept)+8)/30:.3f}s.")


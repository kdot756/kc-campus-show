"""Remove padding while preserving every locked performance and caption alignment."""
import json
import runpy
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parent.parent
AUD=ROOT/'Audio/EP26'
OLD=ROOT/'production/blender/renders/EP26/before-pacing-fix'
plan=json.loads((OLD/'timeline.json').read_text())
# Only the rewind, panic recovery, activation, emergence, comic hush and splash
# receive extra picture time. Entrances and exits play under the dialogue.
gaps=[9,0,0,0,6,3,42,0,180,12,60,0,0]
cursor=1
shifts={}
mapping=[]
for row,gap in zip(plan['lines'],gaps):
    old0,old1=row['f0'],row['f1']
    shift=cursor-old0
    shifts[row['id']]=shift
    row.update(f0=cursor,f1=old1+shift,start=(cursor-1)/30,end=(old1+shift-1)/30,
               mouth=[f+shift for f in row['mouth']])
    mapping.append(dict(id=row['id'],original=[old0,old1],revised=[row['f0'],row['f1']]))
    cursor=row['f1']+gap
line={r['id']:r for r in plan['lines']}
def at(lid,t=0):
    r=line[lid];return r['f0']+round((r['f1']-r['f0'])*t)
plan.update(end=cursor,duration=(cursor-1)/30,gaps=dict(zip(line,gaps)),
 beats=dict(rewind=at('L01',1),table=at('L02'),wing=at('L03',.17),
 wayne_exit=at('L03',1),girls=at('L04'),panic=at('L04',.35),
 coffee_down=at('L05',.30),girls_exit=at('L06',.37),router_slam=at('L06',.53),
 power=at('L06',1)+2,zap=at('L07',1),burst=at('L07',1)+8,
 papers=at('L08',.12),guide=at('L09',.70),fight=at('L09',1),
 block=at('L09',1)+28,counter=at('L09',1)+69,volley=at('L09',1)+105,
 stomp=at('L09',1)+146,wayne_back=at('L10'),
 silence=at('L11')-12,coffee_pickup=at('L11',.26),leap=at('L11',.63),
 splash=at('L11',1)+3,dissolve=at('L11',1)+10,doors=at('L12')-12,
 dean=at('L12'),morning=at('L13')))
(AUD/'timeline.json').write_text(json.dumps(plan,indent=2)+'\n')
# Existing TSV includes aligned word times. Shift each group with its line.
tsv=[];srt=[];group=[]
def stamp(sec):
    ms=round(sec*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
for raw in (OLD/'captions-timings.tsv').read_text().splitlines():
    fields=raw.split('\t')
    if fields[0]=='G':
        if group:srt.append(f'{len(srt)+1}\n{stamp(a)} --> {stamp(z)}\n'+ ' '.join(group))
        original=float(fields[1]);frame=1+round(original*30)
        item=next(m for m in mapping if m['original'][0]<=frame<m['original'][1])
        shift=shifts[item['id']]/30
        a,z=float(fields[1])+shift,float(fields[2])+shift
        tsv.append(f'G\t{a:.5f}\t{z:.5f}');group=[]
    else:
        tsv.append(f'W\t{float(fields[1])+shift:.5f}\t{fields[2]}');group.append(fields[2])
if group:srt.append(f'{len(srt)+1}\n{stamp(a)} --> {stamp(z)}\n'+ ' '.join(group))
(AUD/'captions-timings.tsv').write_text('\n'.join(tsv)+'\n')
(AUD/'captions.srt').write_text('\n\n'.join(srt)+'\n')
kit=runpy.run_path(str(ROOT/'production/mix-ep26.py'))
kit['sound'].__globals__['TARGET']=cursor-1
waves={r['id']:sf.read(AUD/r['file'],dtype='float32')[0] for r in plan['lines']}
kit['sound'](plan,waves)
(AUD/'pacing-revision.json').write_text(json.dumps(dict(original_seconds=2542/30,
 revised_seconds=(cursor-1)/30,removed_padding_seconds=(2542-cursor+1)/30+6,
 added_fight_seconds=6,net_runtime_reduction_seconds=(2542-cursor+1)/30,
 line_mapping=mapping,gaps=gaps),indent=2)+'\n')
print(f'Revised program {(cursor-1)/30:.3f}s; retained all 13 spoken performances.')

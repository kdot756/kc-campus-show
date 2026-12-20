"""EP44 (copied from captions-ep36.py). Align production speech with a raw-take fallback and readable caption groups."""
import json
import math
import runpy
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT=Path(__file__).resolve().parents[1]
AUD=ROOT/'Audio/EP44'
LAB=ROOT/'kit/voice-lab'
sys.path.insert(0,str(LAB))
voice=runpy.run_path(str(LAB/'voice-script.py'))
align=voice['Aligner']()
plan=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))
groups=[];words=[];scores=[]
for row in plan['lines']:
    wave,rate=sf.read(AUD/row['file'],dtype='float32')
    tokens=voice['script_words'](row['text'])
    tokens=[p for w in tokens for p in w.replace('—','— ').split()]  # a dash joins two words: show them separately
    spoken=[('Meer'+w[3:] if w.startswith('Mir') and not w[3:4].isalpha() else w).replace('Urkel','Erkle') for w in tokens]
    times,score=align(resample_poly(wave,1,2),spoken)
    if times is None or score<.68:
        raw=AUD/'raw-cut'/Path(row['file']).name.replace('_VO','')
        rawwave=voice['load_wav'](raw)
        trial,confidence=align(rawwave,spoken)
        if trial is not None and confidence>score:
            factor=(len(wave)/rate)/(len(rawwave)/voice['RATE'])
            times=[(a*factor,b*factor) for a,b in trial];score=confidence
    if times is None or score<.68: raise ValueError(f"{row['id']} caption alignment needs review, {score}")
    scores.append(dict(id=row['id'],score=score))
    frames=row['f1']-row['f0']
    slices=np.array_split(np.arange(len(tokens)),max(1,min(math.ceil(len(tokens)/3),frames//14)))  # very short shouted lines get one group
    k=0
    while k<len(slices):  # long groups shrink to tiny letters: split them when there is time
        if len(slices[k])>1 and len(' '.join(tokens[i] for i in slices[k]))>20 and frames//14>len(slices):slices[k:k+1]=[q for q in np.array_split(slices[k],2)]
        else:k+=1
    bounds=[0]
    for i,slot in enumerate(slices[1:],1):
        bounds.append(max(bounds[-1]+14,min(round(times[slot[0]][0]*30),frames-14*(len(slices)-i))))
    bounds.append(frames)
    for i,slot in enumerate(slices):
        first,last=row['f0']+bounds[i],row['f0']+bounds[i+1]
        if last-first<14:raise ValueError('Caption group too short')
        entries=[]
        for j,index in enumerate(slot):
            f=max(first,min(row['f0']+round(times[index][0]*30),last-1))
            entries.append((f,tokens[index]))
            words.append(dict(text=tokens[index],start=(f-1)/30,end=min((last-1)/30,row['start']+times[index][1]),line=row['id']))
        entries[0]=(first,entries[0][1])
        groups.append((first,last,entries))
def stamp(frame):
    ms=round((frame-1)*1000/30)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
tsv=[];srt=[]
for i,(first,last,entries) in enumerate(groups,1):
    tsv.append(f'G\t{(first-1)/30:.5f}\t{(last-1)/30:.5f}')
    tsv.extend(f'W\t{(f-1)/30:.5f}\t{w}' for f,w in entries)
    srt.append(f'{i}\n{stamp(first)} --> {stamp(last)}\n'+ ' '.join(w for f,w in entries))
(AUD/'captions.srt').write_text('\n\n'.join(srt)+'\n',encoding='utf-8')
(AUD/'captions-timings.tsv').write_text('\n'.join(tsv)+'\n',encoding='utf-8')
(AUD/'word-times.json').write_text(json.dumps(words,indent=2),encoding='utf-8')
(AUD/'caption-alignment.json').write_text(json.dumps(scores,indent=2),encoding='utf-8')
print(len(groups),'groups, minimum',min(b-a for a,b,_ in groups)/30,'seconds')

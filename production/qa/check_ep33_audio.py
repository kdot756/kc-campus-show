"""Verify EP33 processed formats, alignment confidence and RA pitch separation."""
import ast
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT=Path(__file__).resolve().parents[2]
AUD=ROOT/'Audio/EP33'
source=ast.parse((ROOT/'production/cut-lines-ep05.py').read_text(encoding='utf-8'))
function=next(node for node in source.body if isinstance(node,ast.FunctionDef) and node.name=='median_pitch')
scope=dict(np=np,correlate=correlate)
exec(compile(ast.Module(body=[function],type_ignores=[]),'<existing pitch estimator>','exec'),scope)
plan=json.loads((AUD/'timeline.json').read_text(encoding='utf-8'))
issues=[];rows=[]
for who in dict.fromkeys(r['speaker'] for r in plan['lines']):
    audio=[]
    for row in plan['lines']:
        if row['speaker']!=who:continue
        samples,rate=sf.read(AUD/row['file'],dtype='float32')
        if rate!=48000 or samples.ndim!=1:issues.append('Incorrect format '+row['id'])
        if len(samples)!=(row['f1']-row['f0'])*1600:issues.append('Frame length mismatch '+row['id'])
        audio.append(samples)
    rows.append(dict(speaker=who,median_hz=round(scope['median_pitch'](np.concatenate(audio),48000),1)))
ra=[row for row in rows if row['speaker'] in ('KC','Mir','Michael','Wayne','Terry')]
for i,a in enumerate(ra):
    for b in ra[i+1:]:
        if abs(a['median_hz']-b['median_hz'])<8:issues.append('RA pitch overlap '+a['speaker']+' / '+b['speaker'])
scores=json.loads((AUD/'caption-alignment.json').read_text())
if any(row['score']<.68 for row in scores):issues.append('Caption alignment confidence below 0.68')
report=dict(passed=not issues,processed_voice_pitch=rows,alignment=scores,issues=issues,
            listening_review='No subjective listening review performed by assistant')
(AUD/'voice-pitch-verification.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
(AUD/'audio-verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(rows));print('PASS' if not issues else 'FAIL: '+str(len(issues))+' issue(s)')
raise SystemExit(bool(issues))

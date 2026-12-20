"""Measure spoken density, line gaps and creative beat placement."""
import json
import re
import sys
from pathlib import Path
from lint_script import NAMES

timeline=Path(sys.argv[1]);p=json.loads(timeline.read_text(encoding='utf-8'))
fps=p['fps'];duration=(p['end']-1)/fps;issues=[]
words=sum(len(r['text'].split()) for r in p['lines']);wpm=words*60/duration
if duration>75 and wpm<250:issues.append('Rules 7/8, runtime over 75 seconds below 250 WPM')
if duration<=75 and wpm<200:issues.append('Rule 8, below 200 WPM')
for a,b in zip(p['lines'],p['lines'][1:]):
    if b['f0']-a['f1']>18:issues.append('Rule 10a, gap after '+a['id'])
for row in p['lines']:
    if row['f0']<1+5*fps and re.search(r'\b('+NAMES+r')\b',row['text'],re.I):issues.append('Rule 6, early cast name in '+row['id'])
beats=sorted((f,n) for n,f in p['beats'].items() if n.startswith('B') or n=='REHOOK')
for (a,n),(b,m) in zip(beats,beats[1:]):
    if b-a>13*fps:issues.append('Rule 9, beat gap '+n+' to '+m)
rehook=p['beats'].get('REHOOK',0)
if not 25<=(rehook-1)/fps<=35:issues.append('Rule 11, rehook outside 25–35 seconds')
out=Path(__file__).resolve().parents[1]/'blender/renders'/timeline.parent.name/'pacing_report.txt'
lines=[f'Runtime {duration:.3f} seconds',f'Spoken words {words}',f'Measured WPM {wpm:.2f}',*[f'{n} {(f-1)/fps:.3f}s' for f,n in beats],*issues]
lines.append('FAIL: '+str(len(issues))+' issue(s)' if issues else 'PASS')
out.parent.mkdir(parents=True,exist_ok=True);out.write_text('\n'.join(lines)+'\n',encoding='utf-8');print('\n'.join(lines));sys.exit(bool(issues))

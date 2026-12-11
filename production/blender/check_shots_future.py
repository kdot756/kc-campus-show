"""Run the unchanged legacy geometric shot checker for each marker-bound camera."""
import json,runpy,sys
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from qa_v21 import output
scene=bpy.context.scene;shots=json.loads(scene.get('shots','[]'));logs=[];issues=[]
if not shots:issues.append('No shot metadata')
for s in shots:
    if not s.get('subject'):issues.append('Shot lacks subject '+s.get('camera','?'));continue
    scene.camera=bpy.data.objects[s['camera']];scene.camera['shots']=json.dumps([s])
    runpy.run_path(str(HERE/'check_shots.py'),run_name='__main__')
    raw=(HERE/'renders/shots_report.txt').read_text(encoding='utf-8')
    logs.append(raw)
    if 'BAD' in raw or 'Traceback' in raw or '0 shot(s) need fixing' not in raw:issues.append(s['camera'])
from v21_core import report
result=report(output(scene),'shots_report',dict(raw_reports=logs),issues)
if result:raise SystemExit(1)

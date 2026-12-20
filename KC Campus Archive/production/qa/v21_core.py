"""Pure measurement helpers shared by production gates and regression fixtures."""
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = dict(contrast_min=.15, saturation_min=.22, near_white_max=.45,
                mean_luma_min=.30, dialogue_hold_max=75, hook_hold_max=60,
                hook_rotation_min=10., hook_poses_min=3, stakes_cap_height_min=86.,
                lra_min=3., duck_min=6., impact_min=3.)


def thresholds():
    path=Path(__file__).with_name('v21_thresholds.json')
    return {**DEFAULTS, **(json.loads(path.read_text()).get('thresholds',{}) if path.exists() else {})}


def image_metrics(rgb):
    rgb=np.asarray(rgb,dtype=float)
    if rgb.max()>1: rgb=rgb/255.
    y=rgb@np.array([.2126,.7152,.0722])
    hi,lo=rgb.max(axis=-1),rgb.min(axis=-1)
    sat=np.divide(hi-lo,hi,out=np.zeros_like(hi),where=hi>0)
    return dict(contrast=float(y.std()),saturation=float(sat.mean()),
                near_white=float((y>.85).mean()),mean_luma=float(y.mean()))


def color_issues(row,t=None):
    t=t or thresholds(); issues=[]
    for key in ('contrast','saturation','mean_luma'):
        if row[key]<t[key+'_min']: issues.append(key+' below threshold')
    if row['near_white']>t['near_white_max']: issues.append('near-white share above threshold')
    return issues


def bad_runs(samples, maximum):
    runs=[]; start=None; previous=None
    for frame,bad in samples:
        if bad:
            if start is None or previous is None or frame!=previous+1:
                if start is not None and previous-start+1>maximum: runs.append((start,previous))
                start=frame
            previous=frame
        elif start is not None:
            if previous-start+1>maximum: runs.append((start,previous))
            start=previous=None
    if start is not None and previous-start+1>maximum: runs.append((start,previous))
    return runs


def report(folder,stem,data,issues):
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True)
    data={**data,'issues':issues,'passed':not issues}
    (folder/(stem+'.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    end='FAIL: '+str(len(issues))+' issue(s)' if issues else 'PASS'
    (folder/(stem+'.txt')).write_text('\n'.join([json.dumps(data,indent=2),end])+'\n',encoding='utf-8')
    print(end)
    return int(bool(issues))

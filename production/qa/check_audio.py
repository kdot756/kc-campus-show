"""v2.1 encoded audio gate (MP4 or calibration WAV plus timeline.json).
Defaults: -14 LUFS +/-0.5, <=-1.5 dBTP (+0.1 metering tolerance),
LRA >=3 LU, every-line music attenuation >=6 dB, impact delta >=3 LU,
one 0.3-0.6 s hush. Calibrated values/reasons live in v21_thresholds.json.
Chosen LRA minimum 1.05 LU, midway between EP12 packed mix 1.30 LU
and EP32 encoded master 0.80 LU (2026-12-10). All other audio defaults
remain: no source stems exist to calibrate ducking/hush reliably.
Music cannot be separated reliably from a final mix. Isolated pre/post-duck
music stems are mandatory evidence; absent stems FAIL instead of guessing.
"""
import argparse,json,re,subprocess,sys
from pathlib import Path
import numpy as np
import pyloudnorm as pyln
from v21_core import ROOT,thresholds,report
FFMPEG='ffmpeg'

def run(args):
    return subprocess.run([FFMPEG,'-hide_banner','-nostats',*args],capture_output=True,check=True)

def decode(path,channels=1):
    raw=np.frombuffer(run(['-v','error','-i',str(path),'-vn','-ac',str(channels),'-ar','48000','-f','f32le','-']).stdout,dtype='<f4')
    return raw if channels==1 else raw.reshape(-1,channels)

def rms(x):return float(np.sqrt(np.mean(np.square(x,dtype=np.float64)))) if len(x) else 0.
def db(x):return 20*np.log10(max(float(x),1e-12))

def meter(path):
    raw=run(['-i',str(path),'-vn','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-']).stderr.decode(errors='replace')
    data=json.loads(re.findall(r'\{[^{}]+"input_i"[^{}]+\}',raw,re.S)[-1])
    if not all(np.isfinite(float(data[k])) for k in ('input_i','input_tp','input_lra')):raise ValueError('No finite loudness measurement (silent or invalid audio)')
    trace=run(['-loglevel','verbose','-i',str(path),'-vn','-af','ebur128=peak=true','-f','null','-']).stderr.decode(errors='replace')
    moments=[(float(t),float(m)) for t,m in re.findall(r't:/s*([/d.]+).*?/bM:/s*(-?[/d.]+)',trace)]
    return dict(integrated_lufs=float(data['input_i']),true_peak_dbtp=float(data['input_tp']),lra_lu=float(data['input_lra'])),moments

def audit(media,timeline):
    p=json.loads(Path(timeline).read_text(encoding='utf-8'));t=thresholds();issues=[]
    measured,moments=meter(media);result=dict(media=str(media),measured=measured,thresholds=t)
    if abs(measured['integrated_lufs']+14)>.5:issues.append('Integrated loudness outside -14 +/-0.5 LUFS')
    if measured['true_peak_dbtp']>-1.4:issues.append('True peak above -1.5 dBTP (+0.1 tolerance)')
    if measured['lra_lu']<t['lra_min']:issues.append('LRA below threshold')
    meta=p.get('audio_qa',{});base=Path(timeline).parent;ref=mixed=None
    for key in ('music_reference','music_ducked','biggest_reveal_beat','hush'):
        if not meta.get(key):issues.append('Missing audio_qa.'+key)
    if meta.get('music_reference') and meta.get('music_ducked'):
        paths=[base/meta[k] for k in ('music_reference','music_ducked')]
        if all(x.is_file() for x in paths):ref,mixed=map(decode,paths)
        else:issues.append('Music stem evidence missing on disk')
    duck=[]
    if ref is not None:
        duration=(p['end']-1)/p['fps'] if 'end' in p else p['duration']
        if min(len(ref),len(mixed))<round(duration*48000):issues.append('Music stems do not cover the full program')
        for row in p['lines']:
            a=round((row['f0']-1)/p['fps']*48000);b=round((row['f1']-1)/p['fps']*48000)
            r,d=rms(ref[a:b]),rms(mixed[a:b]);atten=db(r)-db(d)
            duck.append(dict(line=row['id'],attenuation_db=atten,reference_rms=r))
            if r<1e-8:issues.append('Unmeasurable music reference '+row['id'])
            elif atten<t['duck_min']-.05:issues.append('Music duck below threshold '+row['id'])
        hush=meta.get('hush',{});start=hush.get('start');end=hush.get('end')
        reveal=p.get('beats',{}).get(meta.get('biggest_reveal_beat'))
        if start is not None and end is not None:
            seconds=end-start;reveal_time=(reveal-1)/p['fps'] if isinstance(reveal,(float,int)) else None
            if not .3<=seconds<=.6:issues.append('Hush duration outside 0.3-0.6 seconds')
            if reveal_time is None or not 0<=reveal_time-end<=.1:issues.append('Hush must end immediately before biggest reveal')
            a,b=round(start*48000),round(end*48000)
            attenuation=db(rms(ref[a:b]))-db(rms(mixed[a:b]));result['hush']=dict(start=start,end=end,attenuation_db=attenuation)
            if rms(ref[a:b])<1e-8 or attenuation<12:issues.append('Hush must dip music by at least 12 dB from reference')
        else:issues.append('Missing hush start/end seconds')
    impacts=[]
    beatmap=p.get('beats',{});names=set(k for k in beatmap if k.upper().startswith('IMPACT_'))
    names.update(meta.get('impact_beats',[]))
    # Recognize legacy semantic impact names too. All future impacts should use IMPACT_*.
    names.update(k for k in beatmap if re.search(r'door_kick|grab|wish|receiver_hit|desk_slam|dome_slam',k,re.I))
    if not names:issues.append('No named impact beats')
    full=decode(media,channels=2) if names else None
    for name in sorted(names):
        frame=beatmap.get(name)
        if not isinstance(frame,(int,float)):issues.append('Unknown impact beat '+name);continue
        time=(frame-1)/p['fps'];before=[m for s,m in moments if max(0,time-1)<=s<time]
        after=[m for s,m in moments if time<=s<=time+.5]
        a,b=round(max(0,time-1)*48000),round(time*48000)
        baseline=float(pyln.Meter(48000).integrated_loudness(full[a:b])) if b-a>=19200 else None
        if baseline is not None and not np.isfinite(baseline):baseline=None
        delta=max(after)-baseline if after and baseline is not None and np.isfinite(baseline) else None
        impacts.append(dict(beat=name,time=time,preceding_second_lufs=baseline,peak_delta_lu=delta))
        if delta is None or delta<t['impact_min']:issues.append('Impact below threshold '+name)
    result.update(music_ducking=duck,impacts=impacts,
                  evidence_note='Stem attenuation verifies the isolated music. It is not inferred from speech in the final mix.')
    return result,issues

def main():
    p=argparse.ArgumentParser();p.add_argument('media');p.add_argument('timeline');p.add_argument('--out');a=p.parse_args()
    folder=a.out or ROOT/'production/blender/renders'/Path(a.timeline).parent.name
    try:data,issues=audit(a.media,a.timeline)
    except Exception as e:data,issues={},['Measurement error: '+str(e)]
    return report(folder,'audio_report',data,issues)
if __name__=='__main__':sys.exit(main())

"""Lock EP33 performances and synthesize its holiday soundtrack."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parents[1]
AUD = ROOT / 'Audio/EP33'
KIT = runpy.run_path(str(ROOT / 'production/mix-ep12.py'))
FPS, RATE, STEP = 30, 48000, 1600


def main():
    rows = json.loads((AUD / 'script-lines.json').read_text(encoding='utf-8'))
    cursor, waves = 1, []
    for row in rows:
        slug = ''.join(c for c in row['speaker'] if c.isalpha())
        filename = row['id'] + '_' + slug + ('_VO' if row['vo'] else '') + '.wav'
        wave, rate = sf.read(AUD / filename, dtype='float32')
        levels = uniform_filter1d(wave*wave, RATE//200)
        voiced = np.where(levels > .0016**2)[0]
        wave = wave[max(0,voiced[0]-350):min(len(wave),voiced[-1]+670)].copy()
        quiet=uniform_filter1d(wave*wave,RATE//200)<.008**2
        edges=np.diff(np.r_[False,quiet,False].astype(int))
        starts,stops=np.where(edges==1)[0],np.where(edges==-1)[0]
        pieces=[];prior=0
        for first,last in zip(starts,stops):
            if last-first>RATE*.22:
                pieces.extend((wave[prior:first],wave[first:first+round(RATE*.09)]));prior=last
        pieces.append(wave[prior:]);wave=np.concatenate(pieces)
        frames = int(np.ceil(len(wave)/STEP))
        wave = np.pad(wave, (0,frames*STEP-len(wave)))
        (AUD / 'locked').mkdir(exist_ok=True)
        sf.write(AUD / 'locked' / filename, wave, RATE, subtype='PCM_16')
        row.update(file='locked/' + filename, f0=cursor, f1=cursor+frames,
                   start=(cursor-1)/FPS, end=(cursor+frames-1)/FPS)
        waves.append(wave)
        cursor += frames + {'L01': 6, 'L08b': 6}.get(row['id'], 0)
    by_id = {r['id']: r for r in rows}
    def at(lid, fraction=0):
        r = by_id[lid]
        return r['f0'] + round((r['f1']-r['f0'])*fraction)
    beats = dict(B0_HOOK=1,B1_STAKES=at('L02'),B2_SHORTCUT=at('L04a'),B3_WRONG=at('L05'),REHOOK=at('L06',.5),B5_ESC1=at('L07'),B5_ESC2=at('L11'),B6_KCMOVE=at('L08a'),B6_VAULT=at('L08b'),B6_RELIEF=at('L09'),B7_TWIST=at('L12'),rewind=at('L01',1),bell=at('L08b',1),lift=at('L08a',.5),portal_close=at('L09'),keys=at('L10a'),drive=at('L10b'))
    end = cursor
    speech = np.zeros((end-1)*STEP, dtype=np.float32)
    music, fx = np.zeros_like(speech), np.zeros_like(speech)
    for row, wave in zip(rows, waves):
        start=(row['f0']-1)*STEP
        speech[start:start+len(wave)] += wave*.86
    mix, note, noise, sweep = (KIT[n] for n in ('mix','note','noise','sweep'))
    duration = len(speech)/RATE
    for i, t in enumerate(np.arange(0, duration-.3, .375)):
        mix(music, note((79,83,86,83,81,79,76,74)[i%8], .24, 16, (1,.2,.1)), t, .13)
        if i%2==0:
            mix(music, note((43,43,48,50)[i//8%4], .32, 12, (1,.25)), t, .17)
        mix(music, noise(.045, 6500, 12000, 18), t, .065)
    def cue(name, sound, gain):
        mix(fx, sound, (beats[name]-1)/FPS, gain)
    cue('rewind', sweep(.18, 1700, 180), .4)
    for pitch in (84,91,96): cue('bell', note(pitch,.6,9,(1,.6,.3)),.28)
    cue('bell', noise(.75, 130, 7500, 4), .3)
    cue('lift', sweep(.17, 150, 1100), .2)
    cue('portal_close', noise(.24, 70, 4500, 9), .5)
    cue('keys', note(98,.12,18,(1,.6,.2)), .16)
    cue('drive', sweep(.8, 80, 400), .32)
    battle_start=at('L06')
    for i in range(48):
        frame=battle_start+i*max(3,(at('L08b')-battle_start)//48)
        mix(fx,sweep(.12,1500,180),(frame-1)/FPS,.16)
    for i in range(2):
        frame=at('L07',.25+i*.35)
        mix(fx,sweep(.17,400,1200),(frame-1)/FPS,.2)
        mix(fx,noise(.12,250,3800,12),(frame+17-1)/FPS,.32)
    for frame in range(1,at('L01',1),12):
        mix(fx,sweep(.12,1500,180),(frame-1)/FPS,.14)
    bed=music*.36+fx*.65
    signal=speech+bed
    gain=min(1.,.93/max(.01,float(np.abs(signal).max())))
    for name,data in (('mix',signal),('bed',bed)):
        sf.write(AUD/f'EP33-{name}.wav',data*gain,RATE,subtype='PCM_16')
    plan=dict(fps=FPS,duration=duration,end=end,lines=rows,beats=beats,dialogue_gain=.86*gain)
    (AUD/'timeline.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False),encoding='utf-8')
    print(f'{duration:.2f} seconds, {end-1} frames')


if __name__=='__main__':
    main()

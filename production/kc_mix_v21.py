"""Shared v2.1 mix helper for EP34+ (new file, Dec 2026).
Locks line takes to frames, synthesizes the music bed + effects, writes the isolated
music stems before/after ducking (audio QA evidence), the hush before the reveal,
script-lines.json, EPNN-mix.wav, EPNN-bed.wav and timeline.json."""
import json, re, runpy
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parents[1]
KIT = runpy.run_path(str(ROOT / 'production/mix-ep12.py'))
FPS, RATE, STEP = 30, 48000, 1600
mix, note, noise, sweep = (KIT[n] for n in ('mix', 'note', 'noise', 'sweep'))


def script_rows(script):
    text = Path(script).read_text(encoding='utf-8')
    sheet = text.split('## Voice sheet', 1)[1].split('\n## ', 1)[0]
    rows = []
    for l in sheet.splitlines():
        m = re.match(r"^(L\d+\w?)\s+([A-Za-z.]+(?: [A-Za-z.]+)?)(\s*\(VO\))?:\s*(.+)$", l.strip())
        if m: rows.append(dict(id=m[1], speaker=m[2], vo=bool(m[3]), text=m[4].strip()))
    table = {}
    for l in text.split('## Voice sheet', 1)[0].splitlines():
        f = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(f) >= 6 and re.fullmatch(r'L\d+\w?', f[0]): table[f[0]] = dict(zone=f[1], action=f[5])
    for r in rows: r.update(table.get(r['id'], dict(zone='', action='')))
    return rows


def lock(rows, aud, gaps, default_gap=4):
    cursor, waves = 1, []
    for row in rows:
        slug = ''.join(c for c in row['speaker'] if c.isalpha())
        filename = row['id'] + '_' + slug + ('_VO' if row['vo'] else '') + '.wav'
        wave, rate = sf.read(aud / filename, dtype='float32')
        assert rate == RATE, filename
        levels = uniform_filter1d(wave * wave, RATE // 200)
        voiced = np.where(levels > .0016 ** 2)[0]
        wave = wave[max(0, voiced[0] - 350):min(len(wave), voiced[-1] + 670)].copy()
        quiet = uniform_filter1d(wave * wave, RATE // 200) < .008 ** 2
        edges = np.diff(np.r_[False, quiet, False].astype(int))
        starts, stops = np.where(edges == 1)[0], np.where(edges == -1)[0]
        pieces = []; prior = 0
        for first, last in zip(starts, stops):
            if last - first > RATE * .22:
                pieces.extend((wave[prior:first], wave[first:first + round(RATE * .09)])); prior = last
        pieces.append(wave[prior:]); wave = np.concatenate(pieces)
        frames = int(np.ceil(len(wave) / STEP))
        wave = np.pad(wave, (0, frames * STEP - len(wave)))
        (aud / 'locked').mkdir(exist_ok=True)
        sf.write(aud / 'locked' / filename, wave, RATE, subtype='PCM_16')
        row.update(file='locked/' + filename, f0=cursor, f1=cursor + frames,
                   start=(cursor - 1) / FPS, end=(cursor + frames - 1) / FPS)
        waves.append(wave)
        cursor += frames + gaps.get(row['id'], default_gap)
    return cursor, waves


def music_bed(n, sections):
    """sections: list of (t0, t1, style) in seconds. Returns the unducked music."""
    out = np.zeros(n, dtype=np.float32)
    for t0, t1, style in sections:
        if style == 'celesta':
            for i, t in enumerate(np.arange(t0, t1 - .2, .375)):
                mix(out, note((79, 83, 86, 83, 81, 79, 76, 74)[i % 8], .3, 10, (1, .25, .1)), t, .13)
                if i % 2 == 0: mix(out, note((43, 43, 48, 50)[i // 8 % 4], .4, 8, (1, .25)), t, .17)
                if i % 4 == 2: mix(out, noise(.05, 6500, 12000, 18), t, .05)
        elif style == 'chase':
            for i, t in enumerate(np.arange(t0, t1 - .1, .1875)):
                if i % 4 == 0: mix(out, note(36, .2, 18, (1, .5, .2)), t, .32)
                if i % 4 == 2: mix(out, noise(.08, 180, 3200, 30), t, .22)
                mix(out, noise(.03, 7000, 14000, 40), t, .05)
                mix(out, note((72, 74, 76, 79, 76, 74, 72, 67)[i % 8], .16, 16, (1, .3)), t, .10)
                if i % 8 == 0: mix(out, note((48, 46, 44, 46)[i // 8 % 4], .7, 4, (1, .4, .2)), t, .16)
        elif style == 'tense':
            for i, t in enumerate(np.arange(t0, t1 - .2, .25)):
                mix(out, note((50, 51)[i // 4 % 2], .26, 9, (1, .4, .3)), t, .14)
                if i % 4 == 0: mix(out, note(38, .5, 5, (1, .5)), t, .2)
                mix(out, noise(.03, 5000, 11000, 40), t, .04)
        elif style == 'wonder':
            for i, t in enumerate(np.arange(t0, t1 - .3, .5)):
                for p in ((72, 76, 79), (74, 77, 81), (71, 74, 79), (72, 76, 84))[i // 2 % 4]:
                    mix(out, note(p, .9, 3, (1, .2)), t, .07)
                mix(out, note((96, 91, 88, 93)[i % 4], .35, 7, (1, .5, .3)), t, .06)
        elif style == 'hero':
            for i, t in enumerate(np.arange(t0, t1 - .1, .25)):
                mix(out, note((60, 64, 67, 72, 67, 64)[i % 6], .22, 12, (1, .35, .15)), t, .12)
                if i % 2 == 0: mix(out, note(36 + (0, 5, 7, 5)[i // 4 % 4], .3, 10, (1, .5)), t, .26)
                if i % 4 == 2: mix(out, noise(.1, 150, 2800, 22), t, .2)
    return out


def write(ep, aud, rows, waves, end, beats, sections, fx_cues, *, reveal_beat, impact_beats, hush_line, ambience=None, fx_duck=1.0):
    """fx_cues: list of (frame, signal, gain). Hush = gap after hush_line, ending at reveal beat."""
    n = (end - 1) * STEP
    speech = np.zeros(n, dtype=np.float32)
    for row, wave in zip(rows, waves):
        s = (row['f0'] - 1) * STEP
        speech[s:s + len(wave)] += wave * .86
    music = music_bed(n, sections)
    env = np.ones(n, dtype=np.float32)
    ramp = round(.04 * RATE)
    for row in rows:
        a, b = (row['f0'] - 1) * STEP, (row['f1'] - 1) * STEP
        env[a:b] = np.minimum(env[a:b], .28)
        env[max(0, a - ramp):a] = np.minimum(env[max(0, a - ramp):a], np.linspace(1, .28, a - max(0, a - ramp)))
        env[b:b + ramp] = np.minimum(env[b:b + ramp], np.linspace(.28, 1, len(env[b:b + ramp])))
    hr = next(r for r in rows if r['id'] == hush_line)
    hush_start_f, hush_end_f = hr['f1'], beats[reveal_beat]
    ha, hb = (hush_start_f - 1) * STEP, (hush_end_f - 1) * STEP
    env[ha:hb] = .01
    ducked = music * env
    fx = np.zeros(n, dtype=np.float32)
    for frame, sound, gain in fx_cues:
        mix(fx, sound, (frame - 1) / FPS, gain)
    fx[ha:hb] *= .02  # the hush is silent apart from dialogue tails
    if fx_duck < 1:  # keep dialogue on top: SFX dip under speech (env is .28 under lines -> map to fx_duck)
        fx *= fx_duck + (1 - fx_duck) * np.clip((env - .28) / .72, 0, 1)
    if ambience is not None:  # room/street/crowd bed (kc_sfx_plus), ducked like the music, never silent
        amb = np.zeros(n, dtype=np.float32); amb[:min(n, len(ambience))] = ambience[:n]
        amb[ha:hb] *= .3
        fx += amb * (.55 + .45 * np.clip((env - .28) / .72, 0, 1))
    bed = ducked * .42 + fx * .7
    signal = speech + bed
    gain = min(1., .93 / max(.01, float(np.abs(signal).max())))
    sf.write(aud / f'{ep}-mix.wav', signal * gain, RATE, subtype='PCM_16')
    sf.write(aud / f'{ep}-bed.wav', bed * gain, RATE, subtype='PCM_16')
    # Isolated music evidence (no speech/fx), same gain, aligned to program frame 1.
    sf.write(aud / 'music-reference.wav', music * .42 * gain, RATE, subtype='FLOAT')
    sf.write(aud / 'music-ducked.wav', ducked * .42 * gain, RATE, subtype='FLOAT')
    duration = n / RATE
    plan = dict(fps=FPS, duration=duration, end=end, lines=rows, beats=beats, dialogue_gain=.86 * gain,
                audio_qa=dict(music_reference='music-reference.wav', music_ducked='music-ducked.wav',
                              biggest_reveal_beat=reveal_beat,
                              hush=dict(start=(hush_start_f - 1) / FPS, end=(hush_end_f - 1) / FPS),
                              impact_beats=impact_beats))
    (aud / 'timeline.json').write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding='utf-8')
    (aud / 'script-lines.json').write_text(json.dumps([{k: r[k] for k in ('id', 'speaker', 'vo', 'text', 'action', 'zone')} for r in rows], indent=2, ensure_ascii=False), encoding='utf-8')
    words = sum(len(r['text'].split()) for r in rows)
    print(f'{duration:.2f} seconds, {end - 1} frames, {words} words, {words * 60 / duration:.1f} WPM')
    for k, v in sorted(beats.items(), key=lambda kv: kv[1]): print(f'  {k:14s} f{v:5d} {(v - 1) / FPS:6.2f}s')


def _add(*parts):
    n = max(len(p) for p in parts); out = np.zeros(n, dtype=np.float32)
    for p in parts: out[:len(p)] += p
    return out
def boom(): return _add(noise(.7, 35, 2600, 5), note(31, .8, 4, (1, .6, .3)) * .9)
def flash(): return _add(sweep(.25, 3000, 300) * .7, noise(.35, 1500, 12000, 9))
def whoosh(): return sweep(.35, 200, 1400)
def thud(): return _add(noise(.35, 40, 900, 10), note(36, .35, 9, (1, .5)) * .8)
def jingle(): return _add(*(note(p, .5, 6, (1, .6, .4)) * .5 for p in (96, 100, 103)), noise(.4, 5000, 12000, 8) * .4)

"""Lock EP45 (Never Say 'On Foe Nem' 3 Times In The Mirror) and synthesize its soundtrack (v2.1 audio evidence). Structure follows mix-ep44.py.
The rap beat is an original drill pattern synthesized here: no samples, no existing song."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP45'
SCRIPT = ROOT / 'Scripts/ep45_never_say_on_foe_nem_three_times_KC.md'
GAPS = {'L01': 3, 'L02': 3, 'L02b': 3, 'L03': 5, 'L03b': 5, 'L04': 13, 'L05': 4, 'L05b': 14, 'L06': 4, 'L06b': 6, 'L07': 15, 'L07b': 3, 'L08': 6,
        'L09': 3, 'L09b': 6, 'L10': 3, 'L10b': 3, 'L10c': 4, 'L11': 13, 'L11b': 16, 'L12': 3, 'L12b': 4}
RATE = X.RATE


def safe(fn):
    """kc_sfx_plus beds trip on float rounding for some lengths (shared helper, left unedited): try a nearby length, trim."""
    def g(n):
        for m in range(n, n + 4):
            try: return fn(m)[:n]
            except ValueError: pass
        raise ValueError(n)
    return g
wind, street, crowd = safe(X.night_wind), safe(X.street), safe(X.crowd)


def put(buf, x, t, g=1.):
    i = int(t * RATE); n = min(len(x), len(buf) - i)
    if n > 0 and i >= 0: buf[i:i + n] += x[:n] * g


def sub(note, d, slide=None, seed=0):
    """808: a saturated sine that can glide to a second note"""
    t = X._t(d); f = 440 * 2 ** ((note - 69) / 12); f1 = f if slide is None else 440 * 2 ** ((slide - 69) / 12)
    k = 1 / (1 + np.exp(-(t - d * .55) * 40)); fr = f * (f1 / f) ** k + 90 * np.exp(-t * 45)
    x = np.tanh(2.4 * np.sin(2 * np.pi * np.cumsum(fr) / RATE)) * np.minimum(1, (d - t) / .04).clip(0, 1) * np.exp(-t * .9)
    return x.astype(np.float32)


def bell(note, d=.9):
    t = X._t(d); f = 440 * 2 ** ((note - 69) / 12)
    return (sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1., 4), (2.0, .35, 7), (3.01, .18, 11), (5.4, .07, 18)))).astype(np.float32)


def beat(d, bpm=142., intro=0, seed=3):
    """original half-time drill loop: sliding 808, rim on the 3, rolling triplet hats, a cold bell figure in F minor"""
    buf = np.zeros(int(d * RATE) + RATE, np.float32); s = 60 / bpm / 4; g = np.random.default_rng(seed)
    bass = [(0, 29, 3, None), (6, 29, 2, None), (10, 32, 4, 27), (16, 27, 3, None), (22, 25, 3, None), (26, 25, 4, 32)]
    mel = [(0, 77), (3, 72), (6, 80), (9, 79), (12, 72), (16, 75), (19, 72), (22, 77), (25, 73), (28, 72)]
    kick = X.impact(.7, 5); n = int(d / s) + 1
    for i in range(n):
        t = i * s; b = i % 32
        for p, m in mel:
            if b == p: put(buf, bell(m), t, .17); put(buf, bell(m), t + s * 3, .05)
        if i < intro: continue
        for p, m, l, sl in bass:
            if b == p: put(buf, sub(m, l * s * 1.15, sl), t, .42)
        if b in (0, 6, 10, 16, 22, 26): put(buf, kick, t, .22)
        if b in (8, 24): put(buf, X._bp(X._n(.16, i), 900, 7000) * np.exp(-X._t(.16) * 26), t, .55); put(buf, X.hit(i), t, .10)
        if b % 4 in (0, 3) or b % 8 == 6: put(buf, X._hp(X._n(.05, 70 + i), 7500) * np.exp(-X._t(.05) * 75), t, .16 * g.uniform(.7, 1))
        if b in (12, 28):
            for k in range(6): put(buf, X._hp(X._n(.04, 90 + k), 8000) * np.exp(-X._t(.04) * 95), t + k * s * 2 / 3, .07 + .015 * k)
    buf = buf[:int(d * RATE)]; f = int(.03 * RATE); buf[-f:] *= np.linspace(1, 0, f)
    return X._norm(np.tanh(buf * 1.1), .9)


def ring(d=.8, seed=0):
    t = X._t(d); trem = (np.sin(2 * np.pi * 22 * t) > 0) * .8 + .2
    return X._norm(((np.sin(2 * np.pi * 1320 * t) + .7 * np.sin(2 * np.pi * 1660 * t)) * trem * np.minimum(1, (d - t) * 12)).astype(np.float32), .5)


def alarm(d=1.6, f=700, seed=0):
    t = X._t(d); x = np.sign(np.sin(2 * np.pi * np.cumsum(f + 260 * (np.sin(2 * np.pi * 2.6 * t + seed) > 0)) / RATE))
    return X._norm(X._lp((x * np.minimum(1, (d - t) * 5)).astype(np.float32), 2600), .4)


def paper(d=.35, seed=0): return X._norm(X._bp(X._n(d, seed), 2200, 9000) * np.exp(-X._t(d) * 8) * (1 + .6 * np.sin(2 * np.pi * 31 * X._t(d))), .4)


def main():
    rows = K.script_rows(SCRIPT)
    end, waves = K.lock(rows, AUD, GAPS, default_gap=4)
    end += 27  # the reflection winks, the ground shakes, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    dip = at('L03') - 6; call = at('L03b') - 16
    s1, s2, s3 = at('L04', .44), at('L04', .62), at('L04', .80)   # retimed to the spoken words after captions run (see SAY)
    if SAY: s1, s2, s3 = (at('L04') + k for k in SAY)
    quake = at('L04', 1); steam = at('L05', 1) - 10; reveal = at('L05b', 1) + 2
    drop = at('L06') - 3; flick = at('L06b', .55)
    spin = at('L07', .30); throw = at('L07', 1) - 5; cart = throw + 11
    lift = at('L07b', .12); let = at('L08', .16); toss = at('L08', .52)
    slam = at('L09b', .16); phone = at('L10') - 8; shadow = at('L10b', .5)
    slide = at('L11', .18); vault = at('L11', .58); plug = at('L11', 1) + 6
    wave = at('L11b', .20); pop = at('L11b', 1) - 2
    wink = at('L13', 1) + 4; shake = at('L13', 1) + 12
    beats = dict(B0_HOOK=1, B1_LOUNGE=at('L02'), B1_STAKES=at('L02b'), B2_PLANT=at('L03'), B2_MOM=at('L03b'), B3_MIRROR=at('L04'), B3_NOTHING=at('L05'),
                 REHOOK=drop, B4_WIG=at('L06b'), B4_SPIN=at('L07'), B5_LIFT=at('L07b'), B5_BOSS=at('L08'), B6_VIDEO=at('L09'), B6_HOOD=at('L09b'),
                 B7_CALL=at('L10'), B7_SPEAKER=at('L10c'), B8_KCMOVE=at('L11'), B9_MOM=at('L11b'), B10_SWEET=at('L12'), B11_TWIST=at('L13'),
                 DIP=dip, RING1=call, SAY1=s1, SAY2=s2, SAY3=s3, IMPACT_QUAKE=quake, STEAM=steam, REVEAL=reveal, IMPACT_DROP=drop, FLICK=flick, SPIN=spin,
                 IMPACT_THROW=throw, IMPACT_CART=cart, LIFT=lift, LETGO=let, TOSS=toss, IMPACT_SLAM=slam, RING2=phone, SHADOW=shadow, SLIDE=slide, VAULT=vault,
                 IMPACT_PLUG=plug, IMPACT_WAVE=wave, POP=pop, WINK=wink, SHAKE=shake, rewind=at('L01', 1), hook_hit=6)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30; T = lambda f: (f - 1) / 30
    sections = [(0, S('L02'), 'chase'), (S('L03', .1), S('L03b'), 'tense'), (S('L03b'), S('L04'), 'celesta'), (S('L04'), T(quake), 'tense'), (S('L05'), S('L05b'), 'celesta'),
                (S('L05b'), T(drop) - .25, 'tense'), (S('L07'), S('L07b'), 'chase'), (S('L07b'), S('L08'), 'tense'), (S('L10'), S('L11'), 'tense'),
                (S('L11'), T(plug), 'hero'), (S('L12'), T(at('L13')), 'celesta'), (T(at('L13')), T(shake), 'tense'), (T(shake), E, 'chase')]
    speaker = lambda x: X._norm(X._bp(x, 220, 3400), .8)     # the same beat out of Mir's little speaker
    fx = [(6, K.boom(), .9), (9, K.flash(), .4), (beats['rewind'], K.sweep(.18, 1700, 180), .4), (quake, K.boom(), .9), (reveal, K.sweep(.4, 200, 60), .5),
          (drop, K.boom(), 1.0), (drop, K.flash(), .5), (throw, K.flash(), .5), (cart, K.boom(), .7), (lift, K.sweep(.22, 180, 700), .4), (let, K.thud(), .7),
          (toss, K.sweep(.2, 400, 1600), .35), (slam, K.thud(), .7), (plug, K.flash(), .6), (wave, K.boom(), 1.0), (wave, K.flash(), .7), (pop, K.jingle(), .6),
          (wink, K.jingle(), .35), (shake, K.boom(), .9), (end - 10, K.flash(), .5)]
    fx += [(1, X.crash(1), .7), (5, X.impact(2.0, 2), .8), (at('L01', .30), X.whoosh(.5, 200, 2600, 4), .5), (at('L01', .62), X.impact(1.0, 5), .35),
           (at('L02'), speaker(beat((dip - at('L02')) / 30)), .55), (dip, K.sweep(.5, 900, 120), .5),
           (call, ring(.8), .6), (at('L03b', .05), X.whoosh(.25, 300, 2600, 6), .4),
           (s1, X.impact(1.0, 7), .35), (s2, X.impact(1.3, 8), .5), (s3, X.impact(1.8, 9), .7), (s1, X.zap(1), .25), (s2, X.zap(2), .35), (s3, X.zap(3), .5),
           (quake, X.crash(10), .6), (quake - 14, X.riser(.5, 11), .5), (at('L05', .8), X.door(12), .5), (reveal, X.footstep(True, seed=13), .9), (reveal + 8, X.footstep(True, seed=14), 1.),
           (drop - 14, X.riser(.45, 15), .5), (drop, X.impact(2.2, 16), .95), (drop, beat((at('L06b', .5) - drop) / 30), .5),
           (flick, X.hit(17), .4), (flick + 5, X.riser(.35, 18), .35), (throw - 2, X.whoosh(.6, 150, 3200, 19), .8), (cart, X.impact(1.8, 20), .9), (cart, X.crash(21), .7), (cart + 4, X.crash(22), .35),
           (lift, X.whoosh(.35, 150, 1500, 23), .5), (let + 3, X.impact(1.2, 24), .6), (toss + 12, X.hit(25), .4),
           (at('L09') - 8, beat((phone - at('L09') + 8) / 30, intro=0, seed=5), .85), (slam, X.impact(1.6, 26), .8),
           (phone, ring(.7), .6), (at('L10b') - 2, X.whoosh(.25, 300, 2800, 27), .35), (shadow, K.sweep(.5, 160, 70), .6),
           (at('L10c', .8), X.whoosh(.25, 300, 2800, 28), .3), (slide, X.whoosh(.5, 200, 3000, 29), .7), (slide + 4, X.whoosh(.4, 900, 4200, 30), .5), (vault, X.whoosh(.45, 250, 3000, 31), .7),
           (plug, X.impact(1.4, 32), .8), (plug, X.zap(33), .6), (plug + 3, X.riser(.45, 34), .6),
           (wave, X.impact(2.4, 35), 1.0), (wave + 2, X.crash(36), .6), (wave + 4, X.whoosh(1.0, 90, 2600, 37), .8), (pop, X.hit(38), .5),
           (shake, X.impact(2.0, 39), .8), (shake, X.crash(40), .5), (end - 7, X.riser(.25, 41), .3)]
    for i, f in enumerate(range(spin, throw, 5)): fx.append((f, X.whoosh(.22, 200 + 60 * i, 2400 + 200 * i, 50 + i), .45 + .04 * i))          # helicopter
    for i, f in enumerate(range(at('L09'), at('L10') - 6, 17)): fx.append((f, paper(.35, i), .22))
    for i in range(3): fx.append((wave + 6 + 5 * i, alarm(1.7 - .2 * i, 620 + 130 * i, i), .16))
    for i, f in enumerate(range(at('L11'), plug - 4, 5)): fx.append((f, X.footstep(True, seed=100 + i), .35))
    amb = X.bed((end - 1) * K.STEP, [(0, E, X.room_tone, .8), (S('L04'), S('L09'), street, .05), (S('L09'), S('L12'), street, .2), (S('L09'), E, wind, .25), (S('L09'), S('L10'), crowd, .12)])
    K.write('EP45', AUD, rows, waves, end, beats, sections, fx, reveal_beat='B8_KCMOVE',
            impact_beats=[k for k in beats if k.startswith('IMPACT')], hush_line='L11', ambience=amb, fx_duck=.6)
    for r in rows: print(r['id'], r['f0'], r['f1'], round((r['f1'] - r['f0']) / 30, 2))
    print('END', end, round((end - 1) / 30, 2))


SAY = (70, 101, 140)  # frames into L04 where each 'nem' lands (word-times.json)
if __name__ == '__main__':
    main()
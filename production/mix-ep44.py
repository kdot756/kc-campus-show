"""Lock EP44 (Wayne Stole From The Charity Bucket) and synthesize its soundtrack (v2.1 audio evidence). Structure follows mix-ep43.py."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP44'
SCRIPT = ROOT / 'Scripts/ep44_wayne_stole_from_the_charity_bucket_KC.md'
GAPS = {'L01': 4, 'L02': 6, 'L02b': 4, 'L03': 5, 'L03b': 12, 'L04': 3, 'L04b': 3, 'L05': 3, 'L05b': 6, 'L05c': 14, 'L06': 5, 'L06b': 16, 'L07': 6,
        'L07b': 6, 'L08': 5, 'L08b': 5, 'L09': 5, 'L09b': 28, 'L10': 15, 'L11': 28, 'L12': 6, 'L12b': 8}


def safe(fn):
    """kc_sfx_plus beds trip on float rounding for some lengths (shared helper, left unedited): try a nearby length, trim."""
    def g(n):
        for m in range(n, n + 4):
            try: return fn(m)[:n]
            except ValueError: pass
        raise ValueError(n)
    return g
wind, street, crowd = safe(X.night_wind), safe(X.street), safe(X.crowd)


def bell(f0=1850., d=.5, seed=0):
    """one strike of a brass hand bell: inharmonic partials over a click"""
    t = X._t(d); g = np.random.default_rng(seed); f0 = f0 * (1 + g.uniform(-.012, .012))
    x = sum(a * np.sin(2 * np.pi * f0 * r * t + g.uniform(0, 6)) * np.exp(-t * k) for r, a, k in ((1, 1., 7), (2.04, .55, 10), (2.76, .4, 13), (4.1, .22, 18)))
    c = X._hp(X._n(d, seed), 4000) * np.exp(-t * 160) * .3
    return X._norm((x + c).astype(np.float32), .6)


def gong(f0=98., d=3.2, seed=1):
    """the tank's giant bell"""
    t = X._t(d); g = np.random.default_rng(seed)
    x = sum(a * np.sin(2 * np.pi * f0 * r * t + g.uniform(0, 6)) * np.exp(-t * k) for r, a, k in ((.5, .8, 1.1), (1, 1., 1.4), (1.19, .55, 1.8), (2, .5, 2.4), (2.74, .35, 3.2), (5.3, .2, 6)))
    return X._norm(X._room(X._add(x.astype(np.float32), X.impact(1.6, seed) * .9), .35, .08), .95)


def coin(seed=0, d=.22):
    t = X._t(d); g = np.random.default_rng(900 + seed); f = g.uniform(3600, 5600)
    return X._norm((np.sin(2 * np.pi * f * t) * np.exp(-t * 22) + .6 * np.sin(2 * np.pi * f * 1.47 * t) * np.exp(-t * 30)).astype(np.float32), .45)


def main():
    rows = K.script_rows(SCRIPT)
    end, waves = K.lock(rows, AUD, GAPS, default_gap=4)
    end += 42  # the army turns, Wayne runs at the lens, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    drop = at('L02b', .60)               # KC's coin: "Money goes in, the bell stops"
    again = at('L02b', 1) - 6            # ...and starts again
    grab = at('L03b', .86)
    burst = at('L06b', .36)              # the coat gives up
    rings = at('L08', .12); flip = at('L08', .30)
    big = at('L09b', 1) + 5              # the giant bell
    wall = big + 7                       # the lounge wall goes
    snatch = at('L10', .84)
    dunk = at('L11', .86)
    hat = at('L12', .62)
    beats = dict(B0_HOOK=1, B1_MALL=at('L02'), B1_STAKES=at('L02b'), B2_SHOP=at('L03'), B3_THEFT=at('L03b'), B3_DRIFT=at('L04'), B4_BUCKET=at('L05c'),
                 REHOOK=burst, B5_ARMY=at('L07'), B5_WINDOW=at('L07b'), B6_RINGS=at('L08'), B6_GIFT=at('L08b'), B7_DEAN=at('L09'), B7_BIGONE=at('L09b'),
                 B8_IDEA=at('L10'), B9_KCMOVE=at('L11'), B10_SHORT=at('L12'), B11_TWIST=at('L13'),
                 COIN=drop, BELL_AGAIN=again, GRAB=grab, SLEEVE=at('L05c', .80), PICKUP=at('L06', .20), IMPACT_BURST=burst, IMPACT_RINGS=rings, IMPACT_COUCH=flip,
                 IMPACT_BIG=big, IMPACT_WALL=wall, SNATCH=snatch, IMPACT_DUNK=dunk, HAT=hat, MISSING=at('L13', .45), RUN=at('L13', 1) + 8,
                 rewind=at('L01', 1), hook_hit=6)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30
    T = lambda f: (f - 1) / 30
    sections = [(0, S('L02'), 'chase'), (S('L02'), S('L03b'), 'celesta'), (S('L03b'), S('L04'), 'tense'), (S('L04'), S('L05c'), 'celesta'), (S('L05c'), T(burst), 'tense'),
                (T(burst), S('L07b', 1), 'chase'), (S('L08'), S('L09b'), 'chase'), (S('L09b'), S('L10'), 'tense'), (S('L10'), S('L10', 1), 'tense'),
                (S('L11'), T(dunk), 'hero'), (S('L12'), S('L13', .45), 'celesta'), (T(beats['RUN']), E, 'chase')]
    fx = [(6, K.boom(), .9), (9, K.flash(), .4), (beats['rewind'], K.sweep(.18, 1700, 180), .4),
          (drop, K.flash(), .25), (grab, K.sweep(.2, 500, 1800), .4), (beats['PICKUP'], K.sweep(.16, 700, 1500), .25),
          (burst, K.flash(), .7), (burst, K.jingle(), .6), (at('L07'), K.boom(), .9), (rings, K.flash(), .6), (flip, K.boom(), .7), (flip + 24, K.thud(), .8),
          (wall, K.boom(), 1.0), (wall + 2, K.flash(), .6), (snatch, K.sweep(.16, 600, 1500), .35), (dunk, K.boom(), 1.0), (dunk, K.flash(), .5),
          (hat, K.thud(), .3), (hat, K.jingle(), .35), (beats['MISSING'], K.sweep(.3, 1200, 250), .45), (beats['RUN'], K.boom(), .6), (end - 10, K.flash(), .5)]
    fx += [(1, X.crash(1), .75), (5, X.impact(2.0, 2), .8), (3, gong(98, 2.2, 3), .5), (at('L01', .45), X.whoosh(.5, 200, 2600, 4), .5), (at('L01', .62), X.impact(1.0, 5), .35),
           (at('L03', .30), X.whoosh(.28, 300, 3000, 6), .4), (at('L03', .60), X.whoosh(.28, 300, 3000, 7), .4), (grab + 3, X.whoosh(.4, 250, 2800, 8), .5),
           (at('L04') - 10, X.door(9), .5), (burst - 14, X.riser(.5, 10), .5), (burst, X.impact(1.6, 11), .8), (burst + 3, X.crash(12), .35),
           (at('L07') - 10, X.riser(.35, 13), .4), (at('L07'), X.hit(14), .75), (rings, X.crash(15), .8), (flip, X.whoosh(.6, 120, 1800, 16), .7), (flip + 24, X.impact(1.8, 17), .8),
           (big - 14, X.whoosh(.5, 100, 900, 18), .6), (big, gong(82, 3.4, 19), 1.0), (wall, X.crash(20), .95), (wall, X.impact(2.0, 21), .95),
           (snatch, X.whoosh(.3, 300, 2600, 22), .45), (at('L11') + 1, X.whoosh(.5, 150, 2600, 23), .7), (dunk - 22, X.whoosh(.7, 150, 3200, 24), .8), (dunk, X.impact(2.0, 25), 1.0), (dunk + 1, gong(147, 1.0, 26), .35),
           (beats['RUN'], X.whoosh(.4, 200, 2600, 27), .6), (end - 7, X.riser(.25, 28), .3)]
    # hand bells: a busy two-hand jangle while anybody is ringing, and it stops DEAD when money goes in
    def ringing(a, b, g, step=4, f0=1850., n=1):
        for i, f in enumerate(range(a, b, step)):
            for k in range(n): fx.append((f + k, bell(f0 * (1, 1.19, .84)[(i + k) % 3], .34, seed=i % 9 + 10 * k), g * (1. if i % 2 else .75)))
    ringing(1, at('L02') - 4, .16, 3, n=2); ringing(at('L02'), drop, .13); ringing(again, at('L03') + 8, .2)
    ringing(at('L03b'), at('L03b', .16), .12); ringing(burst + 8, at('L07') - 4, .14, 4, 1500.); ringing(at('L07'), at('L07b', 1), .13, 3, n=2)
    ringing(at('L08'), at('L09'), .16, 3, n=2); ringing(at('L09b'), big - 8, .14, 3, n=2); ringing(at('L11'), dunk - 1, .2, 3, n=2)      # silence after the dunk
    ringing(hat + 6, at('L12b'), .16, 5); ringing(at('L13'), beats['MISSING'], .2); ringing(beats['RUN'], end, .22, 3, n=2)
    for f, n, g in ((8, 16, .3), (drop, 2, .55), (grab, 5, .4), (at('L04'), 9, .22), (beats['SLEEVE'], 4, .5), (burst, 46, .34), (snatch, 6, .35), (dunk, 14, .4), (beats['RUN'], 6, .2)):
        rnd = np.random.default_rng(f)
        for i in range(n): fx.append((f + int(rnd.integers(0, 4 + n)), coin(i % 23), g * float(rnd.uniform(.5, 1.))))
    for i, f in enumerate(range(4, at('L02') - 4, 6)): fx.append((f, X.footstep(i % 2 == 0, seed=50 + i), .28))
    for i, f in enumerate(range(at('L07'), at('L07b'), 15)): fx.append((f, X.impact(.8, 60 + i), .3))                     # marching boots
    for i, f in enumerate(range(at('L11'), dunk - 22, 5)): fx.append((f, X.footstep(True, seed=100 + i), .4))
    for i, f in enumerate(range(rings, at('L08b', 1), 13)): fx.append((f, gong(220 + 20 * (i % 3), .9, 70 + i), .22))      # the sound rings hum
    for i, f in enumerate(range(beats['RUN'], end, 5)): fx.append((f, X.footstep(i % 2 == 0, seed=150 + i), .35))
    amb = X.bed((end - 1) * K.STEP, [(0, E, X.room_tone, .8), (S('L02'), S('L04'), crowd, .22), (S('L04'), T(burst), street, .1), (S('L07'), S('L07b'), wind, .3), (S('L09b'), S('L10'), wind, .3), (S('L11'), S('L13'), wind, .28), (S('L13'), E, crowd, .2)])
    K.write('EP44', AUD, rows, waves, end, beats, sections, fx, reveal_beat='B9_KCMOVE',
            impact_beats=[k for k in beats if k.startswith('IMPACT')], hush_line='L10', ambience=amb, fx_duck=.6)
    for r in rows: print(r['id'], r['f0'], r['f1'], round((r['f1'] - r['f0']) / 30, 2))
    print('END', end, round((end - 1) / 30, 2))


if __name__ == '__main__':
    main()
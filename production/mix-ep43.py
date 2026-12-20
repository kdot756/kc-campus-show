"""Lock EP43 (Never Wear Mrs. Claus's Ugly Sweaters) and synthesize its soundtrack (v2.1 audio evidence). Structure follows mix-ep39.py."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP43'
SCRIPT = ROOT / 'Scripts/ep43_never_wear_mrs_claus_ugly_sweaters_KC.md'
GAPS = {'L01': 4, 'L02': 3, 'L02b': 5, 'L03': 3, 'L03b': 5, 'L04': 3, 'L04b': 8, 'L05': 4, 'L05b': 10, 'L06': 8, 'L06b': 17, 'L07': 12,
        'L07b': 6, 'L08': 4, 'L08c': 6, 'L09': 8, 'L09b': 6, 'L10': 5, 'L10b': 17, 'L11': 18, 'L11b': 8, 'L12': 5}


def safe(fn):
    """kc_sfx_plus beds trip on float rounding for some lengths (shared helper, left unedited): try a nearby length, trim."""
    def g(n):
        for m in range(n, n + 4):
            try: return fn(m)[:n]
            except ValueError: pass
        raise ValueError(n)
    return g
wind, street, crowd = safe(X.night_wind), safe(X.street), safe(X.crowd)


def main():
    rows = K.script_rows(SCRIPT)
    end, waves = K.lock(rows, AUD, GAPS, default_gap=4)
    end += 40  # the T-Rex shadow rises, the squad runs at the lens, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    grow = at('L06b', .62)               # white fur bursts out, then he grows
    top = grow + 26                      # head hits the ceiling decorations
    flip = at('L07', .30)                # couch goes over
    pull = at('L11', .80)                # "Michael, RUN!": the thread goes tight
    land = at('L11b') - 5                # Wayne lands on his butt
    beats = dict(B0_HOOK=1, B1_PARTY=at('L02'), B1_STAKES=at('L02b'), B2_THREAD=at('L03'), B3_NOSE=at('L04b', .45), B3_SNOWMAN=at('L05'), B3_CANE=at('L05b'),
                 B4_HUSH=at('L06'), REHOOK=max(752, grow), B5_YETI=at('L07'), B6_OUT=at('L07b'), B6_CHASE=at('L08'), B7_HEAD=at('L08c'), B7_TERRY=at('L09'),
                 B5_ESC2=at('L09b'), B8_THREAD=at('L10'), B9_BAIT=at('L10b'), B6_KCMOVE=at('L11'), B11_FREE=at('L11b'), B12_LEGS=at('L12'), B7_TWIST=at('L12b'),
                 POP_NOSE=at('L04b', .42), POP_SNOW=R['L04b']['f1'] + 4, POP_CANE=at('L05b', .10), IMPACT_GROW=grow, IMPACT_TOP=top, IMPACT_COUCH=flip, IMPACT_DOORS=at('L08', .42),
                 IMPACT_ROAR=at('L09b', .12), IMPACT_SLIDE=at('L11') + 2, IMPACT_PULL=pull, IMPACT_LAND=land, HEADPOP=at('L08c', .40), SHADOW=at('L12b', 1) + 3,
                 rewind=at('L01', 1), hook_hit=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30
    T = lambda f: (f - 1) / 30
    sections = [(0, S('L02'), 'chase'), (S('L02'), T(beats['POP_NOSE']), 'celesta'), (T(beats['POP_NOSE']), S('L06'), 'tense'),
                (T(grow), S('L07b', 1), 'chase'), (S('L08'), S('L10'), 'chase'), (S('L10'), S('L10b', 1), 'tense'),
                (S('L11'), T(land), 'hero'), (S('L12'), S('L12b'), 'celesta'), (T(beats['SHADOW']), E, 'chase')]
    fx = [(beats['hook_hit'], K.boom(), .8), (beats['hook_hit'] + 3, K.flash(), .4), (beats['rewind'], K.sweep(.18, 1700, 180), .4),
          (at('L02b', .05), K.thud(), .5), (at('L02b', .22), K.jingle(), .4),                           # the sack lands, sweaters fly
          (at('L03b', .04), K.thud(), .35),                                                             # hand slap
          (beats['POP_NOSE'], K.flash(), .6), (beats['POP_NOSE'] + 10, K.sweep(.16, 900, 1400), .3), (beats['POP_NOSE'] + 24, K.sweep(.16, 900, 1400), .3),
          (beats['POP_SNOW'], K.flash(), .7), (beats['POP_CANE'], K.flash(), .6), (beats['POP_CANE'], K.jingle(), .5), (at('L05b', .55), K.thud(), .5),
          (grow, K.flash(), .7), (top, K.boom(), .9), (flip, K.boom(), .9), (at('L07', .86), K.thud(), .5),
          (beats['IMPACT_DOORS'], K.boom(), 1.0), (beats['HEADPOP'], K.sweep(.22, 500, 1500), .5), (beats['HEADPOP'] + 26, K.thud(), .45),
          (beats['IMPACT_ROAR'], K.boom(), .9), (at('L10', .05), K.sweep(.5, 900, 300), .35),
          (beats['IMPACT_SLIDE'], K.flash(), .5), (pull, K.flash(), .8), (land, K.boom(), 1.0), (land + 2, K.thud(), .8),
          (at('L12', .02), K.flash(), .5), (at('L12', .12), K.flash(), .4), (at('L12', .2), K.flash(), .4), (at('L12', .06), K.jingle(), .5),
          (beats['SHADOW'], K.boom(), 1.0), (end - 10, K.flash(), .5)]
    fx += [(beats['hook_hit'] - 8, X.whoosh(.35, 200, 2600, 1), .55), (beats['hook_hit'], X.impact(1.2, 2), .6), (at('L01', .45), X.impact(1.0, 3), .4),
           (at('L02', .03), X.whoosh(.35, 300, 2800, 4), .4), (at('L02b', .12), X.whoosh(.45, 250, 2400, 5), .5), (at('L02b', .3), X.whoosh(.3, 300, 2600, 6), .4),
           (beats['POP_NOSE'] - 1, X.hit(7), .6), (beats['POP_SNOW'] - 8, X.whoosh(.35, 300, 3000, 8), .6), (beats['POP_SNOW'], X.impact(1.0, 9), .6),
           (beats['POP_CANE'], X.hit(10), .6), (at('L05b', .34), X.whoosh(.4, 250, 2400, 11), .5), (at('L05b', .78), X.whoosh(.35, 250, 2400, 12), .5),
           (grow - 12, X.riser(.5, 13), .5), (grow, X.crash(14), .45), (grow + 4, X.riser(.8, 15), .5), (top, X.impact(2.0, 16), .95), (top + 4, X.crash(17), .5),
           (flip - 8, X.whoosh(.5, 120, 1800, 18), .8), (flip + 2, X.impact(1.6, 19), .7), (flip + 24, X.crash(20), .7),
           (at('L07b', .1), X.whoosh(.35, 250, 2600, 21), .4), (at('L07b', .9), X.door(22), .6),
           (beats['IMPACT_DOORS'], X.crash(23), .95), (beats['IMPACT_DOORS'], X.impact(2.0, 24), .95), (beats['HEADPOP'] - 4, X.hit(25), .6),
           (at('L09', .0), X.whoosh(.5, 120, 1600, 26), .6), (at('L09b') - 7, X.whoosh(.4, 1400, 200, 27), .5), (beats['IMPACT_ROAR'], X.impact(1.6, 28), .7),
           (at('L10b', .03), X.hit(29), .4), (at('L11') + 1, X.whoosh(.6, 150, 2600, 30), .8), (at('L11', .30), X.whoosh(.3, 400, 3000, 31), .5), (at('L11', .42), X.hit(32), .5),
           (pull, X.impact(1.2, 33), .7), (land, X.impact(2.0, 34), .95), (land + 3, X.crash(35), .35), (at('L12b', .0), X.door(36), .5),
           (beats['SHADOW'] - 8, X.riser(.35, 37), .5), (beats['SHADOW'], X.impact(2.0, 38), .9), (end - 7, X.riser(.25, 39), .3)]
    for i, f in enumerate(range(pull, land, 5)): fx.append((f, K.sweep(.14, 500 + 110 * i, 900 + 150 * i), .42))     # one zip per sweater row
    for i, f in enumerate(range(8, at('L02') - 4, 6)): fx.append((f, X.footstep(i % 2 == 0, seed=50 + i), .28))    # hoofbeats (hook)
    for i, f in enumerate(range(at('L08'), at('L09'), 5)): fx.append((f, X.footstep(i % 3 == 0, seed=100 + i), .3))   # hoofbeats (chase)
    for i, f in enumerate([*range(top + 8, at('L07b', 1), 18), *range(beats['IMPACT_DOORS'] + 10, at('L09b') - 6, 14), *range(at('L10b', .5), at('L11') + 22, 9)]): fx.append((f, X.impact(1.1, 200 + i), .34))  # yeti stomps
    amb = X.bed((end - 1) * K.STEP, [(0, E, X.room_tone, .9), (0, E, wind, .2), (S('L02'), T(beats['POP_NOSE']), crowd, .14), (S('L12'), E, street, .12)])
    K.write('EP43', AUD, rows, waves, end, beats, sections, fx, reveal_beat='B6_KCMOVE',
            impact_beats=[k for k in beats if k.startswith('IMPACT')], hush_line='L10b', ambience=amb, fx_duck=.6)
    for r in rows: print(r['id'], r['f0'], r['f1'], round((r['f1'] - r['f0']) / 30, 2))
    print('END', end, round((end - 1) / 30, 2), {k: v for k, v in beats.items()})


if __name__ == '__main__':
    main()
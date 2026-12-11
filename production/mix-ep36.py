"""Lock EP36 performances and synthesize its move-out monster soundtrack (v2.1 audio evidence)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # richer layered SFX + ambience (Kendal 2026-12-10)

AUD = ROOT / 'Audio/EP36'
SCRIPT = ROOT / 'Scripts/ep36_never_roast_strongest_resident_KC.md'


def main():
    rows = K.script_rows(SCRIPT)
    gaps = {'L01': 4, 'L03b': 8, 'L04': 8, 'L06': 18, 'L06b': 3, 'L08b': 3, 'L09a': 3, 'L09b': 2}
    end, waves = K.lock(rows, AUD, gaps, default_gap=2)
    end += 4
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    snap = R['L06']['f1'] + 13
    beats = dict(B0_HOOK=1, B1_STAKES=at('L02a'), B2_SHORTCUT=at('L02c'), B3_WALL=at('L03a'), B4_ORBIT=at('L04'),
                 REHOOK=at('L04c'), B5_BUILD=at('L05b'), B5_FRIDGE=at('L05c'), B6_KCMOVE=at('L06'), COLLAR_SNAP=snap,
                 B7_ESCORT=at('L07'), B8_ROAST=at('L08'), B9_CHASE=at('L09a'), B9_TWIST=at('L09c'),
                 IMPACT_GROW=at('L02c', .2), IMPACT_WALL=at('L03b', .9), IMPACT_UPPERCUT=at('L04', 1) + 2, IMPACT_FRIDGE=at('L05c', .45),
                 IMPACT_REGROW=at('L08b', .3), rewind=at('L01', 1), hook_hit=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    sections = [(0, S('L02a'), 'hero'), (S('L02a'), S('L02c'), 'celesta'), (S('L02c'), S('L05a'), 'chase'),
                (S('L05a'), S('L06'), 'tense'), (S('L06'), S('L06', 1), 'tense'), ((snap - 1) / 30, S('L07'), 'wonder'),
                (S('L07'), S('L08b'), 'celesta'), (S('L08b'), (end - 1) / 30, 'chase')]
    fx = [(beats['hook_hit'], K.thud(), .9), (beats['hook_hit'] + 2, K.boom(), .6), (beats['hook_hit'] + 14, K.jingle(), .3),
          (beats['rewind'], K.sweep(.18, 1700, 180), .4),
          (beats['IMPACT_GROW'], K.boom(), .95), (beats['IMPACT_GROW'], K.sweep(.6, 120, 60), .5),
          (at('L03a', .7), K.thud(), .6), (beats['IMPACT_WALL'], K.boom(), .95), (beats['IMPACT_WALL'], K.noise(.8, 200, 6000, 4), .6),
          (beats['IMPACT_UPPERCUT'] - 5, K.whoosh(), .6), (beats['IMPACT_UPPERCUT'], K.thud(), 1.0), (beats['IMPACT_UPPERCUT'] + 3, K.sweep(1.2, 600, 3200), .45),
          (at('L04b', .5), K.jingle(), .35), (at('L04c', .3), K.boom(), .6),
          (at('L05b', .2), K.noise(1.5, 3000, 9000, 2), .2), (beats['IMPACT_FRIDGE'] - 6, K.whoosh(), .5), (beats['IMPACT_FRIDGE'], K.thud(), .95),
          (at('L05d', .5), K.sweep(.3, 400, 1600), .35), (at('L06', .5), K.whoosh(), .4),
          (snap, K.flash(), 1.0), (snap, K.boom(), 1.0), (snap + 6, K.jingle(), .45),
          (beats['IMPACT_REGROW'], K.boom(), .95), (beats['IMPACT_REGROW'], K.sweep(.6, 120, 60), .5),
          (at('L09c', .6), K.jingle(), .35)]
    for i, f in enumerate(range(at('L09a'), at('L09c', 1), 7)):
        fx.append((f, X.footstep(True, seed=i), .45))  # chase footsteps
    for i, f in enumerate(range(at('L03a'), at('L03a', .55), 9)):
        fx.append((f, X.footstep(False, seed=50 + i), .3))  # Mr. M strides in
    fx += [(beats['hook_hit'] - 8, X.whoosh(.3, 200, 2600, 1), .5), (beats['hook_hit'], X.impact(1.4, 2), .75),
           (at('L02a', .1), X.impact(.5, 3), .4), (at('L02a', .15), X.crash(4), .3),  # cart scrapes the mini-fridge
           (beats['IMPACT_GROW'] - 20, X.riser(.7, 5), .35), (beats['IMPACT_GROW'], X.impact(1.6, 6), .7),
           (beats['IMPACT_WALL'] - 8, X.whoosh(.45, 150, 1800, 7), .65), (beats['IMPACT_WALL'], X.crash(8), 1.0),
           (beats['IMPACT_UPPERCUT'] - 9, X.whoosh(.5, 120, 1600, 9), .7), (beats['IMPACT_UPPERCUT'], X.impact(1.8, 10), .95),
           (beats['IMPACT_UPPERCUT'] + 4, X.whoosh(1.4, 600, 4000, 11), .45),  # Wayne launched into the sky
           (at('L04c', .3), X.impact(1.2, 12), .6), (at('L05b', .3), X.zap(13), .25), (at('L05b', .6), X.zap(14), .2),
           (beats['IMPACT_FRIDGE'] - 10, X.whoosh(.6, 120, 1500, 15), .7), (beats['IMPACT_FRIDGE'], X.crash(16), 1.0),
           (at('L05d', .5), X.whoosh(.35, 400, 2600, 17), .45), (at('L06', .4), X.whoosh(.4, 300, 2400, 18), .55),
           (snap, X.hit(19), .8), (at('L07', .05), X.door(20), .45),
           (beats['IMPACT_REGROW'] - 15, X.riser(.5, 21), .35), (beats['IMPACT_REGROW'], X.impact(1.7, 22), .8)]
    S2 = lambda lid, t=0: (at(lid, t) - 1) / 30
    amb = X.bed((end - 1) * K.STEP, [(0, (end - 1) / 30, X.room_tone, 1.0), (0, (end - 1) / 30, X.crowd, .45), (0, (end - 1) / 30, X.street, .35)])
    K.write('EP36', AUD, rows, waves, end, beats, sections, fx, reveal_beat='COLLAR_SNAP',
            impact_beats=['IMPACT_GROW', 'IMPACT_WALL', 'IMPACT_UPPERCUT', 'IMPACT_FRIDGE', 'IMPACT_REGROW'], hush_line='L06', ambience=amb, fx_duck=.6)


if __name__ == '__main__':
    main()

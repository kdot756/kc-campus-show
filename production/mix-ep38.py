"""Lock EP38 (Part 2 of the Christmas remake) and synthesize its North Pole laser-shootout soundtrack (v2.1 audio evidence)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP38'
SCRIPT = ROOT / 'Scripts/ep38_santa_laser_shootout_v2_KC.md'
GAPS = {'L01': 4, 'L02': 4, 'L03': 4, 'L04a': 2, 'L04b': 4, 'L05': 4, 'L06': 3, 'L06a': 3, 'L07': 3, 'L07a': 4,
        'L11': 4, 'L08a': 18, 'L08b': 6, 'L09': 4, 'L10a': 2, 'L10b': 4}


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
    end += 14  # snowball-chase button, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    grab = R['L08a']['f1'] + 13  # hush, then Michael snatches the golden bell mid-crossfire
    beats = dict(B0_HOOK=1, B1_WINDOW=at('L02'), B1_STAKES=at('L02'), B2_SANTA=at('L03'), B2_SHORTCUT=at('L03'), B3_RIZZ=at('L04b'), B4_ARMED=at('L05'),
                 REHOOK=at('L06', .85),  # re-hook = the laser barrage lands
                  B5_COVER=at('L06a'), B6_BURNA=at('L07'), B7_BOOST=at('L07a'), B8_DEAN=at('L11'),
                 B9_TEXTBOOK=at('L08a'), BELL_GRAB=grab, B10_REVERSE=at('L08b'), B11_CLAUS=at('L09'), B12_SAVE=at('L10a'),
                 B13_LOOP=at('L12'),
                 IMPACT_SKID=at('L02', .08), IMPACT_REINDEER=at('L05', .78), IMPACT_FIRE=at('L06', .85), IMPACT_DIVE=at('L06a', .22),
                 IMPACT_SNOWBALL=at('L07', .92), IMPACT_VAULT=at('L08a', .45), IMPACT_SHOCKWAVE=at('L08b', .42),
                 rewind=at('L01', 1), hook_hit=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30
    sections = [(0, S('L02'), 'chase'), (S('L02'), S('L04b'), 'tense'), (S('L04b'), S('L06'), 'tense'),
                (S('L06'), S('L08a', 1), 'chase'), ((grab - 1) / 30, S('L09'), 'wonder'), (S('L09'), S('L10a'), 'celesta'),
                (S('L10a'), E, 'hero')]
    fx = [(beats['hook_hit'], K.boom(), .8), (beats['hook_hit'] + 3, K.flash(), .5), (beats['rewind'], K.sweep(.18, 1700, 180), .4),
          (beats['IMPACT_SKID'], K.sweep(.7, 1800, 300), .5),  # sedan skids to a stop
          (at('L04b', .9), K.flash(), .7),  # snap-zoom: Santa's eyes glow red
          (at('L05', .55), K.jingle(), .5), (beats['IMPACT_REINDEER'], K.thud(), .95),
          (beats['IMPACT_FIRE'], K.boom(), .9), (beats['IMPACT_DIVE'], K.thud(), .8),
          (at('L07', .45), K.sweep(.8, 200, 2400), .5),  # Burna Mode flames roar up
          (beats['IMPACT_SNOWBALL'], K.thud(), .9), (at('L11', .05), K.sweep(.15, 1200, 900), .3),  # phone on speaker
          (grab, K.flash(), 1.0), (grab, K.jingle(), .7),
          (beats['IMPACT_SHOCKWAVE'], K.boom(), 1.0), (beats['IMPACT_SHOCKWAVE'], K.flash(), .9), (beats['IMPACT_SHOCKWAVE'] + 6, K.jingle(), .5),
          (at('L09', .3), K.sweep(.8, 2400, 400), .4),  # Mrs. Claus shrinks back to normal size
          (at('L12', .5), K.jingle(), .4)]
    fx += [(beats['hook_hit'] - 8, X.whoosh(.3, 200, 2600, 1), .5), (beats['hook_hit'], X.zap(2), .6), (beats['hook_hit'] + 5, X.zap(3), .5),
           (at('L01', .5), X.impact(1.0, 4), .5), (at('L01', .75), X.zap(5), .4),
           (beats['IMPACT_SKID'], X.crash(6), .45), (at('L02', .3), X.hit(7), .35),  # Wayne bangs on the window
           (beats['IMPACT_REINDEER'] - 8, X.whoosh(.5, 150, 1800, 8), .6), (beats['IMPACT_REINDEER'], X.impact(1.5, 9), .85),
           (at('L06', .1), X.door(10), .6), (beats['IMPACT_FIRE'], X.impact(1.6, 11), .85),
           (beats['IMPACT_DIVE'] - 7, X.whoosh(.45, 200, 2200, 12), .65), (beats['IMPACT_DIVE'], X.impact(.9, 13), .6),
           (at('L06a', .45), X.whoosh(.6, 300, 2600, 14), .5), (at('L06a', .7), X.whoosh(.4, 200, 2400, 15), .5),  # Mir slides, Michael vaults
           (beats['IMPACT_SNOWBALL'] - 7, X.whoosh(.4, 250, 2600, 16), .7), (beats['IMPACT_SNOWBALL'], X.impact(1.0, 17), .7),
           (beats['IMPACT_SNOWBALL'] + 9, X.impact(.9, 18), .6),  # second blaster knocked away
           (at('L07a', .2), X.whoosh(.35, 300, 2600, 19), .5),  # Mir yanks Michael clear
           (beats['IMPACT_VAULT'] - 9, X.whoosh(.6, 150, 2000, 20), .7), (beats['IMPACT_VAULT'], X.crash(21), .8),  # through the window
           (at('L08a', .7), X.hit(22), .55), (at('L08a', .8), X.hit(23), .5),  # bolts deflected off the textbook
           (grab - 15, X.riser(.5, 24), .35), (beats['IMPACT_SHOCKWAVE'], X.impact(1.8, 25), .9),
           (at('L09', .85), X.crash(26), .3),  # Wayne tumbles out
           (at('L12', .6), X.whoosh(.3, 400, 3000, 27), .45), (end - 6, X.hit(28), .4)]  # snowball chase starts
    for i, f in enumerate(range(at('L06'), at('L08a', 1), 9)):
        fx.append((f, X.zap(40 + i), .18 + .06 * (i % 3)))  # laser crossfire
    for i, f in enumerate(range(at('L06a'), at('L07a', 1), 8)):
        fx.append((f, X.footstep(False, seed=90 + i), .3))  # running through the snow
    amb = X.bed((end - 1) * K.STEP, [(0, E, X.room_tone, .8), (0, E, wind, .7), (S('L06'), S('L08b', 1), crowd, .35),
                                      (S('L10a'), E, street, .3)])
    K.write('EP38', AUD, rows, waves, end, beats, sections, fx, reveal_beat='BELL_GRAB',
            impact_beats=['IMPACT_SKID', 'IMPACT_REINDEER', 'IMPACT_FIRE', 'IMPACT_DIVE', 'IMPACT_SNOWBALL', 'IMPACT_VAULT', 'IMPACT_SHOCKWAVE'],
            hush_line='L08a', ambience=amb, fx_duck=.6)


if __name__ == '__main__':
    main()

"""Lock EP39 (Never Re-Gift On Christmas Day) and synthesize its present-monster soundtrack (v2.1 audio evidence)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP39'
SCRIPT = ROOT / 'Scripts/ep39_never_regift_on_christmas_day_KC.md'
GAPS = {'L01': 4, 'L02': 3, 'L03': 3, 'L04': 3, 'L04b': 2, 'L05': 12, 'L05b': 10, 'L06': 4, 'L06b': 3, 'L07': 4,
        'L08': 4, 'L08b': 3, 'L09': 4, 'L10': 3, 'L10b': 16, 'L11': 14, 'L12': 4}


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
    end += 16  # the fruitcake chimes, every present turns, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    chime = R['L05']['f1'] + 1          # the gold box chimes and the light crawls up the tree
    rise = at('L05b', .30)              # presents snap together
    chute = at('L11', .86)              # dunked down the trash chute
    beats = dict(B0_HOOK=1, B1_SHIFT=at('L02'), B1_STAKES=at('L02'), B2_SHORTCUT=at('L03'), B2_TAG=at('L04'), B3_REGIFT=at('L04b'),
                 B3_WRONG=at('L05'), CHIME=chime, MONSTER=rise, REHOOK=at('L05b', .6) if at('L05b', .6) >= 750 else 752,
                 B5_WRAP_MIR=at('L06'), B5_ESC1=at('L06b'), B6_TERRY=at('L07'), B6_HALL=at('L08'), B7_PIP=at('L08b'), B8_DEAN=at('L09'),
                 B5_ESC2=at('L10'), B9_BAIT=at('L10b'), B6_KCMOVE=at('L11'), B7_TWIST=at('L12b'), B11_FREE=at('L12'),
                 IMPACT_RISE=rise, IMPACT_SNAP_MIR=at('L06', .30), IMPACT_SNAP_MICHAEL=at('L06b', .70), IMPACT_COUCH=at('L07', .72),
                 IMPACT_KNOT=at('L10b', .95), IMPACT_RIP=at('L11', .52), IMPACT_CHUTE=chute,
                 rewind=at('L01', 1), hook_hit=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30
    sections = [(0, S('L02'), 'chase'), (S('L02'), S('L04b'), 'celesta'), (S('L04b'), (chime - 1) / 30, 'tense'),
                ((rise - 1) / 30, S('L08b'), 'chase'), (S('L08b'), S('L10'), 'tense'), (S('L10'), S('L10b', 1), 'chase'),
                (S('L11'), S('L12'), 'hero'), (S('L12'), E, 'celesta')]
    fx = [(beats['hook_hit'], K.boom(), .8), (beats['hook_hit'] + 3, K.flash(), .4), (beats['rewind'], K.sweep(.18, 1700, 180), .4),
          (at('L02', .55), K.sweep(.22, 900, 1500), .3),                                 # scanner beep
          (at('L03', .5), K.thud(), .5),                                                 # gold box dents the floor
          (at('L05', .30), K.sweep(.6, 500, 620), .22),                                  # toothbrush motor
          (chime, K.jingle(), .9), (chime + 2, K.flash(), .7),
          (beats['IMPACT_RISE'], K.boom(), 1.0), (beats['IMPACT_SNAP_MIR'], K.thud(), .9), (beats['IMPACT_SNAP_MICHAEL'], K.thud(), .9),
          (beats['IMPACT_COUCH'], K.thud(), .6), (at('L08b', .03), K.thud(), .5), (at('L08b', .95), K.sweep(.2, 1400, 300), .4),
          (at('L09', .02), K.sweep(.15, 1200, 900), .3),                                 # phone
          (beats['IMPACT_KNOT'], K.thud(), .9), (beats['IMPACT_RIP'], K.flash(), .8),
          (chute, K.boom(), 1.0), (chute, K.flash(), .9), (chute + 6, K.jingle(), .5),
          (at('L12b', .92), K.jingle(), .9), (end - 12, K.flash(), .5)]
    fx += [(beats['hook_hit'] - 8, X.whoosh(.35, 200, 2600, 1), .55), (beats['hook_hit'], X.impact(1.2, 2), .6),
           (at('L01', .35), X.whoosh(.4, 250, 2400, 3), .5), (at('L01', .72), X.whoosh(.4, 250, 2400, 4), .5),
           (chime - 2, X.riser(.5, 5), .4),
           (rise - 9, X.whoosh(.5, 120, 1800, 6), .7), (rise, X.impact(1.8, 7), .95), (rise + 8, X.crash(8), .5),
           (beats['IMPACT_SNAP_MIR'] - 7, X.whoosh(.35, 300, 3000, 9), .7), (beats['IMPACT_SNAP_MIR'], X.door(10), .7),
           (beats['IMPACT_SNAP_MICHAEL'] - 7, X.whoosh(.35, 300, 3000, 11), .7), (beats['IMPACT_SNAP_MICHAEL'], X.door(12), .7),
           (at('L07', .25), X.whoosh(.35, 250, 2600, 13), .5), (at('L07', .48), X.whoosh(.35, 250, 2600, 14), .5),
           (beats['IMPACT_COUCH'], X.hit(15), .5),
           (at('L08', .62), X.door(16), .5), (at('L08b', .02), X.door(17), .6),
           (at('L09', .9), X.whoosh(.3, 300, 3000, 18), .6), (at('L09', .97), X.hit(19), .4),
           (at('L10b', .42), X.whoosh(.4, 200, 2600, 20), .7), (at('L10b', .72), X.whoosh(.4, 200, 2600, 21), .7),
           (beats['IMPACT_KNOT'], X.impact(1.2, 22), .75),
           (at('L11', .28), X.whoosh(.4, 200, 2400, 23), .6), (beats['IMPACT_RIP'], X.crash(24), .8),
           (chute - 9, X.whoosh(.5, 150, 2200, 25), .75), (chute, X.impact(2.0, 26), .95), (chute + 3, X.crash(27), .6),
           (at('L12', .05), X.hit(28), .4), (at('L12b', .02), X.door(29), .55), (end - 7, X.riser(.25, 30), .3)]
    for i, f in enumerate(range(rise + 14, at('L08'), 17)):
        fx.append((f, X.footstep(True, seed=60 + i), .42))      # the monster stomps
    for i, f in enumerate(range(at('L08'), at('L08b'), 8)):
        fx.append((f, X.footstep(False, seed=90 + i), .3))      # sprint down the hall
    for i, f in enumerate(range(at('L11', .05), at('L11', .48), 5)):
        fx.append((f, X.footstep(False, seed=120 + i), .4))     # KC runs up the arm
    amb = X.bed((end - 1) * K.STEP, [(0, E, X.room_tone, .9), (0, E, wind, .25), (S('L02'), S('L04b'), crowd, .12), (S('L12'), E, street, .12)])
    K.write('EP39', AUD, rows, waves, end, beats, sections, fx, reveal_beat='IMPACT_RIP',
            impact_beats=['IMPACT_RISE', 'IMPACT_SNAP_MIR', 'IMPACT_SNAP_MICHAEL', 'IMPACT_COUCH', 'IMPACT_KNOT', 'IMPACT_RIP', 'IMPACT_CHUTE'],
            hush_line='L11', ambience=amb, fx_duck=.6)


if __name__ == '__main__':
    main()
"""Lock EP34 performances and synthesize its Christmas Eve chase soundtrack (v2.1 audio evidence)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # richer layered SFX + ambience (Kendal 2026-12-10)

AUD = ROOT / 'Audio/EP34'
SCRIPT = ROOT / 'Scripts/ep34_catch_santa_on_camera_KC.md'


def main():
    rows = K.script_rows(SCRIPT)
    gaps = {'L01': 6, 'L05a': 3, 'L07': 5, 'L08c': 18, 'L09b': 6, 'L10a': 8}
    end, waves = K.lock(rows, AUD, gaps, default_gap=3)
    end += 6  # short tail on the last line, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    reveal = R['L08c']['f1'] + 13
    beats = dict(B0_HOOK=1, B1_STAKES=at('L02'), B2_SHORTCUT=at('L03'), B3_CHASE=at('L04b'), B3_WRONG=at('L05b'),
                 REHOOK=at('L05b', .55), B4_ROOF=at('L07'), B5_SLIDE=at('L07b'), B5_SAVE=at('L07c'), B6_KCMOVE=at('L08c'),
                 REVEAL_FLASH=reveal, B6_BELL=at('L09b'), B7_TWIST=at('L10b'),
                 IMPACT_TACKLE=at('L05a', 1) + 1, IMPACT_MISFIRE=at('L05b', .55), IMPACT_BOOST=at('L07', .78),
                 IMPACT_GRAB=at('L07c', .9), rewind=at('L01', 1), flash_charge=at('L03', .7), hook_flash=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    sections = [(0, S('L02'), 'wonder'), (S('L02'), S('L04b'), 'celesta'), (S('L04b'), S('L06'), 'chase'),
                (S('L06'), S('L07'), 'tense'), (S('L07'), S('L08'), 'chase'), (S('L08'), S('L08c', 1), 'tense'),
                ((reveal - 1) / 30, (end - 1) / 30, 'wonder')]
    fx = [(beats['hook_flash'], K.flash(), .55), (beats['hook_flash'] + 2, K.boom(), .6), (beats['hook_flash'] + 20, K.jingle(), .35),
          (beats['rewind'], K.sweep(.18, 1700, 180), .4), (beats['flash_charge'], K.sweep(.6, 300, 2400), .22),
          (beats['IMPACT_TACKLE'], K.thud(), .95), (beats['IMPACT_TACKLE'], K.noise(.6, 2000, 9000, 6), .35),
          (beats['IMPACT_MISFIRE'], K.flash(), .9), (beats['IMPACT_MISFIRE'], K.boom(), .5),
          (at('L06', .6), K.jingle(), .4), (beats['IMPACT_BOOST'] - 8, K.whoosh(), .35), (beats['IMPACT_BOOST'], K.thud(), .9),
          (at('L07b', .1), K.noise(1.6, 2500, 9000, 1.5), .25), (beats['IMPACT_GRAB'], K.thud(), .85),
          (reveal, K.flash(), 1.0), (reveal, K.boom(), 1.0), (reveal + 6, K.jingle(), .5), (at('L10a'), K.jingle(), .25)]
    for i, f in enumerate(range(at('L04b'), at('L05a', 1), 9)):
        fx.append((f, X.footstep(False, seed=i), .35))  # footfalls in the snow (soft)
    fx += [(beats['IMPACT_TACKLE'] - 9, X.whoosh(.45, 150, 1800, 1), .65), (beats['IMPACT_TACKLE'], X.impact(1.5, 2), .9),
           (beats['IMPACT_MISFIRE'], X.zap(3), .6), (beats['IMPACT_BOOST'] - 14, X.whoosh(.7, 200, 3000, 4), .6),
           (beats['IMPACT_BOOST'], X.impact(1.3, 5), .8), (beats['IMPACT_BOOST'] + 3, X.whoosh(1.2, 500, 4000, 6), .4),
           (at('L07b', .1), X.whoosh(1.0, 800, 5000, 7), .35), (beats['IMPACT_GRAB'] - 6, X.whoosh(.35, 300, 2400, 8), .5),
           (beats['IMPACT_GRAB'], X.impact(1.0, 9), .75), (beats['flash_charge'] - 10, X.riser(.8, 10), .3),
           (reveal - 45, X.riser(1.5, 11), .0), (reveal, X.hit(12), .85), (beats['hook_flash'] - 8, X.whoosh(.3, 300, 2600, 13), .45)]
    amb = X.bed((end - 1) * K.STEP, [(0, (end - 1) / 30, X.night_wind, 1.0), (0, (end - 1) / 30, X.street, .25), (0, (end - 1) / 30, X.room_tone, .6)])
    K.write('EP34', AUD, rows, waves, end, beats, sections, fx, reveal_beat='REVEAL_FLASH',
            impact_beats=['IMPACT_TACKLE', 'IMPACT_MISFIRE', 'IMPACT_BOOST', 'IMPACT_GRAB'], hush_line='L08c', ambience=amb, fx_duck=.6)


if __name__ == '__main__':
    main()

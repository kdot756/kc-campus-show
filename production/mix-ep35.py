"""Lock EP35 performances and synthesize its vault-raid soundtrack (v2.1 audio evidence)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # richer layered SFX + ambience (Kendal 2026-12-10)

AUD = ROOT / 'Audio/EP35'
SCRIPT = ROOT / 'Scripts/ep35_hall_director_fired_KC.md'


def main():
    rows = K.script_rows(SCRIPT)
    # story fix 2026-12-11: L05 -> L05b (door open, dormant Golem), L07 -> smash -> L07b (Golem powers down), L08c -> L08d (pickup cheer)
    gaps = {'L01': 4, 'L02': 3, 'L04b': 3, 'L05': 6, 'L05b': 4, 'L06': 4, 'L07': 22, 'L07b': 6, 'L08b': 2, 'L08c': 3, 'L08d': 6, 'L09b': 4, 'L10a': 6}
    end, waves = K.lock(rows, AUD, gaps, default_gap=2)
    end += 4
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    smash = R['L07']['f1'] + 13
    beats = dict(B0_HOOK=1, B1_STAKES=at('L02'), B2_SHORTCUT=at('L04a'), B3_VAULT=at('L05'),
                 REHOOK=at('L05', .8), B4_GOLEM=at('L06'), B5_CHASE=at('L06c'), B5_CORNER=at('L06d'),
                 B6_MRM=at('L07'), SMASH=smash, B6_KCMOVE=at('L08c'), B7_DELIVER=at('L09a'), B8_REHIRED=at('L09b', .5),
                 B9_TWIST=at('L10b'), GOLEM_WAKE=at('L05b', .62), GOLEM_OFF=at('L07b', .6),
                 IMPACT_SLIP=at('L02', .78), IMPACT_ZAP=at('L05', .8), IMPACT_SLAM=at('L06', .55), IMPACT_SWING=at('L06b', .35),
                 IMPACT_SLIDE=at('L08c', .70), rewind=at('L01', 1), hook_hit=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    sections = [(0, S('L02'), 'hero'), (S('L02'), S('L04a'), 'tense'), (S('L04a'), S('L05'), 'celesta'),
                (S('L05'), S('L06'), 'tense'), (S('L06'), S('L07'), 'chase'), (S('L07'), S('L07', 1), 'tense'),
                ((smash - 1) / 30, S('L08b'), 'hero'), (S('L08b'), S('L09a'), 'chase'), (S('L09a'), (end - 1) / 30, 'wonder')]
    fx = [(beats['hook_hit'], K.thud(), .8), (beats['hook_hit'] + 2, K.boom(), .5),
          (beats['rewind'], K.sweep(.18, 1700, 180), .4), (beats['IMPACT_SLIP'], K.thud(), .9),
          (at('L02', .9), K.noise(.25, 200, 3000, 12), .3),
          (at('L05', .45), K.noise(.6, 2000, 9000, 4), .3), (beats['IMPACT_ZAP'], K.flash(), .9), (beats['IMPACT_ZAP'], K.boom(), .5),
          (at('L06', .1), K.thud(), .5), (at('L06', .3), K.thud(), .6), (beats['IMPACT_SLAM'], K.boom(), .95), (beats['IMPACT_SLAM'], K.thud(), .9),
          (beats['IMPACT_SWING'] - 6, K.whoosh(), .5), (beats['IMPACT_SWING'], K.thud(), .85),
          (at('L06d', .4), K.boom(), .5),
          (smash, K.boom(), 1.0), (smash, K.thud(), 1.0), (smash + 4, K.noise(.9, 80, 4000, 3), .6),
          (at('L08b', .1), K.sweep(.4, 600, 2400), .25), (beats['IMPACT_SLIDE'] - 8, K.whoosh(), .5), (beats['IMPACT_SLIDE'], K.thud(), .85),
          (at('L09a', .1), K.jingle(), .3), (at('L10b', .2), K.thud(), .45),
          (at('L05b', .62), K.boom(), .45), (at('L07b', .05), K.sweep(1.3, 1400, 60), .55)]  # visor ignites / Golem powers down
    for i, f in enumerate(range(at('L06c'), at('L06d', 1), 8)):
        fx.append((f, X.footstep(True, seed=i), .45))  # sneakers slapping stone during the pillar chase
    for i, f in enumerate(range(at('L06'), at('L07'), 22)):
        fx.append((f, X.impact(1.5, seed=100 + i), .42))  # golem stomps (heavy, roomy)
    # --- layered action SFX (whoosh before every swing/throw/slide, crash on smashes, stinger on reveals)
    fx += [(beats['IMPACT_SLIP'] - 7, X.whoosh(.3, 300, 2600, 1), .45), (beats['IMPACT_SLIP'], X.impact(.8, 2), .8),
           (beats['IMPACT_ZAP'], X.zap(3), .8), (beats['IMPACT_ZAP'] + 3, X.door(4), .6),
           (beats['IMPACT_SLAM'] - 9, X.whoosh(.45, 150, 1800, 5), .6), (beats['IMPACT_SLAM'], X.crash(6), .85),
           (beats['IMPACT_SWING'] - 10, X.whoosh(.5, 120, 1500, 7), .65), (beats['IMPACT_SWING'], X.impact(1.2, 8), .8),
           (at('L06b', .7), X.whoosh(.4, 180, 2000, 9), .5), (at('L06d', .2), X.impact(1.0, 10), .55),
           (smash - 8, X.whoosh(.4, 200, 2400, 11), .7), (smash, X.crash(12), 1.0), (smash + 2, X.hit(13), .7),
           (beats['IMPACT_SLIDE'] - 16, X.whoosh(.7, 400, 4000, 14), .6), (beats['IMPACT_SLIDE'], X.impact(.7, 15), .7),
           (at('L08b', .2), X.zap(16), .25), (at('L08c', .3), X.zap(17), .2),
           (at('L09a', .02), X.door(18), .5), (at('L10b', .15), X.riser(1.0, 19), .4), (at('L10b', .5), X.hit(20), .75),
           (beats['hook_hit'] - 9, X.whoosh(.35, 200, 2400, 21), .55), (beats['hook_hit'], X.impact(1.6, 22), .7),
           (at('L05b', .05), X.riser(1.4, 23), .35), (at('L05b', .62), X.zap(24), .55),
           (at('L07b', .75), X.impact(1.3, 25), .6), (at('L08d', .05), X.hit(26), .4)]
    for i, f in enumerate(range(at('L02', .05), at('L02', .4), 9)):
        fx.append((f, X.footstep(False, seed=200 + i), .25))  # office walk-in
    S2 = lambda lid, t=0: (at(lid, t) - 1) / 30
    n_amb = (end - 1) * K.STEP
    amb = X.bed(n_amb, [(0, S2('L02'), X.room_tone, 1.0), (0, S2('L02'), X.night_wind, .8),
                        (S2('L02'), S2('L05'), X.room_tone, 1.0), (S2('L02'), S2('L05'), X.street, .6),
                        (S2('L05'), S2('L09a'), X.room_tone, 1.2), (S2('L05'), S2('L09a'), X.night_wind, .6),
                        (S2('L09a'), (end - 1) / 30, X.room_tone, 1.0), (S2('L09a'), (end - 1) / 30, X.crowd, .5), (S2('L09a'), (end - 1) / 30, X.street, .4)])
    K.write('EP35', AUD, rows, waves, end, beats, sections, fx, reveal_beat='SMASH',
            impact_beats=['IMPACT_SLIP', 'IMPACT_ZAP', 'IMPACT_SLAM', 'IMPACT_SWING', 'IMPACT_SLIDE'], hush_line='L07', ambience=amb, fx_duck=.6)


if __name__ == '__main__':
    main()

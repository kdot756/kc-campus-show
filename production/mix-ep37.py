"""Lock EP37 (Part 1 of the Christmas remake) and synthesize its toy-drive blizzard soundtrack (v2.1 audio evidence)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'production'))
import kc_mix_v21 as K
import kc_sfx_plus as X  # layered SFX + ambience

AUD = ROOT / 'Audio/EP37'
SCRIPT = ROOT / 'Scripts/ep37_mrs_claus_kidnapped_my_roommate_v2_KC.md'
GAPS = {'L01': 10, 'L02': 12, 'L03': 12, 'L04': 12, 'L05': 14, 'L06a': 10, 'L06b': 12, 'L07': 18, 'L08': 12,
        'L08b': 14, 'L09': 16, 'L09b': 16, 'L10': 14, 'L11': 16}


def safe(fn):
    """kc_sfx_plus beds trip on float rounding for some lengths (shared helper, left unedited): try a nearby length, trim."""
    def g(n):
        for m in range(n, n + 4):
            try: return fn(m)[:n]
            except ValueError: pass
        raise ValueError(n)
    return g
wind, street = safe(X.night_wind), safe(X.street)


def main():
    rows = K.script_rows(SCRIPT)
    end, waves = K.lock(rows, AUD, GAPS, default_gap=10)
    end += 33  # ~1.1 s button: the sedan peels into the portal highway, then the loop cut
    R = {r['id']: r for r in rows}
    def at(lid, t=0): r = R[lid]; return r['f0'] + round((r['f1'] - r['f0']) * t)
    portal = R['L07']['f1'] + 13  # the wish lands: doors blow open, portal rips across the lobby
    beats = dict(B0_HOOK=1, B1_STAKES=at('L02'), B2_PHOTO=at('L03'), B2_SHORTCUT=at('L03'), B3_BELL=at('L05'), REHOOK=at('L06b'),
                 B4_WISH=at('L07'), PORTAL=portal, B5_CLAUS=at('L08'), B6_SAVE=at('L08b'), B7_ESCAPE=at('L09'),
                 B8_KEYS=at('L10'), B9_DRIVE=at('L11'), B10_LOOP=at('L12'),
                 IMPACT_DOORS=portal, IMPACT_STOMP=at('L08', .12), IMPACT_SAVE=at('L08b', .72), IMPACT_SLAM=at('L09', .95),
                 IMPACT_PEEL=at('L12', .35), rewind=at('L01', 1), hook_hit=8)
    S = lambda lid, t=0: (at(lid, t) - 1) / 30
    E = (end - 1) / 30
    sections = [(0, S('L02'), 'chase'), (S('L02'), S('L05'), 'celesta'), (S('L05'), S('L07', 1), 'tense'),
                ((portal - 1) / 30, S('L09', 1), 'chase'), (S('L09', 1), S('L10'), 'tense'), (S('L10'), S('L11'), 'celesta'),
                (S('L11'), E, 'hero')]
    fx = [(beats['hook_hit'], K.boom(), .8), (beats['hook_hit'] + 2, K.jingle(), .35), (beats['rewind'], K.sweep(.18, 1700, 180), .4),
          (at('L05', .45), K.jingle(), .45),  # the bell glints out of the toy bin
          (at('L06a', .3), K.sweep(.4, 600, 2400), .3),  # Mir's scanner spikes
          (at('L07', .8), K.jingle(), .6),  # DING
          (portal, K.flash(), 1.0), (portal, K.boom(), 1.0),
          (beats['IMPACT_STOMP'], K.thud(), 1.0), (beats['IMPACT_SAVE'] - 5, K.whoosh(), .6), (beats['IMPACT_SAVE'], K.thud(), .8),
          (beats['IMPACT_SLAM'], K.boom(), .95), (at('L09b', .1), K.jingle(), .25), (at('L10', .9), K.jingle(), .35),  # keys toss
          (beats['IMPACT_PEEL'], K.sweep(1.0, 200, 2600), .5), (beats['IMPACT_PEEL'] + 10, K.jingle(), .4)]
    fx += [(beats['hook_hit'] - 8, X.whoosh(.3, 200, 2600, 1), .5), (beats['hook_hit'], X.impact(1.3, 2), .7),
           (at('L01', .55), X.crash(3), .45),  # boxes scatter in the hook blizzard
           (at('L04', .6), X.whoosh(.25, 600, 3000, 4), .25),  # tape roll twirl
           (at('L06b', .2), X.whoosh(.35, 300, 2600, 5), .5),  # Michael lunges for the bell
           (portal - 20, X.riser(.6, 6), .3), (portal, X.door(7), .9), (portal, X.impact(1.6, 8), .9),
           (portal + 6, X.crash(9), .7), (portal + 10, X.whoosh(1.2, 150, 2000, 10), .6),  # gift boxes blasted across the floor
           (beats['IMPACT_STOMP'], X.impact(1.8, 11), .9),  # giant Mrs. Claus steps out of the blizzard
           (at('L08b', .1), X.whoosh(1.0, 120, 1500, 12), .55),  # portal suction
           (beats['IMPACT_SAVE'] - 6, X.whoosh(.4, 250, 2400, 13), .65), (beats['IMPACT_SAVE'], X.impact(.9, 14), .6),  # KC dives, catches Caldie
           (at('L09', .3), X.whoosh(.45, 200, 2400, 15), .6),  # Mrs. Claus vaults the toy tables
           (beats['IMPACT_SLAM'], X.impact(1.5, 16), .85), (beats['IMPACT_SLAM'] + 3, X.crash(17), .6),  # portal slams, everyone drops
           (at('L10', .05), X.door(18), .35),  # Mr. M strolls in
           (beats['IMPACT_PEEL'] - 8, X.whoosh(.8, 200, 3000, 19), .6), (beats['IMPACT_PEEL'], X.impact(1.0, 20), .5)]
    for i, f in enumerate(range(at('L08'), at('L08', .5), 12)):
        fx.append((f, X.footstep(True, seed=30 + i), .55))  # giant stomps
    for i, f in enumerate(range(at('L11'), at('L11', 1), 7)):
        fx.append((f, X.footstep(False, seed=60 + i), .35))  # squad sprints through the snow
    pw, pe = (portal - 1) / 30, S('L09', 1)
    amb = X.bed((end - 1) * K.STEP, [(0, E, X.room_tone, 1.0), (0, pw, X.crowd, .4), (pw, pe, wind, .9),
                                      (S('L11'), E, wind, .6), (S('L11'), E, street, .3)])
    K.write('EP37', AUD, rows, waves, end, beats, sections, fx, reveal_beat='PORTAL',
            impact_beats=['IMPACT_DOORS', 'IMPACT_STOMP', 'IMPACT_SAVE', 'IMPACT_SLAM', 'IMPACT_PEEL'], hush_line='L07', ambience=amb, fx_duck=.6)


if __name__ == '__main__':
    main()

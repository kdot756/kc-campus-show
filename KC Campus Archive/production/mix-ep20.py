"""Lock EP20's 23 lines and score Part 2: the hurt pickup, the Cap Golem and the lounge button."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parent / "Audio" / "EP20"
SCRIPT = HERE.parent / "Scripts" / "ep20_shes_going_gang_part_2_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
CEILING = 170
GAPS = {"L01": 30, "L02": 6, "L03": 6, "L04": 12, "L05": 6, "L06": 12, "L07": 24, "L08": 54, "L09": 6,
        "L10": 8, "L11": 4, "L12": 96, "L13": 4, "L14": 24, "L15": 8, "L16": 16, "L17": 44, "L18": 24,
        "L19": 36, "L20": 36, "L21": 24, "L22": 6, "L23": 54}


def main():
    ids = tuple(f"L{i:02d}" for i in range(1, 24))
    lines, takes, end = KIT["plan"](AUDIO, SCRIPT, gaps=GAPS, line_ids=ids)

    def at(n, t=0.):
        row = lines[n-1]
        return row["f0"] + round((row["f1"]-row["f0"])*t)

    def done(n):
        return lines[n-1]["f1"]

    beats = dict(
        cold_charge=1, cold_freeze=at(1, .82), rewind=done(1)+6, story=at(2),
        sip=at(3, .12), nia_squint=at(3, .70), nia_point=at(4, .18), hide_cup=done(4)+2,
        wayne_point=at(5, .35), terry_fade=at(5, .55), head_shake=at(6, .12), turn_to_nia=done(6)+2,
        show_meme=at(7, .30), nia_laugh=done(7)+1, arm_hook=done(7)+12,
        walk_in=at(8, .55), wayne_rage=done(8)+6, cafe_door=done(8)+22, exit_clear=done(8)+48,
        trio_out=at(9)-4, mir_wipe=at(9, .55),
        cup_down=at(10, .22), snatch=at(10, .68), kc_grab=at(10, .80),
        to_vent=at(11, .08), at_vent=at(11, .62), mash=at(11, .86),
        blast=done(12)+4, boom=done(12)+12, lightning=done(12)+14, golem_rise=done(12)+20,
        golem_formed=done(12)+60, golem_roar=done(12)+64, golem_step=done(12)+76,
        shove=at(13, .25), fist_raise=at(13, .55), michael_snap=at(14, .02), stalemate=done(14)+2,
        stomp=done(14)+12, duck=at(15, .18), hide=at(15, .32), couple_out=at(15, .48), spot=at(15, .86),
        bolt=done(15)+2, intercept=at(16, .25), book_slam=at(16, .72), wayne_down=at(16, .80),
        silence=done(16), poof=done(17)+2, nia_sits=at(18, .20), pull_up=at(18, .55), dap=done(18)+8,
        dust_off=at(19, .40), couple_exit=done(19)+2, couple_clear=done(19)+34,
        trio_return=at(20), mrm_walk=at(20)+4, mrm_sip=at(20, .45), mrm_exit=done(20)+30,
        dean_storm=at(21)-4, dean_point=at(21, .30), lounge=at(22), chew=at(23, .10), phone_up=at(23, .45),
        groan=done(23)+4, button=done(23)+32, black=end-4,
    )

    mix, note, noise, sweep, groove = (KIT[key] for key in ("mix", "note", "noise", "sweep", "groove"))
    spoken, music, effects, extras = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(4))
    duck = np.ones_like(spoken)
    talking = np.zeros_like(spoken)

    def sec(frame):
        return (frame-1)/FPS

    def smp(frame):
        return (frame-1)*HOP

    def cue(key, data, gain, offset=0.):
        mix(effects, data, sec(beats[key])+offset, gain)

    for row, take in zip(lines, takes):
        a, z = smp(row["f0"]), smp(row["f1"])
        spoken[a:z] = .90*take
        duck[a:z] = .40
        talking[a:z] = 1.
    duck = uniform_filter1d(duck, round(RATE*.06))

    # Non-verbal reactions on the same Adam voices (Audio/EP20/reactions).
    react = {p.stem: sf.read(p, dtype="float32")[0] for p in (AUDIO/"reactions").glob("*.wav")}

    def voice(name, frame, gain, offset=0., length=None, fade=.35):
        clip = react[name][round(offset*RATE):]
        if length:
            clip = clip[:round(length/FPS*RATE)].copy()
        clip = clip.copy()
        fo = min(len(clip), round(fade*RATE))
        clip[len(clip)-fo:] *= np.linspace(1., 0., fo)
        a = smp(frame)
        extras[a:a+len(clip)] += gain*clip[:len(extras)-a]

    voice("Wayne_scream", 8, .80, length=int(beats["cold_freeze"]-12))
    voice("Nia_laugh", beats["nia_laugh"], .75)
    voice("MrM_chuckle", beats["mrm_exit"]-26, .70)
    for name, delay in (("KC_groan", 0), ("Mir_groan", 2), ("Michael_groan", 4)):
        voice(name, beats["groan"]+delay, .62, length=46)
    under = uniform_filter1d(np.where(talking > 0, .40, 1.).astype(np.float32), round(RATE*.08))
    spoken += .85*extras*under

    # Music: cold-open charge, somber pickup, chill comeback, golem bass, warm dap, sitcom button.
    groove(music, 0., sec(beats["cold_freeze"]), 150, "funk")
    for n, t in enumerate(np.arange(0., sec(beats["cold_freeze"])-.1, .2)):
        mix(music, note((38, 38, 45, 41)[n % 4], .17, 18, (1., .5, .25)), t, .40)
    sad = (sec(beats["story"]), sec(at(6, .85)))
    for n, t in enumerate(np.arange(sad[0], sad[1]-.2, .9)):
        for interval, g in ((0, .17), (3, .10), (7, .08)):
            mix(music, note((45, 41, 43, 40)[n % 4]+interval, .85, 2.2, (1., .3, .1)), t, g)
    groove(music, sec(beats["turn_to_nia"]), sec(beats["exit_clear"]), 88, "funk")
    for n, t in enumerate(np.arange(sec(beats["turn_to_nia"]), sec(beats["exit_clear"])-.2, .68)):
        mix(music, note((57, 60, 64, 62)[n % 4], .5, 6, (1., .4, .2)), t, .16)
    for n, t in enumerate(np.arange(sec(beats["trio_out"]), sec(beats["mash"]), .5)):
        mix(music, note((45, 48, 47, 44)[n % 4], .3, 12, (1., .4)), t, .22)
    golem = (sec(beats["boom"]), sec(beats["silence"]))
    groove(music, golem[0], golem[1], 140, "funk")
    for n, t in enumerate(np.arange(golem[0], golem[1]-.1, .214)):
        mix(music, note((33, 33, 40, 36, 33, 31, 36, 38)[n % 8], .2, 14, (1., .7, .35, .15)), t, .46)
        if n % 4 == 0:
            mix(music, sweep(.18, 220, 90), t, .10)
    warm = sec(beats["poof"])+.4
    for interval, g in ((0, .22), (4, .16), (7, .14), (12, .08)):
        mix(music, note(55+interval, 3.2, 1.2, (1., .35, .15)), warm, g)
    groove(music, warm+1.0, sec(beats["lounge"])-.2, 92, "funk")
    groove(music, sec(beats["lounge"]), sec(beats["black"])-.3, 96, "funk")
    for interval, g in ((0, .30), (-12, .22), (7, .12)):
        mix(music, note(48+interval, .5, 5, (1., .4, .2), bend=-30), sec(beats["button"]), g)

    for name, dur, low, high, decay, gain in (
        ("sip", .35, 300, 4000, 9, .22), ("hide_cup", .10, 600, 6000, 28, .14), ("cafe_door", .2, 200, 3000, 14, .22),
        ("snatch", .10, 600, 8000, 30, .30), ("mash", .06, 1500, 9000, 45, .40), ("boom", .9, 30, 1800, 4, .80),
        ("lightning", 1.2, 1500, 12000, 6, .40), ("book_slam", .16, 80, 2500, 22, .70), ("wayne_down", .25, 60, 1400, 12, .50),
        ("poof", .55, 900, 11000, 7, .60), ("dap", .09, 300, 7000, 38, .55),
    ):
        cue(name, noise(dur, low, high, decay), gain)
    cue("rewind", sweep(.6, 2600, 140), .50)
    cue("mash", note(84, .08, 30, (1., .3)), .25)
    cue("blast", sweep(.5, 200, 2400), .45)
    cue("boom", note(28, 1.0, 3, (1., .6, .3)), .70)
    cue("golem_roar", sweep(1.1, 260, 70), .55)
    cue("golem_roar", noise(1.1, 60, 900, 3), .45)
    for k in range(10):
        f = beats["golem_step"] + 18*k
        if f < beats["poof"]:
            mix(effects, note(30, .3, 10, (1., .5)), sec(f), .55)
            mix(effects, noise(.22, 40, 700, 12), sec(f), .40)
    cue("fist_raise", sweep(.4, 120, 400), .30)
    cue("poof", sweep(.5, 1400, 300), .40)
    cue("dap", note(60, .12, 25, (1., .3)), .20)
    cue("dean_storm", noise(.3, 80, 1500, 10), .30)

    # Half a second of dead silence before Wayne's confession.
    a, z = smp(beats["silence"]), smp(at(17))
    music[a-1200:a] *= np.linspace(1., 0., 1200)
    music[a:z] = 0
    effects[a:z] = 0
    bed = .30*music*duck + .58*effects
    bed[-1600:] *= np.linspace(1., 0., 1600)
    master = spoken + bed
    gain = min(1., .94/max(.02, float(np.max(np.abs(master)))))
    for name, track in (("EP20-mix", master), ("EP20-bed", bed)):
        sf.write(AUDIO/(name+".wav"), track*gain, RATE, subtype="PCM_16")
    timeline = dict(fps=FPS, duration=(end-1)/FPS, lines=lines, beats=beats, end=end,
                    gaps=GAPS, dialogue_gain=.90*gain, runtime_ceiling=CEILING)
    if timeline["duration"] + 8/FPS > CEILING:
        raise ValueError("Program and cover exceed Kendal's 2:50 ceiling.")
    (AUDIO/"timeline.json").write_text(json.dumps(timeline, indent=2)+"\n", encoding="utf-8")
    print(f"{timeline['duration']:.3f} seconds, {end-1} frames, {len(lines)} lines")
    for row in lines:
        print(row["id"], row["speaker"], row["f0"], row["f1"], row["f1"]-row["f0"])


if __name__ == "__main__":
    main()

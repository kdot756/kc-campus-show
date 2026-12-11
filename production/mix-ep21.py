"""Frame-lock the approved EP21 dialogue and score the midnight study-room incident."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUDIO = ROOT / "Audio" / "EP21"
SCRIPT = ROOT / "Scripts" / "ep21_the_midterm_all_nighter_KC.md"
KIT = runpy.run_path(str(HERE / "mix-ep12.py"))
FPS, RATE = KIT["FPS"], KIT["RATE"]
HOP = RATE // FPS
GAPS = {"L01": 13, "L05": 4, "L06": 4, "L08": 20, "L09": 7, "L10": 9,
        "L12": 4, "L13": 8, "L14": 16, "L15": 7, "L16": 18, "L17": 5, "L19": 26}


def main():
    lines, takes, end = KIT["plan"](AUDIO, SCRIPT, gaps=GAPS, line_ids=[f"L{i:02}" for i in range(1,20)])

    def at(n, fraction=0):
        row = lines[n-1]
        return row["f0"] + round((row["f1"] - row["f0"]) * fraction)

    beats = dict(freeze=min(68, at(1, .72)), rewind=at(1, 1)+1, study=at(2), phone_show=at(5,.72),
                 door_open=at(6)+3, mir_entry=at(6)+16, mir_clear=at(6,.44), mir_at_wall=at(6,.93),
                 socket_reach=at(7,.60), plug_in=at(8,.58), surge=at(8,.72), paper_lift=at(8,1)+2,
                 born=at(9)+6, stamp_raise=at(10,.25), stamp_hit=at(10,.82),
                 paper_dodge=at(11,.42), lore_point=at(12,.64), hall=at(13), mrm_peek=at(13,.27),
                 mrm_retreat=at(13,.80), dean_walk=at(14)+1, dean_point=at(14,.66),
                 silence=at(14,1), ruling=at(15), book_slam=at(15,.57), freeze_sentinel=at(15,.78),
                 kc_run=at(16)+1, kc_wall=at(16,.58), unplug=at(16,.81), burst=at(16,.89),
                 handbook_lands=at(17)+2, handbook_grab=at(17,.44), pizza_reveal=at(18,.45),
                 phone_up=at(19,.62), groan=at(19,1)+3, button=at(19,1)+12, black=end-4)
    seconds = lambda f: (f-1)/FPS
    samples = lambda f: (f-1)*HOP
    mix, note, noise, sweep, groove = (KIT[k] for k in ("mix", "note", "noise", "sweep", "groove"))
    dialogue, score, foley = (np.zeros((end-1)*HOP, dtype=np.float32) for _ in range(3))
    duck = np.ones_like(dialogue)
    # PA-speaker coloration for the Sentinel, retaining the already pitch-shifted
    # Adam voice and every frame boundary.
    dry = takes[9]
    band = sosfilt(butter(2,(220,3950),fs=RATE,btype="bandpass",output="sos"),dry)
    megaphone = .70*dry + .22*np.tanh(band*5) + .08*np.roll(band,round(.031*RATE))
    head = round(.031*RATE)
    megaphone[:head] = .88*dry[:head] + .12*band[:head]
    megaphone[-240:] *= np.linspace(1.,0.,240)
    megaphone *= np.sqrt(np.mean(dry**2)/np.mean(megaphone**2))
    takes[9] = megaphone.astype(np.float32)
    sf.write(AUDIO/lines[9]["file"],takes[9],RATE,subtype="PCM_16")
    for line, wave in zip(lines, takes):
        a,z = (samples(line[key]) for key in ("f0","f1"))
        dialogue[a:z] = .91*wave
        duck[a:z] = .42
    duck = uniform_filter1d(duck, round(.075*RATE))

    def cue(key, sound, gain):
        mix(foley, sound, seconds(beats[key]), gain)

    groove(score, 0, seconds(beats["freeze"]), 137, "funk")
    groove(score, seconds(beats["study"]), seconds(beats["plug_in"]), 89, "funk")
    for i,t in enumerate(np.arange(seconds(beats["study"]), seconds(beats["plug_in"])-.3, .72)):
        for semitone, gain in ((0,.16),(3,.07),(7,.06)):
            mix(score, note((45, 41, 48, 43)[i%4]+semitone,.65,5,(1,.23,.11)),t,gain)
    groove(score, seconds(beats["born"]), seconds(beats["silence"]), 135, "funk")
    for i,t in enumerate(np.arange(seconds(beats["surge"]),seconds(beats["silence"])-.19,.223)):
        mix(score, note((31,31,38,31,34,34,36,37)[i%8],.22,14,(1,.52,.25)),t,.45)
    for semitone,gain in ((0,.28),(4,.15),(7,.12),(12,.08)):
        mix(score,note(51+semitone,1.65,3,(1,.5,.16)),seconds(beats["burst"])+.23,gain)
    groove(score,seconds(at(17)),seconds(beats["black"])-.28,98,"funk")

    for key, sound, gain in (
        ("freeze",note(29,.28,17,(1,.6),bend=-63),.46),
        ("rewind",sweep(.34,2480,240),.56),
        ("door_open",noise(.28,240,3700,12),.18),
        ("plug_in",noise(.16,720,8800,20),.53),
        ("surge",sweep(.53,190,3340),.43),
        ("paper_lift",noise(.86,420,8550,3.8),.31),
        ("born",note(31,.63,6,(1,.43,.15),bend=-24),.52),
        ("stamp_hit",noise(.30,65,4200,12),.58),
        ("stamp_hit",note(27,.41,10,(1,.55),bend=-51),.65),
        ("paper_dodge",noise(.28,2100,10600,9),.31),
        ("mrm_peek",noise(.21,250,2100,19),.14),
        ("book_slam",noise(.22,120,2800,19),.61),
        ("freeze_sentinel",sweep(.25,970,80),.29),
        ("unplug",noise(.08,860,9600,32),.39),
        ("burst",noise(.84,590,12600,5),.55),
        ("burst",sweep(.40,1380,154),.52),
        ("handbook_lands",noise(.13,110,1940,24),.27),
        ("pizza_reveal",noise(.29,350,4600,13),.16),
        ("phone_up",note(83,.11,18,(1,.3)),.17),
        ("button",note(43,.35,12,(1,.55,.18),bend=-64),.44),
        ("button",note(57,.26,14,(1,.29),bend=25),.30),
    ):
        cue(key,sound,gain)

    # Give the legal reveal a clean half-second before KC breaks the silence.
    a,z = samples(beats["silence"]),samples(beats["ruling"])
    for track in (score,foley):
        track[a-960:a] *= np.linspace(1.,0.,960)
        track[a:z] = 0
    bed = .28*score*duck+.55*foley
    bed[samples(beats["black"])-1600:samples(beats["black"])] *= np.linspace(1.,0.,1600)
    bed[samples(beats["black"]):] = 0
    master = dialogue + bed
    gain = min(1.,.94/max(.02,float(np.max(np.abs(master)))))
    for name,track in (("EP21-mix",master),("EP21-bed",bed)):
        sf.write(AUDIO/(name+".wav"),gain*track,RATE,subtype="PCM_16")
    duration = (end-1)/FPS
    if duration + 8/FPS > 170:
        raise ValueError("Episode including cover exceeds 2:50.")
    timeline = dict(fps=FPS,duration=duration,lines=lines,end=end,beats=beats,gaps=GAPS,
                    dialogue_gain=.91*gain,runtime_ceiling=170)
    (AUDIO/"timeline.json").write_text(json.dumps(timeline,indent=2)+"\n",encoding="utf-8")
    print(f"{duration:.3f}s, {end-1} frames, {len(lines)} dialogue lines")
    for row in lines:
        print(row["id"],row["speaker"],row["f0"],row["f1"])


if __name__ == "__main__":
    main()

"""Lock the Shadow League Controller dialogue and score its frame cues."""
import json
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE=Path(__file__).resolve().parent
AUDIO=HERE.parent/"Audio"/"EP17"
SCRIPT=HERE.parent/"Scripts"/"ep17_the_shadow_league_controller_KC.md"
KIT=runpy.run_path(str(HERE/"mix-ep12.py"))
FPS,RATE=KIT["FPS"],KIT["RATE"]
HOP=RATE//FPS
GAPS={"L01":18,"L04":34,"L07":20,"L10":52,"L14":56,"L17":25}


def main():
    ids=tuple(f"L{i:02d}" for i in range(1,18))
    lines,takes,end=KIT["plan"](AUDIO,SCRIPT,gaps=GAPS,line_ids=ids)

    def at(line,ratio=0):
        row=lines[line-1]
        return row["f0"]+round((row["f1"]-row["f0"])*ratio)

    throw=at(6,.48)
    quiet=at(14,1)
    beats=dict(
        cold_step=at(1,.06), cold_plant=at(1,.39), cold_wind=at(1,.72),
        freeze=at(1,1)-9, rewind=at(1,1),
        strikeout=at(2,.26), empty_desk=at(3,.26), snack_reveal=at(3,.60),
        snack_bite=at(4,.31), wayne_walk=at(4,1)-3, wayne_clear=at(4,1)+27,
        taunt=at(5,.61), stand=at(6)+15, throw=throw,
        wall_hit=min(throw+13,at(6,1)-3), controller_land=at(7,.20),
        kc_walk=at(7)+2, dorm_open=at(7,.46), kc_clear=at(7,1)+8, door_slam=at(7,1)+16,
        shade_reveal=at(8,.46), figure_stop=at(8,1)-8, offer=at(9,.37), snatch=at(9,.76),
        dorm_return=at(10), plug=at(10,1)+3, start_button=at(10,1)+9,
        portal_open=at(10,1)+13, suction=at(10,1)+29, into_screen=at(11)-2,
        void_drop=at(11), void_land=at(11)+13, threat=at(12,.24),
        pitch_fire=at(12,.57), pitch_miss=at(12,.57)+13, pitch_gone=at(12,.57)+21,
        phone=at(13,.30), dive=at(13,.55), slide=at(13,.74), safe=at(13,.88),
        bat_grip=at(14)+3, batter_set=at(14,.78), quiet=quiet, final_pitch=quiet+16,
        swing=quiet+20, grand_slam=quiet+25, roof_hit=quiet+40, white_flash=quiet+42,
        rug_drop=at(15), rug_land=at(15)+14, crumble=at(15)+21,
        dust_end=at(15)+42, bonk_kc=at(16,.70), double_bonk=at(17,1)+3,
        black=end-5,
    )
    timeline = score(AUDIO,lines,takes,end,beats)
    (AUDIO/"timeline.json").write_text(json.dumps(timeline,indent=2)+"\n",encoding="utf-8")
    print(f"{timeline['duration']:.3f} seconds, {end-1} frames, {len(lines)} dialogue lines")


def score(audio,lines,takes,end,beats,*,clear_dialogue=False):
    """Build the existing score against the supplied locked cut."""
    def at(line,ratio=0):
        row=lines[line-1]
        return row["f0"]+round((row["f1"]-row["f0"])*ratio)

    quiet = beats["quiet"]
    voice_gain = .96 if clear_dialogue else .89
    mix,note,noise,sweep,groove=(KIT[key] for key in ("mix","note","noise","sweep","groove"))
    spoken,music,fx=(np.zeros((end-1)*HOP,dtype=np.float32) for _ in range(3))
    duck=np.ones_like(spoken)

    def seconds(frame):
        return (frame-1)/FPS

    def sample(frame):
        return (frame-1)*HOP

    def cue(key,signal,gain):
        mix(fx,signal,seconds(beats[key]),gain)

    for row,take in zip(lines,takes):
        a,b=sample(row["f0"]),sample(row["f1"])
        spoken[a:b]=voice_gain*take
        duck[a:b]=.26 if clear_dialogue else .38
        if not clear_dialogue and row["speaker"]=="Shadow Pitcher":
            mix(fx,take[:-5280],row["start"]+.11,.12)
        if not clear_dialogue and row["speaker"]=="Shadow Figure":
            mix(fx,take[:-3360],row["start"]+.07,.065)
    duck=uniform_filter1d(duck,round(RATE*.054))

    # A small arcade motif, a bass drone under campus, then the stadium riff.
    notes=(60,72,64,67,57,69,62,55)
    groove(music,seconds(at(2)),seconds(at(8)),104,"funk")
    for n,t in enumerate(np.arange(seconds(at(2))+.12,seconds(at(8))-.10,.285)):
        mix(music,note(notes[n%8],.113,23,(1,.12,.25,.05,.10)),t,.22)
    for n,t in enumerate(np.arange(seconds(at(8)),seconds(at(10))-.48,1.47)):
        mix(music,note((38,41,37,40)[n%4],1.37,1.7,(1,.25,.15,.06)),t,.43)
        mix(music,noise(1.31,160,1350,4),t,.045)
    for n,t in enumerate(np.arange(.0,seconds(at(1,1))-.20,.38)):
        mix(music,note((41,42,48,43)[n%4],.29,13,(1,.28,.21,.14,.12)),t,.31)
    groove(music,seconds(at(11)),seconds(quiet),143,"funk")
    for n,t in enumerate(np.arange(seconds(at(11)),seconds(quiet)-.05,.21)):
        pitch=(39,39,46,42,39,42,49,37)[n%8]
        mix(music,note(pitch,.177,24,(1,.74,.40,.31,.12)),t,.52)
        if n%4==0:
            mix(music,note(pitch+12,.15,20,(1,.41,.29)),t,.20)
    for n,t in enumerate(np.arange(seconds(at(15)),seconds(at(17))-.07,.33)):
        mix(music,note(notes[n%8],.151,16,(1,.33,.13)),t,.10)

    cue("cold_wind",sweep(.24,165,740),.27)
    cue("rewind",sweep(.46,2910,78),.53)
    cue("strikeout",note(54,.13,29,(1,.24,.18),bend=-97),.16)
    cue("snack_bite",noise(.21,690,7000,13),.42)
    cue("throw",sweep(.20,496,119),.36)
    cue("wall_hit",noise(.19,146,9250,16),.55)
    cue("wall_hit",note(48,.20,19,(1,.27,.10),bend=-104),.49)
    cue("controller_land",noise(.13,352,8000,35),.33)
    cue("door_slam",noise(.23,102,6020,18),.62)
    cue("shade_reveal",sweep(.63,360,102),.28)
    cue("snatch",noise(.09,410,8500,42),.29)
    cue("plug",noise(.061,790,8600,44),.28)
    cue("start_button",note(89,.13,21,(1.,.51,.16),bend=79),.45)
    cue("portal_open",sweep(.84,95,1520),.49)
    cue("suction",noise(.57,108,6094,4),.51)
    cue("suction",note(33,.63,4,(1,.42,.27),bend=-128),.45)
    cue("void_land",noise(.24,138,6260,14),.41)
    cue("pitch_fire",sweep(.38,215,1720),.46)
    cue("pitch_miss",noise(.15,370,8020,26),.32)
    cue("slide",noise(.36,193,4900,12),.41)
    cue("final_pitch",sweep(.26,253,1260),.36)
    cue("grand_slam",noise(.24,230,11200,21),.60)
    cue("grand_slam",note(77,.25,25,(1,.38,.29),bend=-840),.49)
    cue("roof_hit",noise(.43,172,10400,19),.65)
    cue("roof_hit",note(38,.38,11,(1,.44,.23),bend=-191),.57)
    cue("rug_land",noise(.18,79,2490,15),.38)
    cue("crumble",noise(.53,387,8240,5),.28)
    for k in ("bonk_kc","double_bonk"):
        cue(k,noise(.10,197,6700,33),.48)
        cue(k,note(69,.16,21,(1,.18,.25),bend=-212),.36)
    music[sample(quiet):sample(beats["grand_slam"])]=0
    fx[sample(quiet):sample(beats["final_pitch"])]=0
    bed=.28*music*duck+.56*fx*(.70+.30*duck if clear_dialogue else 1.)
    bed[-912:]*=np.linspace(1.,0.,912)
    master=spoken+bed
    gain=min(1.,.938/max(.02,float(np.max(np.abs(master)))))
    for name,data in (("EP17-bed",bed),("EP17-mix",master)):
        sf.write(audio/(name+".wav"),data*gain,RATE,subtype="PCM_16")
    timeline=dict(fps=FPS,duration=(end-1)/FPS,end=end,lines=lines,gaps=GAPS,beats=beats,
                  dialogue_gain=voice_gain*gain,runtime_ceiling=145)
    if timeline["duration"]+8/FPS>timeline["runtime_ceiling"]:
        raise ValueError("The program and cover exceed the episode ceiling.")
    return timeline


if __name__=="__main__":
    main()
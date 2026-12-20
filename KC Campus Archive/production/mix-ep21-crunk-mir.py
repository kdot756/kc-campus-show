"""Frame-lock Crunk Mir and build the game-night, party, and awkward-silence mixes."""
import json
import runpy
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=ROOT/"Audio"/"EP21"/"CrunkMir"
SCRIPT=ROOT/"Scripts"/"ep21_crunk_mir_KC.md"
KIT=runpy.run_path(str(HERE/"mix-ep12.py"))
FPS,RATE=KIT["FPS"],KIT["RATE"]
STEP=RATE//FPS
GAPS={"L01":15,"L03":4,"L04":4,"L05":28,"L06":6,"L07":4,"L08":35,
      "L09":10,"L10":68,"L11":5,"L12":8,"L13":37,"L14":5,"L15":11,"L16":34}


def main():
    rows,waves,end=KIT["plan"](OUT,SCRIPT,gaps=GAPS,line_ids=[f"L{i:02}" for i in range(1,17)])

    def at(n,p=0):
        row=rows[n-1]
        return row["f0"]+round(p*(row["f1"]-row["f0"]))

    b=dict(cold_freeze=min(at(1,.79),68),rewind=at(1,1)+1,normal=at(2),phone_up=at(3,.48),
           sweat=at(3,.75),urkel=at(4,.25),cup_grab=at(4,.68),gulp=at(5,.69),
           morph=at(5,1)+6,crunk=at(5,1)+17,open_entry=at(6)+15,zoe_entry=at(6)+20,
           zoe_inside=at(7,.13),approach=at(6,.50),smooth=at(7,.65),zoe_laugh=at(8)+2,
           swap_phone=at(8,.63),phone_back=at(8,.87),leave=at(8,.91),clear=at(8,1)+32,
           wing_drop=at(9,.66),wing_land=at(9,.66)+11,bottle_grab=at(10,.25),bottle_chug=at(10,.57),
           party=at(10,1)+6,table_dj=at(10,1)+28,lore=at(11,.63),
           fridge_open=at(12,.24),milk_pick=at(12,.44),tackle=at(12,.72),pin=at(12,.88),
           pour=at(13,.38),milk_drink=at(13,.77),deflate=at(13,1)+6,reset=at(13,1)+23,
           zoe_peek=at(14,.73),panic=at(15)+4,robot=at(16)+3,
           laughs=at(16,1)+4,black=end-4)
    tim=lambda f:(f-1)/FPS
    sample=lambda f:(f-1)*STEP
    note,noise,sweep,groove,mix=(KIT[k] for k in ("note","noise","sweep","groove","mix"))
    voice,music,sfx=(np.zeros((end-1)*STEP,dtype=np.float32) for _ in range(3))
    duck=np.ones_like(voice)
    for row,wave in zip(rows,waves):
        a,z=sample(row["f0"]),sample(row["f1"])
        voice[a:z]=.91*wave
        duck[a:z]=.44
    duck=uniform_filter1d(duck,int(.069*RATE))

    for start,stop in ((1,b["cold_freeze"]),(b["party"],b["deflate"])):
        groove(music,tim(start),tim(stop),134,"funk")
        for i,t in enumerate(np.arange(tim(start),tim(stop)-.10,60/134/2)):
            mix(music,note((35,35,42,35,38,38,45,40)[i%8],.212,13,(1,.52,.40,.12)),t,.59)
            if i%4 in (0,3):
                mix(music,note((71,74,78,73)[(i//4)%4],.12,25,(1,.2,.11)),t,.17)

    groove(music,tim(b["normal"]),tim(b["morph"]),90,"funk")
    groove(music,tim(b["crunk"]),tim(b["party"])-.16,103,"funk")
    for i,t in enumerate(np.arange(tim(b["crunk"]),tim(b["party"])-.14,60/103)):
        for p,g in ((0,.13),(7,.07),(12,.046)):
            mix(music,note((44,51,47,49)[i%4]+p,.23,5,(1,.38,.12)),t,g)

    def hit(k,sound,gain):
        mix(sfx,sound,tim(b[k]),gain)

    for k,s,g in (
        ("rewind",sweep(.40,2630,147),.55),
        ("cup_grab",noise(.12,255,2600,23),.19),
        ("gulp",sweep(.19,410,233),.28),
        ("morph",note(27,.54,6,(1,.55,.29),bend=-51),.68),
        ("morph",noise(.57,118,7660,9),.61),
        ("crunk",sweep(.39,349,1918),.23),
        ("phone_up",note(76,.10,16,(1,.24)),.12),
        ("swap_phone",noise(.085,1100,3700,27),.14),
        ("wing_land",noise(.21,100,4280,16),.37),
        ("bottle_chug",sweep(.21,360,118),.27),
        ("party",note(62,.45,6,(1,.78,.28),bend=84),.39),
        ("party",note(69,.33,7,(1,.62,.31),bend=127),.22),
        ("fridge_open",noise(.22,300,4600,13),.16),
        ("tackle",noise(.26,86,2110,17),.50),
        ("tackle",note(30,.26,10,(1,.42),bend=-45),.43),
        ("pour",noise(.62,310,5940,4),.27),
        ("milk_drink",sweep(.16,532,247),.22),
        ("deflate",sweep(.35,1927,99),.50),
        ("deflate",noise(.19,330,5300,16),.49),
        ("panic",noise(.15,827,4400,23),.30),
        ("panic",sweep(.19,4117,305),.45),
        ("laughs",note(53,.44,18,(1,.48),bend=-45),.33),
    ):
        hit(k,s,g)
    a,z=sample(b["deflate"])-2400,sample(b["deflate"])
    music[a:z]*=np.linspace(1,0,z-a)
    music[z:]=0
    bed=(.34*music*duck+.53*sfx)
    bed[sample(b["black"]):]=0
    master=voice+bed
    gain=min(1.,.94/max(.04,float(np.max(np.abs(master)))))
    for suffix,track in (("mix",master),("bed",bed)):
        sf.write(OUT/f"EP21-{suffix}.wav",gain*track,RATE,subtype="PCM_16")
    duration=(end-1)/FPS
    if duration+8/FPS>170:
        raise ValueError("Picture and cover exceed 2:50.")
    plan=dict(fps=FPS,duration=duration,lines=rows,end=end,beats=b,gaps=GAPS,dialogue_gain=.91*gain)
    (OUT/"timeline.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
    print(f"{duration:.3f}s, {end-1} picture frames, 16 dialogue lines")
    for line in rows:
        print(line["id"],line["speaker"],line["f0"],line["f1"])


if __name__=="__main__":
    main()

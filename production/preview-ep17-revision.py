"""Check the corrected coverage and speech in a short preview from the revision frames."""
import json
import runpy
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BLENDER=HERE/"blender"
REPORTS=BLENDER/"renders"/"EP17"/"Revised"
AUDIO=ROOT/"Audio"/"Revisions"/"EP17"
STAGE=Path("C:/Users/kenda/OpenBot/Shared/KC Campus Show/EP17 Shadow League/Revised Review")


def main():
    plan=json.loads((AUDIO/"timeline.json").read_text(encoding="utf-8"))
    audit=json.loads((REPORTS/"continuity.json").read_text(encoding="utf-8"))
    frames=BLENDER/"frames_ep17_revised"
    assert audit["contact_pass"] and audit["exit_pass"] and not audit["intersections"]
    assert (frames/"scene-sha256.txt").read_text(encoding="utf-8").strip()==audit["source_sha256"]
    b=plan["beats"]
    stages=(
        (plan["lines"][2]["f0"]-23,plan["lines"][2]["f0"]+51),
        (b["wall_hit"]-13,b["wall_hit"]+12),
        (b["plug"]-3,b["portal_open"]+8),
    )
    ff=runpy.run_path(str(HERE/"assemble-ep05.py"))["ff"]
    work=REPORTS/"preview"
    work.mkdir(exist_ok=True)
    STAGE.mkdir(exist_ok=True,parents=True)
    clips=[]
    for index,(first,until) in enumerate(stages,1):
        part=work/f"proof-{index}.mp4"
        assert all((frames/f"f{f:04d}.jpg").is_file() for f in range(first,until))
        ff("-framerate","30","-start_number",first,"-i",frames/"f%04d.jpg",
           "-ss",f"{(first-1)/30:.7f}","-i",AUDIO/"EP17-mix.wav",
           "-t",f"{(until-first)/30:.7f}","-map","0:v:0","-map","1:a:0",
           "-vf","scale=540:960:flags=lanczos,setsar=1,format=yuv420p",
           "-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k",
           "-ar","48000","-ac","2",part)
        clips.append(part)
    sequence=work/"preview.ffconcat"
    sequence.write_text("ffconcat version 1.0\n"+"".join(f"file '{p.name}'\n" for p in clips),encoding="utf-8")
    final=STAGE/"EP17 revised picture and voice preview.mp4"
    ff("-f","concat","-safe","0","-i",sequence,"-c","copy","-movflags","+faststart",final)
    ff("-v","error","-xerror","-i",final,"-f","null","NUL")

    photo=Image.new("RGB",(810,1000),"#171A27")
    draw=ImageDraw.Draw(photo)
    title=ImageFont.truetype("/opt/kc/fonts/calibrib.ttf",25)
    label_font=ImageFont.truetype("/opt/kc/fonts/calibrib.ttf",19)
    before=BLENDER/"frames_ep17"
    labels=("Drywall hit","Console connection","Start press")
    for row,(folder,targets,text) in enumerate(((before,(652,1079,1085),"Original"),
                                                (frames,(b["wall_hit"],b["plug"],b["start_button"]),"Revised"))):
        draw.text((15,13+row*500),text,font=title,fill="#F9F5FF")
        for col,(f,label) in enumerate(zip(targets,labels)):
            with Image.open(folder/f"f{f:04d}.jpg") as im:
                im.thumbnail((226,406),Image.Resampling.LANCZOS)
                photo.paste(im,(col*270+(270-im.width)//2,50+row*500))
            draw.text((col*270+22,465+row*500),f"{label} · {(f-1)/30:.2f}s",font=label_font,fill="#F9F5FF")
    photo.save(STAGE/"EP17 corrected camera comparison.jpg",quality=94,optimize=True)
    shutil.copyfile(REPORTS/"continuity.json",STAGE/"EP17 revised continuity.json")
    print(f"Preview checked at the new drywall and console timestamps. {final.name}")


if __name__=="__main__":
    main()

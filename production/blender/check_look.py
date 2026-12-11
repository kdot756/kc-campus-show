"""Future v2.1 look gate; legacy <=EP33 unchanged unless --v21.
Keep RMS >=.15, saturation >=.22, white <=.45, hook <=60 static frames,
dialogue <=75 frames, rotation >=10deg/3 poses, caps >=86px at 1920.
Calibration: EP12/EP32 nonblack RMS minima .137657/.204492 cannot separate
with a minimum threshold. White maxima .344076/.601902 do separate at .45.
EP12 moves 6.556m; EP32 repeats .100m drift for 176f. Meaningful camera
change is .25m/5deg/3mm. EP32 caps 32.15px; EP12 has no label to fit.
Full reference calibration is partial; see qa/v21-calibration-report.txt.
"""
import re, runpy, sys
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
scene=bpy.context.scene
ep=str(scene.get('episode',scene.get('episode_id','')))
number=re.search(r'\d+',ep)
kind=Path(__file__).stem.removeprefix('check_')
if number and int(number[0])<=33 and '--v21' not in sys.argv:
    runpy.run_path(str(HERE/('check_'+kind+'_v2.py')),run_name='__main__')
else:
    from qa_v21 import main
    main(kind)

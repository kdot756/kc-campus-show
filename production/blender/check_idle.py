"""Future v2.1 idle/arms gate; legacy <=EP33 unchanged unless --v21.
Chosen editorial limits unchanged: still >30f at <.5deg / 2mm;
arms raised >45deg, difference <15deg, facing <=20deg for >12f while
visibly speaking. Explicit bounded ARMS_UP_* or Mir-only MIR_FREEZE*
exceptions require matching markers. Historical runs are reported rather
than fitted away; 12/13-frame synthetic boundary fixtures pass.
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

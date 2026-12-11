"""Future minimums: interior/common-room 8 props +2 wall details, colored
walls; exterior/common-room >=2 visible extra outfits. Historic scenes
lack count metadata, so no calibrated PASS is claimed. Keep these minima.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from qa_v21 import main
main('dressing')

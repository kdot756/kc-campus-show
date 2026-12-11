"""Use the finished scene for the main cover, alternate cover and feed crops."""
import runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/"Videos"/"EP16"/"cover"
design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]

if __name__=="__main__":
    design("raw-A.png","Short-cover","CURVEBALL!",1380,"#FFF5E4",folder=FOLDER,
           glow_color="#78E5FF",ink="#1D2D41")
    design("raw-B.png","alt-cover-snap","COACH SNAPPED!",1455,"#FFD697",folder=FOLDER,
           glow_color="#E79532",ink="#2B2432")
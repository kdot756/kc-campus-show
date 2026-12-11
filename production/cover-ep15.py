"""Compose the two EP15 cover designs and portrait feed crops."""
import runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/"Videos"/"EP15"/"cover"
design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]

if __name__=="__main__":
    design("raw-A.png","Short-cover","RIZZ CHIP!",1285,"#FFF3F9",folder=FOLDER,
           glow_color="#C465FA",ink="#2D1847")
    design("raw-B.png","alt-cover-kelp","DON'T SPILL IT!",1495,"#A6FFE7",folder=FOLDER,
           glow_color="#936BFF",ink="#252339")

"""Finish and crop both native-size Episode 18 cover compositions."""
import runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/"Videos"/"EP18"/"cover"
design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]


def build(folder=FOLDER):
    design("raw-A.png","Short-cover","BURNA MODE",1399,"#FFF0CB",folder=folder,
           glow_color="#E96A46",ink="#2D161E")
    design("raw-B.png","alt-cover-game-night","GAME NIGHT",1445,"#F3F9EA",folder=folder,
           glow_color="#599B8C",ink="#29243E")


if __name__=="__main__":
    build()

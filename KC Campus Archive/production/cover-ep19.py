"""Finish and crop both native-size Episode 19 cover compositions."""
import runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/"Videos"/"EP19"/"cover"
design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]


def build(folder=FOLDER):
    design("raw-A.png","Short-cover","CAUGHT, GANG",1420,"#FFF3D6",folder=folder,
           glow_color="#E0473C",ink="#2A1416")
    design("raw-B.png","alt-cover-shes-going","SHE'S GOING?",1450,"#F2F8FF",folder=folder,
           glow_color="#7FA8E0",ink="#1D2740")


if __name__=="__main__":
    build()
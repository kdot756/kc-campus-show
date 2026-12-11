"""Compose the two EP21 full-size covers and their feed crops."""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent/"Videos"/"EP21"/"cover"
design = runpy.run_path(str(HERE/"cover-ep12.py"))["design"]


def build():
    design("raw-A.png","Short-cover","POP QUIZ?!",1420,"#FFEDB7",folder=FOLDER,
           glow_color="#FF4D7A",ink="#361828")
    design("raw-B.png","alt-cover-its-midnight","IT'S MIDNIGHT",1420,"#DDF5FF",folder=FOLDER,
           glow_color="#399CFF",ink="#201F45")


if __name__=="__main__":
    build()

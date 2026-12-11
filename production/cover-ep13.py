"""Set the two portrait cover treatments for the Laundry Portal."""

from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/"Videos"/"EP13"/"cover"
design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]

if __name__=="__main__":
    design("raw-A.png","Short-cover","WASHER PORTAL!",1264,"#F8F5DB",folder=FOLDER,glow_color="#5BDFFF",ink="#142840")
    design("raw-B.png","alt-cover-lab-four","LAB 4 OPENS",1355,"#FFC58A",folder=FOLDER,glow_color="#71D9FF",ink="#163245")

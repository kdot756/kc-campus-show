
"""Two cover treatments for The 3 AM Dining Hall Cook-Off."""

from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/"Videos"/"EP14"/"cover"
design=runpy.run_path(str(HERE/"cover-ep12.py"))["design"]

if __name__ == "__main__":
    design("raw-A.png","Short-cover","GHOST CHEF!",1248,"#FFF4C7",folder=FOLDER,
           glow_color="#5FE995",ink="#19392F")
    design("raw-B.png","alt-cover-3am","3 AM COOK-OFF",1312,"#FFE18B",folder=FOLDER,
           glow_color="#61DEA5",ink="#223A37")

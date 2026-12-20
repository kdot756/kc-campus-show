"""Finish the main and alternate portraits and their feed-size crops."""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent/"Videos"/"EP17"/"cover"
design = runpy.run_path(str(HERE/"cover-ep12.py"))["design"]

if __name__=="__main__":
    design("raw-A.png","Short-cover","PLAY FOR YOUR SOUL",1392,"#FFF4ED",folder=FOLDER,
           glow_color="#B47AFF",ink="#241A37")
    design("raw-B.png","alt-cover-gamepad","CURSED GAMEPAD",1448,"#F1E3FF",folder=FOLDER,
           glow_color="#B77AF2",ink="#20182F")

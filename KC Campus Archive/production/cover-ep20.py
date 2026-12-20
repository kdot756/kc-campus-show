"""Finish and crop both native-size Episode 20 cover compositions (EP12 cover design)."""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent/"Videos"/"EP20"/"cover"
design = runpy.run_path(str(HERE/"cover-ep12.py"))["design"]


def build(folder=FOLDER):
    design("raw-A.png", "Short-cover", "CAP GOLEM?!", 1420, "#FFF3D6", folder=folder,
           glow_color="#E0473C", ink="#2A1416")
    design("raw-B.png", "alt-cover-liquidate-the-lie", "LIQUIDATE THE LIE", 1450, "#F2F8FF", folder=folder,
           glow_color="#E0473C", ink="#2A1416")


if __name__ == "__main__":
    build()

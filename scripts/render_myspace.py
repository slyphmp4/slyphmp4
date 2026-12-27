"""Render the MySpace profile using the original art, preserving individual links."""
from pathlib import Path
from PIL import Image, ImageSequence
import sys

ASSETS = Path(__file__).resolve().parents[1] / "assets"
OUT = ASSETS / "myspace"
OUT.mkdir(parents=True, exist_ok=True)
W,H = 848,779
with Image.open(ASSETS / "myspace-background.webp") as source:
    bg = source.convert("RGB").resize((W,H),Image.Resampling.LANCZOS)

def still(name,box,overlay=None):
    p=bg.crop(box)
    if overlay:
        file,x,y=overlay
        with Image.open(ASSETS/file) as im:
            p.paste(im.convert("RGB"),(x-box[0],y-box[1]))
    target=OUT/name
    if target.exists():
        with Image.open(target) as old:
            if old.convert("RGB").tobytes()==p.tobytes():
                return
    p.save(target,optimize=True)

def animated(name,box,file,x,y):
    frames=[];durations=[]
    with Image.open(ASSETS/file) as im:
        for frame in ImageSequence.Iterator(im):
            p=bg.crop(box)
            p.paste(frame.convert("RGB"),(x-box[0],y-box[1]))
            frames.append(p)
            durations.append(frame.info.get("duration",100))
    frames[0].save(OUT/name,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=1,optimize=True)

still("header.png",(0,0,W,256),("webcore-cards-v3.png",210,50))
if "--header-only" not in sys.argv:
    still("likes-left.png",(0,256,210,387))
    still("likes-right.png",(638,256,W,387))
    # Absorb the 16px spacer into the support row to avoid GitHub line-height gaps.
    animated("patreon-v4.gif",(0,387,424,439),"patreon-kitty-v4.gif",270,411)
    animated("donation-alerts.gif",(424,387,W,439),"donation-alerts-cat-v2.gif",428,411)
    animated("photo.gif",(0,439,W,707),"webcore-photo-v3.gif",240,447)
    animated("counter-rust-v4.gif",(0,707,349,741),"rust-blinkie-v4.gif",259,714)
    animated("counter-java-v3.gif",(349,707,439,741),"java-blinkie-v2.gif",349,714)
    still("counter-right-v2.png",(589,707,W,741))
    still("footer.png",(0,741,W,H))

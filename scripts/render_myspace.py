"""Render the MySpace profile using the original art, preserving individual links."""
from pathlib import Path
from PIL import Image, ImageSequence
import sys

ASSETS = Path(__file__).resolve().parents[1] / "assets"
OUT = ASSETS / "myspace"
OUT.mkdir(parents=True, exist_ok=True)
W,H = 848,636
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

still("header.png",(0,0,W,260),("webcore-cards-v3.png",210,50))
if "--header-only" not in sys.argv:
    animated("patreon.gif",(0,260,424,296),"patreon-kitty-v2.gif",270,268)
    animated("donation-alerts.gif",(424,260,W,296),"donation-alerts-cat-v2.gif",428,268)
    animated("photo.gif",(0,296,W,564),"webcore-photo-v3.gif",240,304)
    still("counter-left.png",(0,564,349,584))
    still("counter-right.png",(499,564,W,584))
    still("footer.png",(0,584,W,H))

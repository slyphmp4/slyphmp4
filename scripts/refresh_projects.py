"""Refresh only the projects.dir interior of the approved webcore panel."""
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OWNER = "slyphmp4"
ASSET = Path(__file__).resolve().parents[1] / "assets/webcore-cards-v3.png"

def font(name, size):
    path = subprocess.check_output(["fc-match", "-f", "%{file}", name], text=True)
    return ImageFont.truetype(path, size)

def recent():
    data = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{OWNER}/repos?type=owner&sort=pushed&direction=desc&per_page=100&page={page}"
        headers = {"Accept":"application/vnd.github+json","User-Agent":"slyphmp4-webcore-profile"}
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as res:
            batch = json.load(res)
        if not isinstance(batch, list):
            raise ValueError("Invalid response")
        data.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return sorted((r for r in data if not r.get("private") and not r.get("archived") and r["name"].lower()!=OWNER.lower() and r.get("pushed_at")), key=lambda r:r["pushed_at"], reverse=True)[:3]

def text(im, xy, value, color, face):
    mask = Image.new("1", im.size)
    ImageDraw.Draw(mask).text(xy, value, font=face, fill=1)
    im.paste((color,color,color,255),(0,0,*im.size),mask)

def folder(d,x,y):
    d.rectangle((x,y+3,x+11,y+10),fill=(201,)*3,outline=(55,)*3)
    d.rectangle((x,y+1,x+5,y+3),fill=(201,)*3,outline=(55,)*3)
    d.line([(x+1,y+4),(x+10,y+4)],fill=(250,)*3)
    d.line([(x+1,y+5),(x+1,y+9)],fill=(240,)*3)

def main():
    rows = recent()
    if len(rows) != 3:
        raise RuntimeError("Expected three eligible public repositories; preserve previous panel")
    im = Image.open(ASSET).convert("RGBA")
    if im.size != (428,200):
        raise ValueError("Unexpected panel size")
    before = im.tobytes()
    d = ImageDraw.Draw(im)
    d.rectangle((4,127,239,184),fill=(250,250,250,255))
    sans, mono = font("Liberation Sans:style=Regular",11),font("DejaVu Sans Mono:style=Book",8)
    for i,r in enumerate(rows):
        y = 129+i*18
        folder(d,9,y+1)
        stamp = r["pushed_at"]
        date = stamp[5:10].replace("-","/")+" "+stamp[11:16]+"Z"
        dx = 235-round(mono.getlength(date))
        name = r["name"]
        if sans.getlength(name)>dx-32:
            while name and sans.getlength(name+"…")>dx-32:
                name=name[:-1]
            name += "…"
        text(im,(26,y+1),name,19,sans)
        text(im,(dx,y+3),date,77,mono)
        if i<2:
            d.line([(8,y+16),(235,y+16)],fill=(218,218,218,255))
    if im.tobytes()!=before:
        im.save(ASSET)
if __name__ == "__main__":
    main()

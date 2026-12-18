"""Refresh only the projects.dir interior; retain the approved pixel artwork."""
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont

OWNER = "slyphmp4"
DISPLAY_TZ = timezone(timedelta(hours=2))
ASSET = Path(__file__).resolve().parents[1] / "assets/webcore-cards-v3.png"


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "slyphmp4-webcore-profile"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=headers), timeout=30) as res:
        return json.load(res)


def pages(path):
    separator = "&" if "?" in path else "?"
    page = 1
    while True:
        batch = api(f"{path}{separator}per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError("Invalid GitHub response")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def profile_date(branch):
    from urllib.parse import quote
    # A generated image commit must not count as a new profile update.
    for item in pages(f"/repos/{OWNER}/{OWNER}/commits?sha={quote(branch, safe='')}"):
        commit = item["commit"]
        logins = [(item.get(role) or {}).get("login", "") for role in ("author", "committer")]
        if any(login.lower() == "github-actions[bot]" for login in logins):
            continue
        if commit["message"].splitlines()[0].startswith("Refresh projects.dir"):
            continue
        return commit["committer"]["date"]
    return None


def recent():
    rows = []
    for repo in pages(f"/users/{OWNER}/repos?type=owner&sort=pushed&direction=desc"):
        if repo.get("private") or repo.get("archived") or not repo.get("pushed_at"):
            continue
        stamp = repo["pushed_at"]
        if repo["name"].lower() == OWNER.lower():
            stamp = profile_date(repo["default_branch"])
        if stamp:
            rows.append({"name": repo["name"], "pushed_at": stamp})
    return sorted(rows, key=lambda r: (r["pushed_at"], r["name"].lower()), reverse=True)[:3]


def font(name, size):
    path = subprocess.check_output(["fc-match", "-f", "%{file}", name], text=True)
    return ImageFont.truetype(path, size)


def text(im, xy, value, color, face):
    mask = Image.new("1", im.size)
    ImageDraw.Draw(mask).text(xy, value, font=face, fill=1)
    im.paste((color, color, color, 255), (0, 0, *im.size), mask)


def folder(d, x, y):
    d.rectangle((x, y+3, x+11, y+10), fill=(201,)*3, outline=(55,)*3)
    d.rectangle((x, y+1, x+5, y+3), fill=(201,)*3, outline=(55,)*3)
    d.line([(x+1, y+4), (x+10, y+4)], fill=(250,)*3)
    d.line([(x+1, y+5), (x+1, y+9)], fill=(240,)*3)


def render(rows):
    if len(rows) != 3:
        raise RuntimeError("Expected three eligible public repositories; preserve previous panel")
    with Image.open(ASSET) as source:
        im = source.convert("RGBA")
    if im.size != (428, 200):
        raise ValueError("Unexpected panel size")
    before = im.tobytes()
    d = ImageDraw.Draw(im)
    d.rectangle((4, 127, 239, 184), fill=(250, 250, 250, 255))
    sans = font("Liberation Sans:style=Regular", 11)
    mono = font("DejaVu Sans Mono:style=Book", 8)
    for i, r in enumerate(rows):
        y = 129+i*18
        folder(d, 9, y+1)
        stamp = r["pushed_at"]
        local = datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(DISPLAY_TZ)
        date = local.strftime("%m/%d %H:%M") + "+02"
        dx = 235-round(mono.getlength(date))
        name = r["name"]
        if sans.getlength(name) > dx-32:
            while name and sans.getlength(name+"…") > dx-32:
                name = name[:-1]
            name += "…"
        text(im, (26, y+1), name, 19, sans)
        text(im, (dx, y+3), date, 77, mono)
        if i < 2:
            d.line([(8, y+16), (235, y+16)], fill=(218, 218, 218, 255))
    if im.tobytes() != before:
        im.save(ASSET)
        return True
    return False


def main():
    rows = recent()
    print("Latest repositories (UTC):", json.dumps(rows, ensure_ascii=False))
    print("Panel changed:", render(rows))


if __name__ == "__main__":
    main()

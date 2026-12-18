"""Publish the header at a content-addressed URL to prevent stale image caches."""
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / "assets/myspace/header.png"
README = ROOT / "README.md"
PATTERN = r'(?<=src="\./assets/myspace/)header(?:-[0-9a-f]{40})?\.png(?=")'

def main():
    digest = subprocess.check_output(
        ["git", "hash-object", str(HEADER)], cwd=ROOT, text=True
    ).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", digest):
        raise ValueError("Unexpected header hash")
    new = f"header-{digest}.png"
    content = README.read_text(encoding="utf-8")
    matches = re.findall(PATTERN, content)
    if len(matches) != 1:
        raise ValueError("Expected exactly one profile header image")
    old = matches[0]
    target = HEADER.with_name(new)
    if not target.exists() or target.read_bytes() != HEADER.read_bytes():
        shutil.copyfile(HEADER, target)
    if old != new:
        README.write_text(re.sub(PATTERN, new, content), encoding="utf-8")
        # Retain the previous version for visitors with a cached README.
        for file in HEADER.parent.glob("header-*.png"):
            if re.fullmatch(r"header-[0-9a-f]{40}\.png", file.name) and file.name not in {old, new}:
                file.unlink()
    print("Published header:", new)

if __name__ == "__main__":
    main()

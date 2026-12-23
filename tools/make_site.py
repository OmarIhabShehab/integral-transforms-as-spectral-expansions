"""Turn the single-file talk into a website that loads one slide at a time.

    python tools/make_site.py dist/talk.html site

The videos embedded in talk.html are written unchanged to site/videos/ and
site/index.html points to them. Give a new folder as the target: the site/
folder of this repository holds its own player and would be overwritten.
"""

import base64
import re
import sys
from pathlib import Path

TITLE = "Integral Transforms as Spectral Expansions"


def main(source: str, target: str) -> None:
    html = Path(source).read_text(encoding="utf-8")
    videos = Path(target) / "videos"
    videos.mkdir(parents=True, exist_ok=True)
    count = 0

    def extract(match: re.Match) -> str:
        nonlocal count
        count += 1
        name = f"{count:03d}.mp4"
        (videos / name).write_bytes(base64.b64decode(match[1], validate=True))
        return f"videos/{name}"

    html = re.sub(r"data:video/mp4;base64,([A-Za-z0-9+/=]+)", extract, html)
    if not count:
        sys.exit(f"no embedded videos found in {source}")
    html = html.replace("<title>Manim Slides</title>", f"<title>{TITLE}</title>")
    (Path(target) / "index.html").write_text(html, encoding="utf-8")
    print(f"{count} videos -> {target}")


if __name__ == "__main__":
    main(*sys.argv[1:])

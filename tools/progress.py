"""Progress of the parallel 4K build (tools/build_parallel.sh).

    python3 tools/progress.py            one snapshot
    watch -n 15 python3 tools/progress.py   live view (Ctrl+C to quit)

Per scene: queued / rendering / done, with the share of its frames already
written. Overall: share of all frames, and a rough time left from the speed
between runs of this viewer.
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / ".work" / "build4k.log"
LOGS = ROOT / ".work" / "logs"
CACHE = ROOT / ".work" / "progress_cache.json"
RES, FPS = "2160p60", 60
SCENES = [("s01_intro", "IntroScene"), ("s02_basis", "BasisScene"), ("s03_fourier", "FourierScene"),
          ("s04_laplace", "LaplaceScene"), ("s05_hankel", "HankelScene"), ("s06_mellin", "MellinScene"),
          ("s07_general", "GeneralScene"), ("s08_kontorovich", "KontorovichScene"),
          ("s09_mehler", "MehlerScene"), ("s10_close", "CloseScene")]
# how heavy a frame is, relative to an average one (the portraits are slow)
WEIGHT = {"CloseScene": 6.0}


def duration(f: Path, cache: dict) -> float:
    key = f"{f}:{f.stat().st_size}"
    if key not in cache:
        try:
            out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", str(f)], stderr=subprocess.DEVNULL)
            cache[key] = float(out)
        except (subprocess.CalledProcessError, ValueError):
            return 0.0  # still being written
    return cache[key]


def expected_seconds(cls: str, cache: dict) -> float:
    key = f"expected:{cls}"
    if key not in cache:
        slides = json.load(open(ROOT / "slides" / f"{cls}.json"))["slides"]
        cache[key] = sum(duration(ROOT / s["file"], cache) for s in slides)
    return cache[key]


def frames_this_run(cls: str, part: Path, cache: dict) -> float:
    """Frames of the pieces this run has reused from cache or written, from the scene's log."""
    f = LOGS / f"{cls}.log"
    if not f.exists():
        return 0.0
    flat = re.sub(r"\s+", "", f.read_text(errors="ignore").replace("\r", "\n"))
    names = set(re.findall(r"hash:([0-9a-f]{40,})\)", flat))
    names |= set(re.findall(r"([0-9a-f]{40,})\.mp4", flat))
    total = 0.0
    for n in names:
        mp4 = part / f"{n}.mp4"
        if mp4.exists():
            total += duration(mp4, cache) * FPS
    return total


def current_bar(cls: str):
    """(text, frames of the animation in progress) from the tail of the scene's log."""
    f = LOGS / f"{cls}.log"
    if not f.exists():
        return "", 0
    tail = f.read_bytes()[-6000:].decode(errors="ignore").replace("\r", "\n").splitlines()
    for line in reversed(tail):
        if "Concatenating animations" in line or "Reversing" in line:
            m = re.search(r"(\d+)/(\d+) \[", line) if "Concatenating" in line else None
            extra = f" {m.group(1)}/{m.group(2)} slides" if m else ""
            return f"frames done; making slide videos + reversed copies{extra}", 0
        m = re.search(r"Animation (\d+).*?(\d+)/(\d+) \[", line)
        if m:
            return f"animation {m.group(1)}: {m.group(2)}/{m.group(3)} frames", int(m.group(2))
    return "", 0


def main():
    cache = json.load(open(CACHE)) if CACHE.exists() else {}
    log = "".join(f.read_text(errors="ignore") for f in sorted(LOG.parent.glob("build4k*.log")))
    now = time.time()
    rows, tot_w, done_w = [], 0.0, 0.0
    for folder, cls in SCENES:
        exp = expected_seconds(cls, cache) * FPS
        part = ROOT / "media" / "videos" / folder / RES / "partial_movie_files" / cls
        got = frames_this_run(cls, part, cache)
        if f"done  {cls}" in log:
            state, got = "done", exp
        elif f"FAIL  {cls}" in log:
            state = "FAILED"
        elif f"start {cls}" in log:
            state = "rendering"
        else:
            state = "queued"
        if state == "queued":
            got = 0.0  # its log, if any, is from an earlier run
        cur, cur_frames = current_bar(cls) if state == "rendering" else ("", 0)
        got += cur_frames
        frac = min(got / exp, 1.0) if exp else 0.0
        if state == "rendering":
            frac = min(frac, 0.99)
        w = WEIGHT.get(cls, 1.0)
        tot_w += exp * w
        done_w += exp * w * frac
        rows.append((cls, state, frac, cur))
    json.dump(cache, open(CACHE, "w"))

    bar = lambda f, n=24: "#" * round(f * n) + "." * (n - round(f * n))
    print(f"4K build progress   {time.strftime('%H:%M:%S')}\n")
    for cls, state, frac, cur in rows:
        print(f"  {cls:17s} {state:9s} [{bar(frac)}] {100 * frac:5.1f}%  {cur}")
    overall = done_w / tot_w if tot_w else 0.0
    print(f"\n  overall (weighted by frame cost): [{bar(overall, 40)}] {100 * overall:5.1f}%")
    if "all done" in log:
        print("\n  FINISHED: dist/talk.html and dist/talk.pptx are ready")
    elif "exporting" in log:
        print("\n  all scenes rendered; now writing dist/talk.html and dist/talk.pptx (~10 min)")
    else:
        # speed: straight-line fit through this viewer's snapshots of the last 10 minutes
        snaps = [x for x in cache.get("snaps", []) if now - x[0] < 600 and x[1] <= overall + 0.005]
        snaps.append([now, overall])
        cache["snaps"] = snaps
        json.dump(cache, open(CACHE, "w"))
        span = snaps[-1][0] - snaps[0][0]
        if len(snaps) >= 3 and span >= 60:
            n = len(snaps)
            mt = sum(x[0] for x in snaps) / n
            mf = sum(x[1] for x in snaps) / n
            slope = sum((x[0] - mt) * (x[1] - mf) for x in snaps) / sum((x[0] - mt) ** 2 for x in snaps)
            if slope > 0:
                left = (1 - overall) / slope
                done_at = time.strftime("%H:%M", time.localtime(now + left + 600))
                print(f"  rough time left: {int(left // 3600)} h {int(left % 3600 // 60):02d} min + ~10 min export"
                      f"  (done around {done_at}; speed from the last {int(span // 60)} min)")
            else:
                print("  time left: no progress in the last few minutes")
        else:
            print(f"  time left: collecting speed ({int(span)} s of the 60 s needed); keep this running with watch")


if __name__ == "__main__":
    main()

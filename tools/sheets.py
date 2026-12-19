"""Review sheets: one row per slide, N evenly spaced frames (first to last).

    uv run python tools/sheets.py Scene [Scene ...]

Writes .work/review/<Scene>_<k>.png with ROWS slides per sheet.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".work" / "review"
N, ROWS, TW = 6, 5, 320


def count(path):
    return int(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v",
                                        "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for sc in sys.argv[1:]:
        slides = json.load(open(ROOT / "slides" / f"{sc}.json"))["slides"]
        rows = []
        for i, s in enumerate(slides):
            f = ROOT / s["file"]
            n = count(f)
            idx = sorted({round(k * (n - 1) / (N - 1)) for k in range(N)})
            while len(idx) < N:
                idx.append(idx[-1])
            sel = "+".join(f"eq(n\\,{j})" for j in sorted(set(idx)))
            row = OUT / f"_{sc}_{i:02d}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf",
                            f"select='{sel}',scale={TW}:-1,tile={N}x1:padding=4:color=white",
                            "-frames:v", "1", "-fps_mode", "passthrough", str(row)], check=True)
            rows.append(row)
        for k in range(0, len(rows), ROWS):
            chunk = rows[k:k + ROWS]
            args = []
            for r in chunk:
                args += ["-i", str(r)]
            filt = "".join(f"[{j}]" for j in range(len(chunk))) + f"vstack=inputs={len(chunk)}" if len(chunk) > 1 \
                else "null"
            subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", filt,
                            str(OUT / f"{sc}_{k // ROWS}.png")], check=True)
        for r in rows:
            r.unlink()
        print(sc, len(slides), "slides")


if __name__ == "__main__":
    main()

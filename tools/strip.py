"""Save frames a..b of one slide side by side: strip.py Scene slide a b out.png"""
import json, subprocess, sys
sc, i, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
f = json.load(open(f"slides/{sc}.json"))["slides"][i]["file"]
n = b - a + 1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf",
                f"select='between(n\\,{a}\\,{b})',scale=320:-1,tile={n}x1", "-frames:v", "1", "-fps_mode", "passthrough", out], check=True)

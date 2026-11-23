#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Side-by-side check of the reference and the remake at the same moments.

    compare.py <ref.mp4> <remake.mp4> [--out work/compare.jpg] [--n 8] [--relative]

Rows = timestamps, left = reference, right = remake. Default samples the same
absolute seconds; --relative samples the same fraction of each (for different lengths).
Read the result as an image before sending anything.
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("ref")
ap.add_argument("mine")
ap.add_argument("--out", default="work/compare.jpg")
ap.add_argument("--n", type=int, default=8)
ap.add_argument("--relative", action="store_true")
a = ap.parse_args()


def dur(f):
    return float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-of", "json", f],
                                           capture_output=True, text=True).stdout)["format"]["duration"])


dr, dm = dur(a.ref), dur(a.mine)
tmp = tempfile.mkdtemp()
TW, TH = 300, 534
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
except OSError:
    F = ImageFont.load_default()
im = Image.new("RGB", (TW * 2 + 10, a.n * (TH + 28)), "black")
d = ImageDraw.Draw(im)
for i in range(a.n):
    frac = (i + 0.5) / a.n
    for j, (f, D) in enumerate(((a.ref, dr), (a.mine, dm))):
        t = frac * D if a.relative else min(frac * min(dr, dm), D - 0.05)
        p = f"{tmp}/{i}_{j}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1",
                        "-vf", f"scale={TW}:{TH}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={TW}:{TH}:-1:-1",
                        p])
        x, y = j * (TW + 10), i * (TH + 28)
        if os.path.exists(p):
            im.paste(Image.open(p), (x, y + 28))
        d.text((x + 6, y + 4), f"{'ref' if j == 0 else 'remake'} {t:.2f}s", font=F, fill="yellow")
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
im.save(a.out, quality=85)
print(a.out)

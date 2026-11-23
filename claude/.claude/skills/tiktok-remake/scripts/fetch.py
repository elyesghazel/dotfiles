#!/usr/bin/env python3
"""Download a TikTok (or Reel / Short / any yt-dlp URL) plus its metadata.

    fetch.py <url> [--out ref] [--name ref]

Writes <out>/<name>.mp4, <name>.info.json, <name>.wav (mono 22.05 kHz, for analysis)
and <name>.summary.json, then prints the summary. Photo slideshows (/photo/ URLs)
fall back to gallery-dl and land as <out>/<name>_NN.jpg + <name>.mp3.

yt-dlp runs through `uvx yt-dlp@latest` so TikTok extractor fixes are always picked up.
"""
import argparse, glob, json, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("url")
ap.add_argument("--out", default="ref")
ap.add_argument("--name", default="ref")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
base = os.path.join(a.out, a.name)


def run(cmd, **kw):
    print("+", " ".join(cmd[:4]), "...", file=sys.stderr)
    return subprocess.run(cmd, **kw)


# highest resolution first (TikTok's h264 tops out ~576p, 1080p is HEVC), h264 on ties
ytdlp = ["uvx", "yt-dlp@latest", "--no-playlist", "--no-progress",
         "-f", "b/bv*+ba", "-S", "res,vcodec:h264",
         "--merge-output-format", "mp4", "--write-info-json",
         "-o", base + ".%(ext)s", a.url]
r = run(ytdlp, capture_output=True, text=True)
photo = False
if r.returncode != 0 or not os.path.exists(base + ".mp4"):
    err = (r.stderr or "")[-1500:]
    if "/photo/" in a.url or "Unsupported URL" in err or "photo" in err.lower():
        photo = True
        tmp = os.path.join(a.out, "_gdl")
        g = run(["uvx", "gallery-dl", "-D", tmp, "--write-metadata", a.url], capture_output=True, text=True)
        if g.returncode != 0:
            sys.exit("gallery-dl failed:\n" + g.stderr[-1500:])
        imgs = sorted(f for f in glob.glob(tmp + "/*") if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
        auds = [f for f in glob.glob(tmp + "/*") if f.lower().endswith((".mp3", ".m4a"))]
        for i, f in enumerate(imgs, 1):
            os.replace(f, f"{base}_{i:02d}{os.path.splitext(f)[1]}")
        if auds:
            os.replace(auds[0], base + ".mp3")
        meta = sorted(glob.glob(tmp + "/*.json"))
        if meta:
            os.replace(meta[0], base + ".info.json")
    else:
        sys.exit("yt-dlp failed:\n" + err)

info = {}
if os.path.exists(base + ".info.json"):
    info = json.load(open(base + ".info.json"))

media = base + (".mp3" if photo else ".mp4")
if os.path.exists(media):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", media, "-vn", "-ac", "1", "-ar", "22050",
                    base + ".wav"], check=False)

probe = {}
if not photo and os.path.exists(media):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", media],
                       capture_output=True, text=True)
    probe = json.loads(p.stdout or "{}")
v = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})

summary = {
    "url": info.get("webpage_url") or a.url,
    "type": "photo" if photo else "video",
    "uploader": info.get("uploader") or info.get("author", {}).get("uniqueId"),
    "caption": info.get("description") or info.get("title") or info.get("desc"),
    "sound": " - ".join(x for x in [info.get("track"), info.get("artist")] if x) or None,
    "duration": float(probe.get("format", {}).get("duration") or info.get("duration") or 0),
    "size": f'{v.get("width")}x{v.get("height")}' if v else None,
    "fps": v.get("r_frame_rate"),
    "codec": v.get("codec_name"),
    "views": info.get("view_count"), "likes": info.get("like_count"),
    "comments": info.get("comment_count"), "shares": info.get("repost_count"),
    "posted": info.get("upload_date"),
    "files": sorted(glob.glob(base + "*")),
}
json.dump(summary, open(base + ".summary.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(summary, indent=1, ensure_ascii=False))

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow", "librosa"]
# ///
"""Break a short-form video into what you need to remake it.

    analyse.py <video> [--out work/ref] [--scene 0.3] [--every 0.5] [--speech]

Writes to <out>:
  shots.jpg          one labelled frame per shot (start of shot), read this first
  sheetNN.jpg        dense sheets, a frame every --every s with timestamps
  frames/            full-res frames: shotNN_in.jpg / shotNN_mid.jpg
  analysis.json      shots, beats, tempo, onsets, loudness, cut/beat alignment, speech
  analysis.md        the same as a readable shot list

--speech adds a faster-whisper transcript (voiceover / dialogue with word times).
Read every sheet as an image afterwards: overlays, text, framing and motion only
show up there, not in the numbers.
"""
import argparse, json, os, re, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--out", default="work/ref")
ap.add_argument("--scene", type=float, default=0.3, help="scene-change threshold (lower = more cuts)")
ap.add_argument("--min-shot", type=float, default=0.25, help="merge cuts closer than this")
ap.add_argument("--every", type=float, default=0.5, help="seconds between dense sheet frames")
ap.add_argument("--speech", action="store_true")
ap.add_argument("--model", default="small")
a = ap.parse_args()

import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = a.out
os.makedirs(out + "/frames", exist_ok=True)


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


p = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video]).stdout)
vs = next(s for s in p["streams"] if s["codec_type"] == "video")
has_audio = any(s["codec_type"] == "audio" for s in p["streams"])
dur = float(p["format"]["duration"])
num, den = (vs.get("avg_frame_rate") or vs["r_frame_rate"]).split("/")
fps = float(num) / float(den or 1)
W, H = int(vs["width"]), int(vs["height"])

# ---- shots
r = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-an", "-vf",
        f"select='gt(scene,{a.scene})',showinfo", "-f", "null", "-"])
cuts = [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]
bounds = [0.0]
for c in cuts:
    if c - bounds[-1] >= a.min_shot and dur - c >= a.min_shot:
        bounds.append(round(c, 3))
bounds.append(round(dur, 3))
shots = [{"n": i + 1, "start": bounds[i], "end": bounds[i + 1], "dur": round(bounds[i + 1] - bounds[i], 3)}
         for i in range(len(bounds) - 1)]


def grab(t, path, w=None):
    vf = ["-vf", f"scale={w}:-2"] if w else []
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", a.video, "-frames:v", "1", *vf, "-q:v", "3", path])
    return path


for s in shots:
    s["frame_in"] = grab(s["start"] + min(0.05, s["dur"] / 4), f"{out}/frames/shot{s['n']:02d}_in.jpg")
    s["frame_mid"] = grab((s["start"] + s["end"]) / 2, f"{out}/frames/shot{s['n']:02d}_mid.jpg")

# ---- audio
audio = {}
if has_audio:
    import librosa
    wav = f"{out}/audio.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vn", "-ac", "1", "-ar", "22050", wav])
    y, sr = librosa.load(wav, sr=22050)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
    onsets = librosa.onset.onset_detect(y=y, sr=sr, units="time", backtrack=False)
    rms = librosa.feature.rms(y=y)[0]
    rt = librosa.times_like(rms, sr=sr)
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    # loudest moment = likely drop / hit
    win = max(1, int(0.5 * sr / 512))
    smooth = np.convolve(db, np.ones(win) / win, mode="same")
    beats = [round(float(b), 3) for b in beats]
    audio = {
        "tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 1),
        "beats": beats,
        "onsets": [round(float(o), 3) for o in onsets],
        "loudest_at": round(float(rt[int(np.argmax(smooth))]), 2),
        "loudness_curve_db": [[round(float(t), 2), round(float(d), 1)] for t, d in zip(rt[::win], smooth[::win])],
    }
    beat_period = 60 / audio["tempo_bpm"] if audio["tempo_bpm"] else None
    for s in shots[1:]:
        if beats:
            nb = min(beats, key=lambda b: abs(b - s["start"]))
            s["cut_vs_beat"] = round(s["start"] - nb, 3)
            s["on_beat"] = abs(s["start"] - nb) <= max(0.07, 1.5 / fps)
        if beat_period:
            s["beats_long"] = round(s["dur"] / beat_period, 2)

# ---- speech
speech = None
if a.speech and has_audio:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        os.execvp("uv", ["uv", "run", "--with", "faster-whisper", "--with", "numpy", "--with", "pillow",
                         "--with", "librosa", "python", *sys.argv])
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    y16 = librosa.load(f"{out}/audio.wav", sr=16000)[0]  # array, not path: dodges PyAV version clashes
    segs, inf = m.transcribe(y16, vad_filter=True, word_timestamps=True)
    speech = {"language": inf.language, "segments": [
        {"start": round(x.start, 2), "end": round(x.end, 2), "text": x.text.strip(),
         "words": [[round(w.start, 2), round(w.end, 2), w.word] for w in (x.words or [])]} for x in segs]}

# ---- sheets
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    F = ImageFont.load_default()
TW = 270
TH = int(TW * H / W)


def sheet(items, path, cols):
    rows = (len(items) + cols - 1) // cols
    im = Image.new("RGB", (cols * TW, rows * (TH + 30)), "black")
    d = ImageDraw.Draw(im)
    for i, (fp, label) in enumerate(items):
        x, y = (i % cols) * TW, (i // cols) * (TH + 30)
        try:
            im.paste(Image.open(fp).convert("RGB").resize((TW, TH)), (x, y + 30))
        except Exception:
            pass
        d.text((x + 6, y + 4), label, font=F, fill="yellow")
    im.save(path, quality=85)


sheet([(s["frame_in"], f"#{s['n']} {s['start']:.2f}s ({s['dur']:.2f})") for s in shots], f"{out}/shots.jpg", 6)

os.makedirs(f"{out}/dense", exist_ok=True)
for f in os.listdir(f"{out}/dense"):
    os.remove(f"{out}/dense/{f}")
sh(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps=1/{a.every},scale={TW}:-2", "-q:v", "4",
    f"{out}/dense/%04d.jpg"])
dense = sorted(os.listdir(f"{out}/dense"))
per = 24
sheets = []
for k in range(0, len(dense), per):
    items = [(f"{out}/dense/{f}", f"{(k + j) * a.every:.1f}s") for j, f in enumerate(dense[k:k + per])]
    path = f"{out}/sheet{k // per + 1:02d}.jpg"
    sheet(items, path, 6)
    sheets.append(path)

res = {"video": os.path.abspath(a.video), "duration": round(dur, 3), "fps": round(fps, 3), "size": [W, H],
       "shots": shots, "audio": audio, "speech": speech,
       "sheets": [f"{out}/shots.jpg", *sheets]}
json.dump(res, open(f"{out}/analysis.json", "w"), indent=1, ensure_ascii=False)

# ---- markdown
L = [f"# {os.path.basename(a.video)}", "",
     f"{dur:.2f}s, {W}x{H}, {fps:.2f} fps, {len(shots)} shots, avg shot {dur / len(shots):.2f}s"]
if audio:
    on = [s for s in shots[1:] if s.get("on_beat")]
    L.append(f"tempo {audio['tempo_bpm']} BPM, {len(audio['beats'])} beats, loudest at {audio['loudest_at']}s, "
             f"{len(on)}/{max(len(shots) - 1, 0)} cuts on the beat")
L += ["", "| # | start | end | dur | beats | on beat | frame |", "|---|---|---|---|---|---|---|"]
for s in shots:
    L.append(f"| {s['n']} | {s['start']:.2f} | {s['end']:.2f} | {s['dur']:.2f} | {s.get('beats_long', '')} | "
             f"{'yes' if s.get('on_beat') else ('' if s['n'] == 1 else 'no')} | {s['frame_mid']} |")
if speech:
    L += ["", f"## Speech ({speech['language']})", ""]
    L += [f"- {x['start']:.2f}-{x['end']:.2f} {x['text']}" for x in speech["segments"]]
L += ["", "Sheets: " + ", ".join(res["sheets"])]
open(f"{out}/analysis.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))

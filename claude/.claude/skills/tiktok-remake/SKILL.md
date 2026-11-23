---
name: tiktok-remake
description: Fetch a TikTok (or Instagram Reel, YouTube Short, any yt-dlp link), break it down frame by frame (shots, cut timing, beats, overlays, on-screen text, voiceover) and remake it with Elyes' own footage. Use whenever he pastes a tiktok.com / vm.tiktok.com / instagram.com/reel / youtube.com/shorts link, or says "make a video like this", "remake this", "copy this format", "do this trend with my clip", "analyse this TikTok", "what makes this video work", "download this TikTok", "break this video down". Also for studying a trend's structure (hook, pacing, cuts on the beat) before scripting a SlidePlate or Ressa video.
---

# TikTok remake

Fetch the reference, take it apart until you could describe every second of it, then
rebuild that structure with his footage. The format is what you copy: timing, framing,
overlay style, rhythm. The content (his clip, his parts, his sound choice) is his.

## 1. Set up a project folder

One folder per remake, so a re-render later is one command:

```sh
P=~/src/remakes/$(date +%F)-<slug>; mkdir -p $P/{ref,in,img,work,out,scripts}; cd $P
```

His footage usually comes via Taildrop (`~/tailscale-files/` or what he names). Copy it into
`in/`. Never run `tailscale file get` to look for it: it drains his pending files.

## 2. Fetch

```sh
~/.claude/skills/tiktok-remake/scripts/fetch.py "<url>"          # -> ref/ref.mp4, .info.json, .wav, .summary.json
```

- Runs `uvx yt-dlp@latest`, so TikTok extractor breakage fixes itself. Highest resolution
  wins (TikTok 1080p is HEVC; h264 is only ~576p).
- `/photo/` slideshows fall back to gallery-dl: `ref/ref_NN.jpg` + `ref/ref.mp3`.
- Prints uploader, caption, sound name, duration, views/likes. Note the sound name: if it is
  a known song, he picks it in the TikTok app when posting.
- If yt-dlp fails with a login/region/age error, there are no browser cookies on the VPS:
  tell him and ask him to Taildrop the video (save it from the app) into `ref/`.

## 3. Analyse

```sh
~/.claude/skills/tiktok-remake/scripts/analyse.py ref/ref.mp4 [--speech] [--scene 0.3]
```

Writes `work/ref/`: `shots.jpg` (one frame per detected change), `sheetNN.jpg` (a frame
every 0.5 s), `frames/shotNN_{in,mid}.jpg` in full res, `analysis.json`, `analysis.md`
(shot table with durations, beat lengths, which cuts land on the beat, tempo, loudest moment).

- `--speech` adds a faster-whisper transcript with word times (voiceover, dialogue). On a
  music-only clip whisper hallucinates ("Thank you.") - ignore short junk segments.
- First run takes ~1 min (librosa/numba warm-up); later runs are faster.
- **"Shots" are visual changes, not only cuts.** Overlays popping on and off (call cards,
  stickers, text) also count. Decide which is which by looking.

**Then read every sheet as an image.** Numbers do not tell you what makes the video work.
Write `work/spec.md` before touching his footage:

- **Hook** (first 1-2 s): what grabs - text, motion, sound hit, face?
- **Structure**: one continuous clip with overlays, or a cut sequence? Shot list with roles.
- **Rhythm**: cut/flash timing vs beats and onsets (from `analysis.md`); where the drop is.
- **Overlays**: exact style - position (as % of frame), size, colour, font weight, card
  shape, how they enter/leave, how long they stay. Crop `frames/` to inspect details.
- **Text**: every on-screen line, verbatim, with in/out times.
- **Camera**: handheld/static, framing, speed ramps, zooms, colour look.
- **Sound**: song, original audio, voiceover; what is audible when.
- **What to swap**: which elements become his (his clip, his parts, his wording).

Tell him the spec in 3-5 lines if anything is ambiguous (e.g. which of his parts go on the
cards); otherwise go straight on.

## 4. Rebuild

Pick the lightest tool that reproduces the format:

| Format | Tool |
|---|---|
| One clip + flashing/static overlays | ffmpeg `overlay=...:enable='between(t,a,b)+...'`, PNG overlays from PIL |
| Cut sequence from several clips | `video-cut` skill pipeline (trim/timeline) or an ffmpeg concat |
| Animated text, motion graphics, captions | Remotion (`~/src/slideplate-cut` for SlidePlate style) |

Rules:

- **Real visuals only** unless he asks for AI. If the reference uses product photos, find real
  photos of *his* parts (shop pages, Wikipedia/Commons). Ask if you don't know the exact
  part (brand, size) rather than guessing silently, or say which one you assumed.
- **Cut-outs**: `uvx --from "rembg[cpu,cli]" rembg i in.jpg out.png`. Flood-filling white
  backgrounds eats silver highlights; on dark cards leftover white shadows show as grey blobs.
- **Sync to his audio, not the reference's timestamps.** Get his clip's onsets/beats by
  running `analyse.py in/<clip>` and place flashes/cuts on *his* revs, hits and beats.
- **Output**: 1080x1920, 30 fps, h264 CRF 18, AAC 192k, `-movflags +faststart`, loudnorm -14 LUFS.
- **Sound**: don't rip the reference's song into the file by default; use his own audio and
  tell him the sound name so he can add it in the app. SlidePlate cuts follow
  `slideplate-video-sound` memory (sound from the vault sound bank, mixed on the beat,
  engine audible) and `video-overlay-style` (Apple emojis, plain shadowed text, 15-20 s).
- Keep the whole render in `scripts/render.sh` (and `scripts/cards.py` etc.) with the
  timing as editable lists at the top, so "smaller cards" or "add a version with X" is a
  quick edit + re-render. Variants get their own output name: `out/<name>-<variant>.mp4`.

## 5. Check, then deliver

```sh
~/.claude/skills/tiktok-remake/scripts/compare.py ref/ref.mp4 out/<name>.mp4 --relative --n 8
```

Read `work/compare.jpg` and a few full-res frames of the output (overlay edges, text cut
off, black frames, safe zones: keep text out of the bottom ~20% and right ~15%, TikTok UI
sits there). Listen-check by looking at loudness: `ffmpeg -i out/x.mp4 -af ebur128 -f null -`.

Deliver to his phone: `fish -c 'send elyes-iphone <file>'` (Taildrop). If he wants a link instead,
use the `show` skill. Reply with: length, what matches the reference, what you did
differently and why (sound, assumed parts), and the project path for changes.

---
name: voice
description: Generate voiceover / narration / spoken audio with VoxCPM2 on Elyes' home PC (RTX 3060) via the `voice` command on the VPS. Use for every AI voice job - learning videos (Lernvideos) he watches to study for BBW, explainer videos, SlidePlate/Ressa promos, game character lines, "read this out", "make a voiceover", "TTS", "narrate this", "Stimme", "vertonen". NOT for graded BBW deliverables: those use his own recorded voice.
---

# voice: VoxCPM2 on the home PC

Default engine for all AI voice work (his pick 2026-11-16 after a blind-ish comparison, see memory `pc-local-tts`). Apache 2.0, so the audio is fine for commercial use (SlidePlate, Ressa).

## Rules
- **Graded BBW work** (anything handed in or presented): his own recorded voice, never AI. **Study videos for himself** (to learn for BBW tests): VoxCPM2, default voice below.
- Runs on the PC only. The VPS cannot run it (OOM-killed at 7 GB, only ~5 GB free). Wake the PC only when he asked for the voice work: `voice --wake ...`. When the batch is done and nothing else needs the PC, add `--off` (or power it off at the time he named).
- One batch job per video, not one `voice say` per line: the model load (~13 s) happens once per call.

## Voices (`~/src/voice/voices`, `voice voices`)
| Name | Use |
|---|---|
| `thorsten-de` | **Default German** narrator (Thorsten-Voice, CC0). Put emotion in `style` ("ruhig, freundlich erklärend") |
| `narrator-en` | **Default English** narrator (VoxCPM2 voice design take he rated "really good"; synthetic, nobody's voice). `narrator-en-b` = the other liked take |
| `expresso-en` | English expressive clone (Meta Expresso, CC BY-NC: non-commercial only) |
| `design` | New voice from `"design": "<description>"` in the job. Changes every call: for anything longer, generate one take, save it to `voices/<name>.wav` + `.txt` (its transcript), then clone it |

Never clone voices of real people without their consent (Fish voice-library uploads, Siri-type assistants, celebrities).

## Commands
```sh
voice say "Text" -v thorsten-de -s "ruhig, erklärend" -o line.wav
voice --wake --off job lines.json audio/
```
`lines.json`:
```json
{"voice": "thorsten-de", "takes": 2,
 "lines": [{"id": "01", "text": "Eine Permutation ist ...", "style": "ruhig, freundlich erklärend"}]}
```
Output `audio/<id>.wav` (or `<id>_<k>.wav` with takes > 1), 48 kHz-ish mono; one JSON line per take with `gen_s`/`audio_s`.

## Workflow for a learning video
1. Script as short lines (one sentence or two, < ~200 chars each), ids in order. Numbers written out in words for German if pronunciation matters.
2. `voice --wake job lines.json audio/` with `takes: 2`.
3. Check with Whisper (faster-whisper large-v3 in `~/src/omnivoice-venv` on the PC; `import torch` before `faster_whisper` or libcublas fails) and keep the take that matches the text; regenerate failures.
4. Durations -> timeline -> Remotion (see memory `kombinatorik-lernvideo`: he wants real motion graphics, not slides, and rated the Kombinatorik style badly - ask what to change).
5. `--off` / power off the PC when done.

Speed on the 3060: about real time (8.6 s of audio in 8 s, 6 s in 6 s), plus ~13 s model load per call.

Other engines on the PC (only if asked): Fish S2 Pro `~/src/fish-speech` (best inline tags like [laughs], ~2.5x slower than real time, NON-commercial), OmniVoice, Chatterbox.

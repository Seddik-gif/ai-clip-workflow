"""Writes down every spoken word with its time, on your own computer.

Run:   python words.py source/video.mp4 [--start 600 --end 900] [--model small]
Needs: ffmpeg and `pip install faster-whisper`. The first run downloads the speech model.
Saves: work/<video>.words.json, for the "words" setting of make_clip.py. Times are in seconds of the original video.
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("video")
p.add_argument("--start", type=float, default=0)
p.add_argument("--end", type=float)
p.add_argument("--model", default="small", help="tiny, base, small, medium, or a folder")
p.add_argument("--language", help="for example en or it. Found automatically if left out")
a = p.parse_args()

cut = ["-t", str(a.end - a.start)] if a.end else []
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.start), *cut, "-i", a.video, "-vn", "-af", "aresample=async=1:first_pts=0",
                      "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
sound = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
model = WhisperModel(a.model, device="cpu", compute_type="int8")
segments, _ = model.transcribe(sound, language=a.language, word_timestamps=True, vad_filter=True)
words = []
for s in segments:
    print(f"[{s.start + a.start:.1f} - {s.end + a.start:.1f}]{s.text}", flush=True)
    words += [[round(w.start + a.start, 2), round(w.end + a.start, 2), w.word.strip()] for w in s.words]
out = Path("work") / f"{Path(a.video).stem}.words.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
print(f"{len(words)} words saved in {out}. Read them and correct mistakes before making the clip.")

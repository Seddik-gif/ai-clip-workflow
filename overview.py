"""Makes one picture with many small frames, and lists the camera cuts, so good moments are quick to find.

Run:   python overview.py source/video.mp4 [start] [end] [seconds between frames]
Needs: ffmpeg. Saves work/<video>-<start>.jpg. Frames read left to right, 6 per row, at most 60.
"""
import re, subprocess, sys
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit(__doc__)
video = sys.argv[1]
start, end, step = [float(x) for x in sys.argv[2:5] + ["0", "60", "2"][len(sys.argv) - 2:]]
Path("work").mkdir(exist_ok=True)
out = Path("work") / f"{Path(video).stem}-{start:g}.jpg"
cut = ["-ss", str(start), "-t", str(end - start), "-i", video]
rows = min(10, max(1, -(-int((end - start) / step) // 6)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-vf", f"fps=1/{step}:start_time=0:round=up,scale=320:-2,tile=6x{rows}",
                "-frames:v", "1", "-update", "1", str(out)], check=True)
log = subprocess.run(["ffmpeg", "-hide_banner", *cut, "-an", "-vf", "scale=320:-2,select='gt(scene,0.3)',showinfo", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stderr
cuts = [round(start + float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", log)]
print(f"{out}: one frame every {step:g} s, starting at {start:g} s, {6 * step:g} s per row\ncamera cuts: {cuts}")

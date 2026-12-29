"""Turns one landscape video into a vertical clip: logo on top, video in the middle, text panel below.

Run:   python make_clip.py examples/interview.json
Needs: Python 3.9+ and ffmpeg. The settings are explained in README.md.
"""
import json, platform, re, subprocess, sys
from pathlib import Path

W, H = 1080, 1920
VIDEO_TOP, VIDEO_H = 260, 1040          # the video fills 260 to 1300
PANEL_LINES = {1: [1450], 2: [1405, 1500], 3: [1390, 1480, 1560]}   # nothing below 1600: the apps cover it
COLOURS = {"white": "FFFFFF", "gold": "5CD6FF", "grey": "D8C8B8"}   # ASS colours are blue-green-red
MAX_MB = 9.2


def ts(t):
    c = max(0, round(t * 100))
    return f"{c // 360000}:{c // 6000 % 60:02}:{c // 100 % 60:02}.{c % 100:02}"


def clean(text):
    """Text for the subtitle file. A line break in the settings (\\n) becomes a new line."""
    return text.replace("\\", "/").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def captions(words, segments, total):
    """Moves the words to clip time, groups them by 2 to 5, and makes the spoken word gold."""
    placed, t = [], 0
    for s in segments:
        for a, b, text in words:
            if s["start"] - 0.05 <= a < s["end"] - 0.05:
                placed.append((max(0, a - s["start"]) + t, min(b, s["end"]) - s["start"] + t, clean(text.strip())))
        t += s["end"] - s["start"]
    groups, group = [], []
    for w in placed:
        long = group and len(" ".join(x[2] for x in group + [w])) > 20
        if group and (long or len(group) == 5 or w[0] - group[-1][1] > 0.6 or group[-1][2][-1:] in ".?!"):
            groups.append(group)
            group = []
        group.append(w)
    if group:
        groups.append(group)
    out = []
    for i, g in enumerate(groups):
        end = min(g[-1][1] + 0.35, groups[i + 1][0][0] if i + 1 < len(groups) else total)
        for k, w in enumerate(g):
            stop = g[k + 1][0] if k + 1 < len(g) else end
            if stop - w[0] >= 0.02:
                line = " ".join("{\\c&H5CD6FF&}" + x[2] + "{\\c&HFFFFFF&}" if j == k else x[2] for j, x in enumerate(g))
                out.append(f"Dialogue: 1,{ts(w[0])},{ts(stop)},Cap,,0,0,0,,{line}")
    return out


def subtitles(c, total):
    font = c.get("font", "Segoe UI" if platform.system() == "Windows" else "Arial")
    style = "Style: {},%s,{},&H00{},&H00FFFFFF,&H00{},&H00000000,-1,0,0,0,100,100,0,0,{},{},0,{},90,90,{},1" % font
    head = "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
        "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        style.format("Cap", 84, "FFFFFF", "101010", 1, 6, 2, 680),
        style.format("Hook", 76, "141414", "F4FBFF", 3, 20, 5, 0),
        style.format("Panel", 60, "FFFFFF", "101010", 1, 0, 5, 0),
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"])
    hook_end = min(c.get("hook_seconds", 3), total)
    ev = [f"Dialogue: 2,{ts(0)},{ts(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,1470)}}{clean(c['hook'])}"]
    panels = c.get("panels", [])
    for i, p in enumerate(panels):
        a = max(p["at"], hook_end)
        b = panels[i + 1]["at"] if i + 1 < len(panels) else total
        if b <= a:
            sys.exit(f"Panel {i + 1} would never be seen. The hook ends at {hook_end} s and the clip at {total:.1f} s.")
        if len(p["lines"]) not in PANEL_LINES:
            sys.exit(f"Panel {i + 1} needs 1 to 3 lines.")
        for y, line in zip(PANEL_LINES[len(p["lines"])], p["lines"]):
            ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Panel,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{line.get('size', 60)}"
                      f"\\c&H{COLOURS[line.get('colour', 'white')]}&\\fad(150,0)}}{clean(line['text'])}")
    if c.get("words"):
        ev += captions(json.loads(Path(c["words"]).read_text(encoding="utf-8")), c["segments"], total)
    return head + "\n" + "\n".join(ev) + "\n"


def main(settings):
    c = json.loads(Path(settings).read_text(encoding="utf-8"))
    segs, fps, out = c["segments"], c.get("fps", 30), Path(c["out"])
    for f in [c["video"], c.get("logo"), c.get("words")]:
        if f and not Path(f).is_file():
            sys.exit(f"File not found: {f}")
    if any(s["end"] - s["start"] < 0.1 for s in segs):
        sys.exit("Every segment needs an end after its start.")
    total = sum(s["end"] - s["start"] for s in segs)
    work = Path("work")
    work.mkdir(exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    ass = work / (re.sub(r"[^\w-]", "_", out.stem) + ".ass")
    ass.write_text(subtitles(c, total), encoding="utf-8")

    inputs, f = [], []
    for i, s in enumerate(segs):
        d = s["end"] - s["start"]
        inputs += ["-ss", f"{s['start']:.3f}", "-t", f"{d:.3f}", "-i", c["video"]]
        # x: where the crop sits. 0 = left edge, 0.5 = middle, 1 = right edge
        f.append(f"[{i}:v]crop=w='min(iw,ih*{W}/{VIDEO_H})':h='min(ih,iw*{VIDEO_H}/{W})':x='(iw-ow)*{s.get('x', 0.5)}':y='(ih-oh)/2',"
                 f"scale={W}:{VIDEO_H}:flags=lanczos,setsar=1,fps={fps}[v{i}]")
        # short fades hide clicks, but only where the sound is really cut
        left = i and abs(segs[i - 1]["end"] - s["start"]) < 1e-6
        right = i + 1 < len(segs) and abs(segs[i + 1]["start"] - s["end"]) < 1e-6
        f.append(f"[{i}:a]aresample=48000:async=1:first_pts=0,asetpts=PTS-STARTPTS" + ("" if left else ",afade=t=in:d=0.03")
                 + ("" if right else f",afade=t=out:st={d - 0.05:.3f}:d=0.05") + f"[a{i}]")
    n = len(segs)
    f.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    f.append(f"[vc]pad={W}:{H}:0:{VIDEO_TOP}:color=0x{c.get('background', '0A1430')},"
             f"drawbox=x=0:y={VIDEO_TOP + VIDEO_H}:w={W}:h=6:color=0xFFD65C:t=fill[b]")
    base = "b"
    if c.get("logo"):
        inputs += ["-i", c["logo"]]
        f += [f"[{n}:v]scale=w=900:h=180:force_original_aspect_ratio=decrease[lg]", "[b][lg]overlay=(W-w)/2:(260-h)/2[o]"]
        base = "o"
    f += [f"[{base}]ass={ass.as_posix()}[v]", "[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"]
    rate = min(6000, int(MAX_MB * 8000 / total) - 180)
    if rate < 500:
        sys.exit(f"{total:.0f} seconds is too long for a file of {MAX_MB} MB. Make the clip shorter.")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", f"{rate}k", "-bufsize", f"{rate}k",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    print(f"{out}: {total:.1f} seconds, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

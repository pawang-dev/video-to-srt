#!/usr/bin/env python3
"""Build, parse and check SRT files. Cues live in a JSON list: [{"start","end","text"}, ...].

  build_srt.py build cues.json -o out.srt [--video V] [--allow-overlap]
  build_srt.py parse in.srt -o cues.json       # edit the JSON (or merge lists in Python), then build again
  build_srt.py check in.srt [--video V]

Times may be seconds or "M:SS.s" / "H:MM:SS.mmm" / SRT "00:01:02,500". Use "\\n" for line breaks.
`check` flags: end<=start, overlaps, very short/long cues, reading speed, over-long lines.
With --video the file is also parsed by ffmpeg's subtitles filter (catches malformed SRT).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from common import fmt_srt, parse_time

TS = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")


def read_srt(path):
    cues = []
    for block in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").strip()):
        lines = block.strip().split("\n")
        for k, l in enumerate(lines):
            m = TS.search(l)
            if m:
                cues.append({"start": parse_time(m.group(1)), "end": parse_time(m.group(2)),
                             "text": "\n".join(lines[k + 1:])})
                break
    return cues


def check(cues, allow_overlap=False):
    problems = []
    prev_end = 0.0
    for i, c in enumerate(cues, 1):
        s, e, t = c["start"], c["end"], c["text"]
        d = e - s
        if d <= 0:
            problems.append(f"#{i} {fmt_srt(s)} end <= start")
        if s < prev_end - 1e-6 and not allow_overlap:
            problems.append(f"#{i} {fmt_srt(s)} overlaps previous cue by {prev_end - s:.2f}s")
        if 0 < d < 0.3:
            problems.append(f"#{i} {fmt_srt(s)} very short ({d:.2f}s)")
        if d > 9:
            problems.append(f"#{i} {fmt_srt(s)} very long ({d:.1f}s) - split it per sung/spoken line")
        chars = len(t.replace("\n", ""))
        if d > 0 and chars / d > 25:
            problems.append(f"#{i} {fmt_srt(s)} fast reading speed ({chars / d:.0f} chars/s)")
        if any(len(l) > 60 for l in t.split("\n")):
            problems.append(f"#{i} {fmt_srt(s)} line longer than 60 chars")
        prev_end = max(prev_end, e)
    return problems


def write_srt(cues, out):
    cues = sorted(cues, key=lambda c: (c["start"], c["end"]))
    with open(out, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{fmt_srt(c['start'])} --> {fmt_srt(c['end'])}\n{c['text']}\n\n")
    return cues


def ffmpeg_ok(srt, video):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-t", "5", "-i", video, "-vf", f"subtitles={srt}",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    return r.returncode == 0, r.stderr.strip()[-300:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "parse", "check"])
    ap.add_argument("path")
    ap.add_argument("-o", "--out")
    ap.add_argument("--video")
    ap.add_argument("--allow-overlap", action="store_true")
    a = ap.parse_args()

    if a.cmd == "parse":
        Path(a.out or "cues.json").write_text(json.dumps(read_srt(a.path), ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{len(read_srt(a.path))} cues -> {a.out or 'cues.json'}")
        return
    if a.cmd == "build":
        raw = json.loads(Path(a.path).read_text(encoding="utf-8"))
        cues = [{"start": parse_time(c["start"]), "end": parse_time(c["end"]), "text": c["text"]} for c in raw]
        out = a.out or "output.srt"
        cues = write_srt(cues, out)
        print(f"{len(cues)} cues -> {out}")
    else:
        cues, out = read_srt(a.path), a.path
    problems = check(cues, a.allow_overlap)
    for p in problems:
        print("WARN", p)
    if a.video:
        ok, err = ffmpeg_ok(out, a.video)
        print("ffmpeg subtitles filter:", "OK" if ok else f"FAILED {err}")
    print(f"{len(problems)} warning(s)")
    sys.exit(0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""First look at a video: streams, duration, a frame contact sheet, and a loudness profile.

Usage: probe_video.py VIDEO [--sheet sheet.png] [--every 8]
Look at the contact sheet: it shows whether text is burned into the frame (and where),
how many people/scenes there are, and whether the video is a song or a conversation.
"""
import argparse

import numpy as np

from common import load_audio, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--sheet", default="contact_sheet.png")
    ap.add_argument("--every", type=float, default=8, help="seconds between sheet frames")
    ap.add_argument("--cols", type=int, default=5)
    a = ap.parse_args()

    info = run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate",
                "-of", "default=nw=1", a.video]).stdout
    print(info.strip())
    dur = float([l for l in info.splitlines() if l.startswith("duration=")][0].split("=")[1])
    n = int(dur / a.every) + 1
    rows = -(-n // a.cols)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-vf",
         f"fps=1/{a.every},scale=320:-1,tile={a.cols}x{rows}", "-frames:v", "1", a.sheet])
    print(f"contact sheet: {a.sheet} (one frame every {a.every:g}s, left-to-right, top-to-bottom)")

    x, sr = load_audio(a.video)
    w = sr * 5
    prof = [float(np.sqrt(np.mean(x[i:i + w] ** 2))) for i in range(0, len(x) - w // 2, w)]
    print("loudness per 5s (RMS):", " ".join(f"{i * 5}s:{r:.3f}" for i, r in enumerate(prof)))
    if prof and min(prof) > 0.02:
        print("note: audio is loud everywhere -> likely music under speech; plain VAD will mis-segment it")


if __name__ == "__main__":
    main()

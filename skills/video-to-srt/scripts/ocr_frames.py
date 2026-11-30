#!/usr/bin/env python3
"""OCR the text that is burned into a video (subtitles, chat bubbles, lyric captions).

Usage: ocr_frames.py VIDEO --lang spa [--crop W:H:X:Y] [--fps 5] [--start S] [--duration D]
                     [--ignore-mean-above 80] [--diff 0.3] [--out ocr.json]

Output: JSON list of {start, end, text}; one entry per stretch of identical text.
Run it once per screen region (e.g. subtitle band, chat area) with that region's language.
On-screen text is exact (spelling, accents) but its timing can differ from the audio.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from common import HOME, TESSDATA, die, run


def prepare_for_ocr(im: Image.Image, polarity: str = "auto"):
    """Grayscale, dark text on a light background, contrast stretched, padded and 2x enlarged.

    Returns None for a flat image (no text). Kept separate from tesseract so it can be unit-tested.
    """
    g = im.convert("L")
    arr = np.asarray(g)
    # tesseract wants dark text on a light background
    light_text = polarity == "light" or (polarity == "auto" and arr.mean() < 128)
    if light_text:
        g = ImageOps.invert(g)
    g = ImageOps.autocontrast(g)  # without this, grey-on-dark bubbles come back empty
    if np.asarray(g).std() < 8:  # flat image: no text
        return None
    g = ImageOps.expand(g, border=20, fill=255)
    return g.resize((g.width * 2, g.height * 2))


def ocr_image(im: Image.Image, lang: str, psm: str, polarity: str) -> str:
    g = prepare_for_ocr(im, polarity)
    if g is None:
        return ""
    tmp = Path(tempfile.gettempdir()) / f"ocr_{os.getpid()}.png"
    g.save(tmp)
    env = dict(os.environ)
    if TESSDATA.exists():
        env["TESSDATA_PREFIX"] = str(TESSDATA)
    out = subprocess.run(["tesseract", str(tmp), "-", "-l", lang, "--psm", psm],
                         capture_output=True, text=True, env=env).stdout
    return " ".join(out.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--lang", default="eng", help="tesseract code(s), e.g. spa, eng, ind, spa+eng")
    ap.add_argument("--crop", help="ffmpeg crop W:H:X:Y; always crop to the text region, it is faster and cleaner")
    ap.add_argument("--fps", type=float, default=5)
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--psm", default="6")
    ap.add_argument("--polarity", choices=["auto", "light", "dark"], default="auto", help="text colour")
    ap.add_argument("--ignore-mean-above", type=float, help="treat frames brighter than this as 'other scene' (blank)")
    ap.add_argument("--diff", type=float, default=0.3, help="re-OCR only when the thumbnail changed more than this")
    ap.add_argument("--min-chars", type=int, default=3)
    ap.add_argument("--merge-similar", type=float, default=0.0,
                    help="merge neighbours with difflib ratio >= this (e.g. 0.85) to collapse typewriter effects")
    ap.add_argument("--out", default="ocr.json")
    a = ap.parse_args()
    if not shutil.which("tesseract"):
        die("tesseract not installed (run setup_env.py --ocr-langs <lang>)")

    vf = [f"fps={a.fps}"]
    if a.crop:
        vf.append(f"crop={a.crop}")
    tmp = Path(tempfile.mkdtemp(prefix="v2s_frames_"))
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if a.start:
        cmd += ["-ss", str(a.start)]
    cmd += ["-i", a.video]
    if a.duration:
        cmd += ["-t", str(a.duration)]
    run(cmd + ["-vf", ",".join(vf), str(tmp / "%05d.png")])
    files = sorted(tmp.glob("*.png"))

    texts, prev, prev_text = [], None, ""
    for f in files:
        im = Image.open(f)
        arr = np.asarray(im.convert("L"), dtype=np.float32)
        if a.ignore_mean_above is not None and arr.mean() > a.ignore_mean_above:
            texts.append(""); prev, prev_text = None, ""
            continue
        thumb = np.asarray(im.convert("L").resize((96, 64)), dtype=np.float32)
        if prev is not None and np.abs(thumb - prev).mean() < a.diff:
            texts.append(prev_text); continue
        prev = thumb
        t = ocr_image(im, a.lang, a.psm, a.polarity)
        prev_text = t if len(re.sub(r"\W", "", t)) >= a.min_chars else ""
        texts.append(prev_text)
    shutil.rmtree(tmp, ignore_errors=True)

    segs = []
    for i, t in enumerate(texts):
        if not t:
            continue
        s, e = a.start + i / a.fps, a.start + (i + 1) / a.fps
        if segs and abs(segs[-1]["end"] - s) < 1e-6 and (
                segs[-1]["text"] == t or (a.merge_similar and
                difflib.SequenceMatcher(None, segs[-1]["text"], t).ratio() >= a.merge_similar)):
            segs[-1]["end"] = e
            if len(t) > len(segs[-1]["text"]):
                segs[-1]["text"] = t
        else:
            segs.append({"start": round(s, 2), "end": round(e, 2), "text": t})
    Path(a.out).write_text(json.dumps(segs, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in segs:
        print(f"{s['start']:7.1f}-{s['end']:7.1f}  {s['text']}")
    print(f"{len(segs)} text segments -> {a.out}")


if __name__ == "__main__":
    main()

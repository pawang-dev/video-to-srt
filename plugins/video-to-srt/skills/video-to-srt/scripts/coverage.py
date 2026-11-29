#!/usr/bin/env python3
"""List stretches where the audio is active but no subtitle is on screen -> likely missing lines.

Usage: coverage.py MEDIA SUBS.srt [--min-gap 1.5] [--rel 0.25]
Run it after every draft: it is how repeated lyrics, short replies and lines that a speech
detector dropped get found. Music-only stretches (intros, instrumental breaks) also show up;
decide per gap whether it is lyrics/speech or just music.
"""
import argparse

import numpy as np

from common import fmt_short, load_audio
from build_srt import read_srt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("media")
    ap.add_argument("srt")
    ap.add_argument("--min-gap", type=float, default=1.5, help="report uncovered active stretches >= this many seconds")
    ap.add_argument("--rel", type=float, default=0.25, help="active = RMS above this fraction of the loud (90th pct) level")
    a = ap.parse_args()

    x, sr = load_audio(a.media)
    hop = sr // 4
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop + 1, hop)])
    thr = a.rel * np.percentile(rms, 90)
    active = rms > thr
    covered = np.zeros(len(rms), bool)
    for c in read_srt(a.srt):
        covered[int(c["start"] * 4):int(np.ceil(c["end"] * 4)) + 1] = True

    gaps, i = [], 0
    while i < len(active):
        if active[i] and not covered[i]:
            j = i
            while j < len(active) and active[j] and not covered[j]:
                j += 1
            if (j - i) / 4 >= a.min_gap:
                gaps.append((i / 4, j / 4, float(rms[i:j].mean())))
            i = j
        else:
            i += 1
    total = active.sum() / 4
    print(f"active audio: {total:.0f}s of {len(x) / sr:.0f}s; uncovered stretches >= {a.min_gap}s:")
    for s, e, r in gaps:
        print(f"  {fmt_short(s)} - {fmt_short(e)}  ({e - s:.1f}s, rms {r:.3f})")
    if not gaps:
        print("  none")


if __name__ == "__main__":
    main()

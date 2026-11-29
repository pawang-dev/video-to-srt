#!/usr/bin/env python3
"""Speech recognition probes used to *measure* when words are spoken.

Usage: asr_probe.py MEDIA {window,slide,prefix,vad} ... [--lang en] [--model small] [--backend auto]

  window A B                 transcribe audio[A:B]
  slide  T0 T1 --win 0.9 --step 0.3
                             short sliding windows: a word shows up in the windows that contain it,
                             so first/last window with the word ~ its start/end (+-0.2 s)
  prefix START T0 T1 --step 0.4
                             transcribe audio[START:t] for growing t: the first t where a phrase is
                             complete is the phrase's END time. Keep T1-START under ~12 s (longer
                             prefixes start repeating themselves)
  vad    [--max-seg 8]       rough segmentation by speech activity + transcription -> --out json
                             (misses sung/music-backed parts; use for a first pass only)

--lang "" auto-detects (per call). Force the language you expect; for code-switching media use
separate passes per language. Append 2>/dev/null to hide the engine's "max tokens" warnings. Backends: sherpa (default if model downloaded) or faster-whisper.
"""
import argparse
import json
import re
import sys

import numpy as np

from common import HOME, VAD_MODEL, die, fmt_short, load_audio, whisper_dir

NOISE = re.compile(r"\[[^\]]*\]|\([^)]*\)|\*[^*]*\*|♪+")


class Sherpa:
    def __init__(self, size, lang, threads):
        import sherpa_onnx
        d = whisper_dir(size)
        enc = d / f"{size}-encoder.int8.onnx"
        if not enc.exists():
            die(f"whisper-{size} missing; run setup_env.py --whisper {size}")
        self.rec = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=str(enc), decoder=str(d / f"{size}-decoder.int8.onnx"), tokens=str(d / f"{size}-tokens.txt"),
            language=lang, task="transcribe", num_threads=threads)

    def __call__(self, x, sr=16000):
        s = self.rec.create_stream()
        s.accept_waveform(sr, x)
        self.rec.decode_stream(s)
        return s.result.text.strip()


class FasterWhisper:  # not exercised in the sandbox where this skill was written (model host blocked)
    def __init__(self, size, lang, threads):
        from faster_whisper import WhisperModel
        self.m, self.lang = WhisperModel(size, device="cpu", compute_type="int8", cpu_threads=threads), lang or None

    def __call__(self, x, sr=16000):
        segs, _ = self.m.transcribe(x, language=self.lang, beam_size=1, condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segs).strip()


def make_asr(a):
    backend = a.backend
    if backend == "auto":
        backend = "sherpa" if (whisper_dir(a.model) / f"{a.model}-encoder.int8.onnx").exists() else "faster-whisper"
    return (Sherpa if backend == "sherpa" else FasterWhisper)(a.model, a.lang, a.threads)


def clean(t, raw):
    return t if raw else " ".join(NOISE.sub(" ", t).split())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media")
    ap.add_argument("mode", choices=["window", "slide", "prefix", "vad"])
    ap.add_argument("nums", nargs="*", type=float)
    ap.add_argument("--lang", default="")
    ap.add_argument("--model", default="small")
    ap.add_argument("--backend", default="auto", choices=["auto", "sherpa", "faster-whisper"])
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--win", type=float, default=0.9)
    ap.add_argument("--step", type=float, default=0.4)
    ap.add_argument("--max-seg", type=float, default=8.0)
    ap.add_argument("--raw", action="store_true", help="keep [MUSIC]/(speaking in foreign language) markers")
    ap.add_argument("--out", default="asr_vad.json")
    a = ap.parse_args()

    x, sr = load_audio(a.media)
    asr = make_asr(a)
    cut = lambda s, e: x[int(max(s, 0) * sr):int(e * sr)]
    show = lambda s, e, t: print(f"{fmt_short(s):>7}-{fmt_short(e):<7} {clean(t, a.raw)}", flush=True)

    if a.mode == "window":
        s, e = a.nums[:2]; show(s, e, asr(cut(s, e)))
    elif a.mode == "slide":
        t0, t1 = a.nums[:2]; t = t0
        while t < t1:
            show(t, t + a.win, asr(cut(t, t + a.win))); t += a.step
    elif a.mode == "prefix":
        s, t0, t1 = a.nums[:3]; t = t0
        while t <= t1 + 1e-6:
            show(s, t, asr(cut(s, t))); t += a.step
    else:
        import sherpa_onnx
        if not VAD_MODEL.exists():
            die("silero_vad.onnx missing; run setup_env.py")
        cfg = sherpa_onnx.VadModelConfig()
        cfg.silero_vad.model = str(VAD_MODEL)
        cfg.silero_vad.threshold = 0.25
        cfg.silero_vad.min_silence_duration = 0.2
        cfg.silero_vad.min_speech_duration = 0.2
        cfg.silero_vad.max_speech_duration = a.max_seg
        cfg.sample_rate = sr
        vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=60)
        win, segs = cfg.silero_vad.window_size, []

        def drain():
            while not vad.empty():
                seg = vad.front; st = seg.start / sr; audio = np.array(seg.samples, dtype=np.float32); vad.pop()
                segs.append({"start": round(st, 2), "end": round(st + len(audio) / sr, 2), "text": clean(asr(audio), a.raw)})
                print(f"{fmt_short(st):>7} {segs[-1]['text']}", flush=True)
        for i in range(0, len(x), win):
            vad.accept_waveform(x[i:i + win]); drain()
        vad.flush(); drain()
        json.dump(segs, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{len(segs)} segments -> {a.out}  (segment ends are NOT speech ends when music is present)")


if __name__ == "__main__":
    main()

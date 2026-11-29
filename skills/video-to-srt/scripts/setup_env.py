#!/usr/bin/env python3
"""Check the environment and download what is missing (works in locked-down sandboxes).

Usage: setup_env.py [--check] [--whisper tiny|base|small] [--ocr-langs spa eng ...]
Models go to $V2S_HOME (default ~/.cache/video-to-srt). Model sources are GitHub only,
because many sandboxes block huggingface.co.
"""
import argparse
import shutil
import subprocess
import sys
import tarfile
import urllib.request

from common import GITHUB_ASR, HOME, TESSDATA, TESSDATA_URL, VAD_MODEL, die, whisper_dir

SIZES_MB = {"tiny": 116, "base": 208, "small": 640}
PIP = ["sherpa-onnx", "numpy", "soundfile", "pillow"]


def reachable(url: str) -> bool:
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=10)
        return True
    except Exception:
        return False


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def download(url: str, dest) -> None:
    r = sh(["curl", "-sL", "--fail", "-m", "900", "-o", str(dest), url])
    if r.returncode != 0:
        die(f"download failed: {url} (blocked domain or no network? tell the user to allow it)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, download nothing")
    ap.add_argument("--whisper", default="small", choices=list(SIZES_MB))
    ap.add_argument("--ocr-langs", nargs="*", default=[])
    a = ap.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)

    print(f"home: {HOME}")
    print("ffmpeg   :", "ok" if shutil.which("ffmpeg") else "MISSING")
    print("tesseract:", "ok" if shutil.which("tesseract") else "missing (needed only for on-screen text OCR)")
    free = shutil.disk_usage(HOME).free / 1e6
    print(f"disk free: {free:.0f} MB")
    for name, url in {"github": "https://github.com", "pypi": "https://pypi.org",
                      "huggingface": "https://huggingface.co"}.items():
        print(f"net {name:<11}:", "ok" if reachable(url) else "BLOCKED")

    missing = []
    for mod, pkg in {"sherpa_onnx": "sherpa-onnx", "numpy": "numpy", "soundfile": "soundfile", "PIL": "pillow"}.items():
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)
    print("python pkgs missing:", missing or "none")

    wd = whisper_dir(a.whisper)
    have_model = (wd / f"{a.whisper}-encoder.int8.onnx").exists()
    print(f"whisper-{a.whisper}:", "present" if have_model else "not downloaded")
    print("silero vad:", "present" if VAD_MODEL.exists() else "not downloaded")
    for lang in a.ocr_langs:
        print(f"tessdata {lang}:", "present" if (TESSDATA / f'{lang}.traineddata').exists() else "not downloaded")
    if a.check:
        return

    if missing:
        r = sh([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", *missing])
        if r.returncode != 0:
            die("pip install failed:\n" + r.stderr[-400:])
    if a.ocr_langs and not shutil.which("tesseract"):
        sh(["apt-get", "install", "-y", "-qq", "tesseract-ocr"])
    if not have_model:
        need = SIZES_MB[a.whisper] * 2.2
        if free < need:
            die(f"need ~{need:.0f} MB free for whisper-{a.whisper}, have {free:.0f} MB; use a smaller --whisper")
        arc = HOME / f"whisper-{a.whisper}.tar.bz2"
        download(f"{GITHUB_ASR}/sherpa-onnx-whisper-{a.whisper}.tar.bz2", arc)
        wd.mkdir(parents=True, exist_ok=True)
        with tarfile.open(arc, "r:bz2") as tf:  # only int8 weights + tokens: ~40% of the archive
            for m in tf.getmembers():
                if m.isfile() and (m.name.endswith("int8.onnx") or m.name.endswith("tokens.txt")):
                    m.name = m.name.split("/")[-1]
                    tf.extract(m, wd)
        arc.unlink()
        print("downloaded whisper model ->", wd)
    if not VAD_MODEL.exists():
        download(f"{GITHUB_ASR}/silero_vad.onnx", VAD_MODEL)
        print("downloaded silero vad")
    TESSDATA.mkdir(exist_ok=True)
    for lang in a.ocr_langs:
        dest = TESSDATA / f"{lang}.traineddata"
        if not dest.exists():
            download(TESSDATA_URL.format(lang=lang), dest)
            print("downloaded tessdata", lang)
    print("setup done")


if __name__ == "__main__":
    main()

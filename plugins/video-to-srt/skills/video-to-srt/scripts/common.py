"""Shared helpers for the video-to-srt scripts (paths, audio loading, time formats)."""
import os
import re
import subprocess
import sys
from pathlib import Path

# Everything downloaded (models, traineddata, cached wavs) lives here; override with V2S_HOME.
HOME = Path(os.environ.get("V2S_HOME", Path.home() / ".cache" / "video-to-srt"))
VAD_MODEL = HOME / "silero_vad.onnx"
TESSDATA = HOME / "tessdata"
GITHUB_ASR = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models"
TESSDATA_URL = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/{lang}.traineddata"


def whisper_dir(size: str) -> Path:
    return HOME / f"sherpa-whisper-{size}"


def run(cmd, check=True, **kw):
    return subprocess.run(cmd, check=check, capture_output=True, text=True, **kw)


def to_wav16k(media: str) -> Path:
    """Return a cached 16 kHz mono wav for any audio/video file."""
    src = Path(media)
    out = HOME / "cache" / (src.stem + ".16k.wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(out)])
    return out


def load_audio(media: str):
    import soundfile as sf
    x, sr = sf.read(str(to_wav16k(media)), dtype="float32")
    return x, sr


def parse_time(v) -> float:
    """Accept seconds (12.5), 'M:SS.s', 'H:MM:SS.mmm' or SRT '00:01:02,500'."""
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", ".")
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return float(s)
    parts = [float(p) for p in s.split(":")]
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


def fmt_srt(t: float) -> str:
    ms = round(t * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def fmt_short(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:04.1f}"


def die(msg: str, code: int = 1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)

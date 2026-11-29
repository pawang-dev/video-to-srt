# Locked-down sandbox notes

Seen in the Claude.ai sandbox (check with `setup_env.py --check`; it may differ):
- Reachable: github.com, raw.githubusercontent.com, release-assets.githubusercontent.com, pypi.org,
  files.pythonhosted.org, archive.ubuntu.com. Blocked: huggingface.co, most other hosts.
  -> faster-whisper/openai-whisper cannot fetch weights; sherpa-onnx Whisper ONNX from GitHub works.
- Disk can be only a few GB: torch/CUDA wheels (stable-ts, whisperx, demucs) overflow it. Avoid them.
  `pip install --break-system-packages sherpa-onnx numpy soundfile pillow` is small and works.
- One CPU core: Whisper small (int8) transcribes ~1 s of audio per ~0.4 s; a 3-minute clip's full
  probe set takes minutes. Probe only the spans in question.
- GitHub API is rate-limited; use direct release URLs (`.../releases/download/asr-models/<file>`).
- tesseract binary may exist without language data; setup_env.py fetches `tessdata_best` from
  raw.githubusercontent.com into $V2S_HOME/tessdata.
- If a domain is blocked and no alternative exists, tell the user which domain to allow in their
  network settings, or give them the command to run locally (stable-ts + the same workflow).

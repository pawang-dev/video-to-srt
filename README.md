<div align="center">

<img src="assets/social-preview.png" alt="video-to-srt: accurate .srt subtitles from any video, for Claude Code, Codex and Antigravity" width="720">

# video-to-srt

**Generate accurate `.srt` subtitles from any video or audio, in any language, with an AI agent.**
Works for songs, lyrics, music under speech, two-person dialogue and text burned into the video.

[![CI](https://github.com/pawang-dev/video-to-srt/actions/workflows/ci.yml/badge.svg)](https://github.com/pawang-dev/video-to-srt/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/pawang-dev/video-to-srt?color=0EA5A4)](https://github.com/pawang-dev/video-to-srt/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-0EA5A4.svg)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)](#claude-code)
[![Codex plugin](https://img.shields.io/badge/Codex-plugin-10A37F)](#codex)
[![Antigravity agy](https://img.shields.io/badge/Antigravity-agy-60A5FA)](#antigravity-agy)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-0B1220)](skills/video-to-srt/SKILL.md)

[English](README.md) · [Bahasa Indonesia](README.id.md) · [pawang.dev](https://www.pawang.dev)

</div>

## What is video-to-srt?

**video-to-srt is an open-source agent skill and plugin that makes an AI coding agent produce accurate `.srt` subtitle files from a video.**
It installs into **Claude Code**, **OpenAI Codex** and **Google Antigravity (`agy`)**, and also runs as a plain
`SKILL.md` in any agent that supports the open skills format.

Instead of trusting one automatic transcript, the agent follows a measured workflow:

1. **Look** at the video first (contact sheet, loudness profile) to see what kind of media it is.
2. **Read on-screen text** with OCR (burned-in subtitles, lyric captions, chat bubbles).
3. **Measure speech and singing** with short-window speech recognition, so each line gets its own start and end time.
4. **Build and validate** the `.srt` (overlaps, reading speed, ffmpeg parse check).
5. **Check coverage**: list every stretch where audio is active but no subtitle exists, then fill the gaps.

> **Status:** early release (v0.1.0). Built and tested on a real music-and-dialogue video; see [Limitations](#limitations).

## Why not just run Whisper on the whole file?

| Problem with a one-shot transcript | What video-to-srt does instead |
|---|---|
| Whisper drops or garbles sung parts and music-backed speech | Forces the language per region and measures with short windows |
| Wrong language detected in mixed-language media | Separate passes per language |
| Text already on screen is re-guessed (and misspelled) | OCRs the on-screen text and prefers it for spelling and accents |
| Repeated lyrics appear once in the caption but twice in the audio | Measures each repetition and gives it its own cues |
| You never learn what is missing | `coverage.py` lists audio with no subtitle |
| Quick replies between sections vanish | Gap report finds them; the workflow adds them |

## Install

Pick your agent. The repository root is the plugin, so all three install from the same place.

### Claude Code

```bash
/plugin marketplace add pawang-dev/video-to-srt
/plugin install video-to-srt@pawang-dev
```

### Codex

```bash
codex plugin marketplace add pawang-dev/video-to-srt
codex plugin add video-to-srt@pawang-dev
```

Start a new task after installing, then check that the `video-to-srt` skill appears in the `$` skill picker.

### Antigravity (`agy`)

```bash
agy plugin install https://github.com/pawang-dev/video-to-srt
agy plugin list
```

From a local clone: `agy plugin install .`

### Claude.ai, or any agent that reads `SKILL.md`

- Download `video-to-srt.skill` from the [latest release](https://github.com/pawang-dev/video-to-srt/releases/latest) and upload it under *Settings → Capabilities → Skills*.
- Or copy `skills/video-to-srt/` into your agent's skills folder (for example `.agents/skills/`).
- Or use the open installer: `npx skills add pawang-dev/video-to-srt`.

## Use it

Just ask your agent, with the video in the project folder or attached:

```text
Make an accurate .srt for demo.mp4. It's a song with some spoken parts.
```

```text
My subtitles are missing lines in the second half. Compare song.srt with song.mp4 and fix it.
```

```text
Buat file srt dari video ini. Hasil sebelumnya tidak akurat dan banyak lirik yang hilang.
```

The agent loads the skill, sets up what it needs (models are downloaded from GitHub, which works in locked-down sandboxes),
runs the workflow, and returns the `.srt` together with a short report of what was measured and what was inferred.

## How it works

```mermaid
flowchart LR
    V[Video / audio] --> P[probe_video.py<br/>contact sheet + loudness]
    P --> O[ocr_frames.py<br/>on-screen text]
    P --> A[asr_probe.py<br/>slide / prefix windows]
    O --> C[Assemble cues<br/>cues.json]
    A --> C
    C --> B[build_srt.py<br/>validate + write .srt]
    B --> G[coverage.py<br/>find missing lines]
    G -->|gaps| A
    G -->|clean| R[Final .srt + report]
```

| Script | Purpose |
|---|---|
| `setup_env.py` | Check the environment and download Whisper ONNX, Silero VAD and Tesseract language data |
| `probe_video.py` | Streams, duration, frame contact sheet, loudness per 5 s |
| `ocr_frames.py` | OCR a screen region over time, de-duplicated into text segments |
| `asr_probe.py` | `window`, `slide`, `prefix` and `vad` probes to locate words in time |
| `build_srt.py` | Build, parse and check SRT (overlaps, speed, ffmpeg parse) |
| `coverage.py` | List active audio that has no subtitle |

Details and hard-won lessons: [`references/lessons.md`](skills/video-to-srt/references/lessons.md).

## FAQ

### How do I create an SRT file from a video for free?
Install video-to-srt in Claude Code, Codex or Antigravity and ask the agent to subtitle your video. The speech models
(Whisper via sherpa-onnx) and OCR (Tesseract) are open source and run locally.

### Why is my auto-generated SRT out of sync or missing lines?
Plain speech detection drops sung and music-backed audio and cuts segments at the wrong places. video-to-srt measures
timings on short windows and then runs a coverage check that lists every unsubtitled stretch of active audio.

### Does it work for songs and lyrics?
Yes. It reads lyric captions from the frame when they exist, measures each sung line, and handles repeated choruses
(the caption shows a couplet once; the audio sings it twice). Accuracy for music-backed singing is about ±0.3 s.

### Which languages are supported?
Any language that Whisper (about 100 languages) and Tesseract can handle. You choose the language per region, which also
makes mixed-language videos (for example English and Spanish) work.

### Does it need a GPU or internet?
No GPU. Internet is only needed once to download models (from GitHub). Everything else runs locally on CPU.

### Is it a replacement for a human subtitler?
No. It gives you an accurate first version plus a list of lines worth a human listen. Fine-tune in Subtitle Edit or Aegisub.

## Limitations

- Heavy music lowers accuracy; vocal separation (Demucs) is not bundled because of its download size.
- Whisper `small` is the default model (it fits small sandboxes); slang, names and sung words can be misheard. OCR text wins when both exist.
- The `faster-whisper` backend is included for machines with unrestricted internet but has not been exercised yet.
- Tested on one music-and-dialogue video so far. Please open an issue with other media types.

## Repository layout

```text
skills/video-to-srt/                the skill: SKILL.md, scripts/, references/
plugin.json                         portable manifest (Antigravity agy, Codex)
.claude-plugin/plugin.json          Claude Code manifest
.claude-plugin/marketplace.json     Claude Code marketplace (also read by Codex)
.agents/plugins/marketplace.json    Codex marketplace
docs/flow.md                        how changes are made here (Issue → Commit → PR → Review → Merge)
scripts/                            repo tooling (validate, package, start-task, open-pr)
```

## Contributing

Contributions are welcome, from new language notes to bug reports on tricky videos. Read [CONTRIBUTING.md](CONTRIBUTING.md)
and the [workflow](docs/flow.md). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE) © 2026 [pawang-dev](https://www.pawang.dev).
Built on [OpenAI Whisper](https://github.com/openai/whisper), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx),
[Silero VAD](https://github.com/snakers4/silero-vad), [Tesseract](https://github.com/tesseract-ocr/tesseract) and [FFmpeg](https://ffmpeg.org).

<sub>Keywords: video to srt, generate subtitles from video, srt generator, auto subtitle, lyrics subtitles, transcribe video, speech to text, whisper subtitles, Claude Code plugin, Codex plugin, Antigravity plugin, agent skill.</sub>

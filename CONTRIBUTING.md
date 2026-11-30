# Contributing to video-to-srt

Thanks for helping! Bug reports on tricky videos are as valuable as code.

## Ways to contribute

- **Report a video that fails** (wrong timing, dropped lyrics, wrong language). Describe the media type, language(s) and which step failed. Never attach copyrighted media; a short synthetic clip or a description is enough.
- **Improve the skill**: instructions in `skills/video-to-srt/SKILL.md`, lessons in `references/lessons.md`, scripts in `scripts/`.
- **Add language notes**: OCR/ASR tips for a language or script (Tesseract code, Whisper quirks).
- **Exercise the `faster-whisper` backend** on a machine with unrestricted internet and report results.
- **Docs and translations**: README translations are welcome (`README.<lang>.md`).

## How changes are made (mandatory)

This repository uses a strict **Issue → Commit → PR → Review → Merge** flow, enforced by git hooks, GitHub Actions
and a branch ruleset. The short version is below; the full picture is in [docs/flow.md](docs/flow.md).

```bash
git clone https://github.com/pawang-dev/video-to-srt && cd video-to-srt
git config core.hooksPath .githooks          # enable the local guards (once)

# 1. Issue + branch (problem and acceptance criteria go in the body file)
scripts/start-task.sh fix short-slug "Short title" body.md

# 2. Work and commit (Conventional Commits, one logical change per commit)
git commit -m "fix(ocr): keep accents when polarity is light"

# 3. Verify, then open the PR
python3 scripts/validate-plugin.py && bash tests/flow.test.sh
python3 -m unittest discover -s tests/skill -v   # needs numpy, soundfile, pillow, ffmpeg, tesseract; tests skip when a tool is missing
scripts/open-pr.sh pr-body.md
```

Branches are named `<type>/<issue>-<slug>` with type one of `feat fix docs refactor test chore ci`.
Commit subjects and PR titles follow Conventional Commits. A PR must contain `Closes #<issue>`.
Never push to `main`, use `--no-verify` or `--force`, or edit hooks, workflows or rulesets to get past a failing check.

## Review

Someone other than the author reviews the diff against the issue and ends the review with `Verdict: approve` or
`Verdict: changes`. Reviews list concrete findings (file and line). Merging happens only when all checks are green.

## Development notes

- Python 3.9+, standard library plus `numpy`, `soundfile`, `pillow`, `sherpa-onnx`. Do not add heavy dependencies
  (the skill must run in small sandboxes where torch does not fit).
- Models must come from hosts reachable in locked-down sandboxes (GitHub). Keep `references/sandbox.md` accurate.
- Keep `SKILL.md` short and imperative; move detail to `references/`. State *why*, not only *what*.
- Changing behavior? Re-run the scripts on a real clip and say what you observed in the PR (**Verification**).
- Releasing: in a release PR bump the version in `plugin.json`, `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (the validator checks they match),
  rename `## [Unreleased]` in `CHANGELOG.md` to `## [X.Y.Z] - date`, and merge. Then tag the merge commit on `main`:
  `git tag vX.Y.Z && git push origin vX.Y.Z`. The Release workflow validates, packages `video-to-srt.skill` and publishes the GitHub
  release with that changelog section as notes (it refuses tags that are not on `main` or do not match the version).
  update `CHANGELOG.md`, then tag `vX.Y.Z`.

## Code of conduct

Be kind and constructive. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

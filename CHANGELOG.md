# Changelog

All notable changes are documented here. Format: [Keep a Changelog](https://keepachangelog.com/), versioning: [SemVer](https://semver.org/).

## [Unreleased]

## [0.1.1] - 2026-11-30

### Added
- `.gitignore` entries for `*.patch`, `*.zip`, `*.tar.gz`, `*.bundle` and `.bundle/`.
- Ruleset bypass for repository admins in *pull request only* mode; the validator rejects any other bypass mode.
- `scripts/bootstrap-github.sh` sets the default merge commit message to "Pull request title".
- Unit tests for the skill scripts (`tests/skill/`, run in CI as the `skill-tests` job): time formats, SRT build/parse/check,
  coverage gaps on synthetic audio, OCR preprocessing and the ASR noise filter.
- Release workflow: pushing a `vX.Y.Z` tag on `main` validates, packages `video-to-srt.skill` and publishes the release with the
  CHANGELOG section as notes (`scripts/release-notes.sh`).
- CI and release badges in the README.

### Changed
- The repository root is now the plugin: the skill moved to `skills/video-to-srt/`, `plugins/` and the redundant
  `.codex-plugin/plugin.json` were removed (Codex reads the portable root `plugin.json`). Antigravity installs with
  `agy plugin install https://github.com/pawang-dev/video-to-srt`.
- Wiki, Projects and Discussions are turned off (Issues stay on); `scripts/bootstrap-github.sh` applies this.

## [0.1.0] - 2026-11-29

### Added
- `video-to-srt` skill: probe, on-screen OCR, windowed speech measurement, SRT build/validate, coverage check.
- Plugin packaging for Claude Code, Codex and Antigravity (`agy`), plus marketplaces for Claude Code and Codex.
- Issue → Commit → PR → Review → Merge workflow (git hooks, GitHub Actions, ruleset).

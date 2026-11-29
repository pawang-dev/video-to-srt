# Changelog

All notable changes are documented here. Format: [Keep a Changelog](https://keepachangelog.com/), versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Changed
- The repository root is now the plugin: the skill moved to `skills/video-to-srt/`, `plugins/` and the redundant
  `.codex-plugin/plugin.json` were removed (Codex reads the portable root `plugin.json`). Antigravity installs with
  `agy plugin install https://github.com/pawang-dev/video-to-srt`.

## [0.1.0] - 2026-11-29

### Added
- `video-to-srt` skill: probe, on-screen OCR, windowed speech measurement, SRT build/validate, coverage check.
- Plugin packaging for Claude Code, Codex and Antigravity (`agy`), plus marketplaces for Claude Code and Codex.
- Issue → Commit → PR → Review → Merge workflow (git hooks, GitHub Actions, ruleset).

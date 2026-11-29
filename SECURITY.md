# Security Policy

## Supported versions

Only the latest release receives fixes.

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Use GitHub's private
[security advisory](https://github.com/pawang-dev/video-to-srt/security/advisories/new) form, or contact the maintainers
through https://www.pawang.dev. Expect an acknowledgement within a few days.

## Scope notes

The skill's scripts download model files from GitHub release URLs and run `ffmpeg`, `tesseract` and `pip`. Reports about
unsafe downloads, path handling, or command injection through file names are in scope.

#!/usr/bin/env bash
# Usage: package-skill.sh [output-dir]
# Builds dist/video-to-srt.skill (a zip of the skill folder) for Claude.ai upload and GitHub releases.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-$root/dist}
mkdir -p "$out"
rm -f "$out/video-to-srt.skill"
cd "$root/plugins/video-to-srt/skills"
zip -qr "$out/video-to-srt.skill" video-to-srt -x '*/__pycache__/*' '*.pyc'
printf 'Built %s\n' "$out/video-to-srt.skill"

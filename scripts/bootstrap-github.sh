#!/usr/bin/env bash
# One-time publishing of this project to GitHub with the gh CLI.
# Usage: scripts/bootstrap-github.sh            (run from a fresh checkout that has no .git yet)
# Needs: git, gh (logged in: `gh auth login`), zip. Safe order: first commit -> create+push -> topics/settings -> ruleset -> release.
set -euo pipefail

OWNER=pawang-dev
REPO=video-to-srt
HOMEPAGE=https://www.pawang.dev
VERSION=0.1.0
DESCRIPTION="AI agent skill that turns any video into accurate .srt subtitles: songs, lyrics, dialogue, any language. Plugin for Claude Code, Codex and Antigravity (agy)."
TOPICS=srt,subtitles,subtitle-generator,video-to-srt,transcription,speech-to-text,whisper,ocr,lyrics,ffmpeg,multilingual,agent-skills,claude-code,claude-code-plugin,codex,codex-plugin,antigravity,ai-agents,sherpa-onnx,tesseract

cd "$(dirname "$0")/.."
command -v gh >/dev/null || { echo "ERROR: gh CLI not found" >&2; exit 1; }
gh auth status >/dev/null 2>&1 || { echo "ERROR: run 'gh auth login' first" >&2; exit 1; }

# 1. Local repository. The hooks allow the very first commit on main and the first push that creates it.
[[ -d .git ]] || git init -q -b main
git config core.hooksPath .githooks
git rev-parse --verify --quiet HEAD >/dev/null || {
  git add -A
  git commit -q -m "chore: initial commit"
}

# 2. Create the remote repository and push main.
gh repo create "$OWNER/$REPO" --public --description "$DESCRIPTION" --homepage "$HOMEPAGE" \
  --source=. --remote=origin --push

# 3. Topics and settings: Issues on; Wiki, Projects and Discussions off; merge commits only (matches the ruleset).
gh repo edit "$OWNER/$REPO" --add-topic "$TOPICS" --enable-issues --enable-wiki=false --enable-projects=false --enable-discussions=false \
  --delete-branch-on-merge --enable-merge-commit --enable-squash-merge=false --enable-rebase-merge=false

# 3b. Merge commit default = "Pull request title": clean Conventional Commit subjects on main ("feat: ... (#12)").
#     Prints the stored values so a wrong enum mapping is visible immediately.
gh api --method PATCH "repos/$OWNER/$REPO" -f merge_commit_title=PR_TITLE -f merge_commit_message=BLANK \
  --jq '"merge commit default: title=\(.merge_commit_title) message=\(.merge_commit_message)"'

# 4. Branch ruleset: PR required, pr-policy + review-gate must pass, no force-push or deletion of main.
#    Repository admins can bypass only through a pull request (never push straight to main).
gh api --method POST "repos/$OWNER/$REPO/rulesets" --input .github/ruleset.json >/dev/null

# 5. First release with the .skill file attached (for Claude.ai upload).
bash scripts/package-skill.sh
gh release create "v$VERSION" dist/video-to-srt.skill --repo "$OWNER/$REPO" --title "v$VERSION" \
  --notes "First release. Agent skill and plugin for Claude Code, Codex and Antigravity (agy). See CHANGELOG.md."

printf '\nDone: https://github.com/%s/%s\n' "$OWNER" "$REPO"
printf 'Manual step: upload assets/social-preview.png at Settings -> General -> Social preview.\n'

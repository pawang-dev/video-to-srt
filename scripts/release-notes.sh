#!/usr/bin/env bash
# Usage: release-notes.sh X.Y.Z   (a leading "v" is accepted)
# Prints the CHANGELOG.md section of that version, without its heading. Fails if there is none.
set -euo pipefail
version=${1:?usage: release-notes.sh X.Y.Z}
version=${version#v}
root=$(cd "$(dirname "$0")/.." && pwd)
changelog=${CHANGELOG:-$root/CHANGELOG.md}   # override for tests
notes=$(awk -v v="$version" '
  /^## \[/ { if (found) exit; if (index($0, "[" v "]")) { found = 1; next } }
  found { print }
' "$changelog")
if [[ -z "${notes//[[:space:]]/}" ]]; then
  echo "ERROR: no CHANGELOG.md section for version $version (rename [Unreleased] in the release PR)" >&2
  exit 1
fi
printf '%s\n' "$notes"

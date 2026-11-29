#!/usr/bin/env python3
"""Validate the plugin packaging for Claude Code, Codex and Antigravity (agy).

The repository root is the plugin: .claude-plugin/plugin.json (Claude Code), plugin.json (portable: agy, Codex),
skills/<name>/SKILL.md. Checks: manifests parse, name/version agree everywhere, marketplace paths exist, SKILL.md frontmatter
is valid, every skill script compiles. Exit code 1 on any problem. Stdlib only.
"""
import json
import py_compile
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT  # the repository root is the plugin
errors: list[str] = []


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - report any parse problem
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return {}


claude = load(PLUGIN / ".claude-plugin" / "plugin.json")
portable = load(PLUGIN / "plugin.json")
claude_mkt = load(ROOT / ".claude-plugin" / "marketplace.json")
codex_mkt = load(ROOT / ".agents" / "plugins" / "marketplace.json")

# name and version must be identical everywhere
seen = {"claude": claude, "portable": portable}
for key, m in seen.items():
    for field in ("name", "version", "description", "license"):
        if not m.get(field):
            errors.append(f"{key} manifest is missing '{field}'")
for field in ("name", "version", "description"):
    values = {k: m.get(field) for k, m in seen.items()}
    if len(set(values.values())) > 1:
        errors.append(f"'{field}' differs between manifests: {values}")
if not re.fullmatch(r"\d+\.\d+\.\d+", str(claude.get("version", ""))):
    errors.append("version must be semver x.y.z")

# marketplaces point at the plugin directory
for entry in claude_mkt.get("plugins", []):
    if not (ROOT / entry["source"]).is_dir():
        errors.append(f"claude marketplace source missing: {entry['source']}")
    if entry.get("version") != claude.get("version"):
        errors.append("claude marketplace version differs from plugin version")
for entry in codex_mkt.get("plugins", []):
    src = entry["source"]["path"] if isinstance(entry["source"], dict) else entry["source"]
    if not src.startswith("./") or not (ROOT / src).is_dir():
        errors.append(f"codex marketplace path invalid: {src}")
    if entry.get("name") != claude.get("name"):
        errors.append("codex marketplace plugin name differs from manifest name")

# ruleset: valid JSON, required checks present, admin bypass only through a pull request
ruleset = load(ROOT / ".github" / "ruleset.json")
contexts = {c.get("context") for r in ruleset.get("rules", []) if r.get("type") == "required_status_checks"
            for c in r.get("parameters", {}).get("required_status_checks", [])}
if not {"pr-policy", "review-gate"} <= contexts:
    errors.append("ruleset must require the pr-policy and review-gate status checks")
for actor in ruleset.get("bypass_actors") or []:
    if actor.get("bypass_mode") != "pull_request":
        errors.append(f"ruleset bypass must be 'pull_request' only, found {actor.get('bypass_mode')!r}")

# skills
skills = sorted((PLUGIN / "skills").glob("*/SKILL.md"))
if not skills:
    errors.append("no SKILL.md found under skills/")
for sk in skills:
    text = sk.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{sk.relative_to(ROOT)}: missing YAML frontmatter")
        continue
    fm = dict(re.findall(r"^(\w[\w-]*):\s*(.+)$", m.group(1), re.M))
    if fm.get("name") != sk.parent.name:
        errors.append(f"{sk.relative_to(ROOT)}: frontmatter name '{fm.get('name')}' != folder '{sk.parent.name}'")
    if not (20 <= len(fm.get("description", "")) <= 1024):
        errors.append(f"{sk.relative_to(ROOT)}: description must be 20-1024 chars")
    for script in sorted((sk.parent / "scripts").glob("*.py")):
        try:
            py_compile.compile(str(script), cfile=tempfile.mktemp(suffix=".pyc"), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"{script.relative_to(ROOT)}: {exc.msg}")

if errors:
    print("FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {claude['name']} {claude['version']} - {len(skills)} skill(s), manifests consistent")

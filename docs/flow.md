# Workflow: Issue → Commit → PR → Review → Merge

Every change here, including docs and one-line fixes, follows the same five steps. People and AI agents use the same
tools, and the rules are enforced in three layers so they cannot be skipped by accident.

```mermaid
flowchart LR
    I[1. Issue<br/>start-task.sh] --> C[2. Commit<br/>branch type/issue-slug]
    C --> P[3. PR<br/>open-pr.sh]
    P --> R[4. Review<br/>separate session]
    R -->|Verdict: changes| C
    R -->|Verdict: approve| M[5. Merge<br/>gh pr merge --merge]
```

## The five steps

| # | Step | Command | Rule |
|---|---|---|---|
| 1 | **Issue** | `scripts/start-task.sh <type> <slug> "<title>" <body-file>` | Body states the problem and acceptance criteria. Reuses a matching open issue. Creates branch `<type>/<issue>-<slug>`. |
| 2 | **Commit** | `git commit -m "feat(scope): summary"` | Only on the generated branch. One logical change per commit. Conventional Commits. A `Refs: #<issue>` trailer is added automatically. |
| 3 | **PR** | `scripts/open-pr.sh <body-file>` | Run tests first. Body states what, why and how it was verified. Title is the issue title; body starts with `Closes #<issue>`. |
| 4 | **Review** | `gh pr review <n> --comment --body-file <file>` | Done by a session that did not write the code. Lists findings (file and line) and ends with `Verdict: approve` or `Verdict: changes`. |
| 5 | **Merge** | `gh pr merge <n> --merge --delete-branch` | Only when `pr-policy` and `review-gate` are green. |

Types: `feat fix docs refactor test chore ci`.

The repository's default merge commit message is "Pull request title", so each merge on `main` has a Conventional Commit
subject such as `feat(ocr): keep accents (#12)`. `git log --first-parent --oneline` then reads like a changelog.

## How it is enforced

| Layer | Files | What it blocks |
|---|---|---|
| Local git hooks (`core.hooksPath=.githooks`) | `pre-commit`, `commit-msg`, `pre-push` | Commits on non-task branches, non-conventional subjects, direct pushes to `main`/`master` |
| GitHub Actions | `.github/workflows/pr-policy.yml`, `review-gate.yml` | Bad branch/title, missing `Closes #<issue>`, missing or negative review verdict on the latest commit |
| Repository ruleset | `.github/ruleset.json` | Deleting or force-pushing the default branch; merging without a PR and green `pr-policy` + `review-gate` |

The review gate only counts reviews from `OWNER`, `MEMBER` or `COLLABORATOR`, on the **latest** commit, and the latest
verdict wins. A comment-style review with `Verdict: approve` counts, so a solo maintainer can have a separate agent session
review without needing a second GitHub account.

Repository admins are on the ruleset's bypass list in **pull request only** mode: an admin can merge a PR without waiting for
checks (for example to repair a broken workflow), but cannot push directly to the default branch. Because agents often run with
the owner's `gh` token, never use the bypass to get around a failing check; fix the cause instead.

## Never

Push to the default branch, use `--no-verify` or `--force`, edit hooks, workflows or rulesets to get past a failing check,
or create filler issues, commits or reviews to raise activity counts. If a step fails, stop and report it.

## Testing the rules

```bash
bash tests/flow.test.sh        # hooks and verdict logic in a throwaway repo (needs git and jq)
python3 scripts/validate-plugin.py   # plugin manifests and skill
```

## First-time setup of a new repository

The hooks allow exactly one bootstrap path: the very first commit (no history yet) and the first push that creates `main`.
`scripts/bootstrap-github.sh` does the whole sequence with the `gh` CLI (first commit, create and push the repository,
topics and settings, the ruleset, and the first release). After that, every change follows the five steps above.

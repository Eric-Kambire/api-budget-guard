#!/usr/bin/env bash
# run-all.sh — create one branch + commit + (optionally PR) + merge per contributor
# listed in contributors.json. Idempotent: tasks already merged into the default
# branch are skipped on re-runs.
#
# Usage:
#   ./run-all.sh <repo-url> [--local|--pr]
#   ./run-all.sh . --pr          # operate on the current checkout (GitHub Actions)
#
# Modes:
#   --local  merge each branch straight into the default branch (no gh CLI needed)
#   --pr     open a real pull request per contributor via gh, then merge it
#
# Requirements for --pr mode:
#   - gh CLI authenticated with `repo` AND `workflow` scopes
#     (the ci/stale tasks add files under .github/workflows/).
#     Run: gh auth login   (or: gh auth refresh -s workflow)
set -uo pipefail

die() { echo "ERROR: $*" >&2; exit 1; }

REPO_URL="${1:-}"
MODE="${2:---local}"
[ -z "$REPO_URL" ] && die "usage: ./run-all.sh <repo-url|.> [--local|--pr]"
[ "$MODE" = "--local" ] || [ "$MODE" = "--pr" ] || die "unknown mode: $MODE (use --local or --pr)"
command -v python3 >/dev/null || die "python3 is required"
if [ "$MODE" = "--pr" ]; then
  command -v gh >/dev/null || die "gh CLI is required for --pr mode"
fi

# --- clone (or reuse current checkout) --------------------------------------
if [ "$REPO_URL" = "." ]; then
  REPO_DIR="$PWD"
else
  WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/contrib-pipeline.XXXXXX")"
  # Native/MSYS git and bash may resolve /tmp differently; hand git a
  # Windows-style path when a converter is available.
  if command -v cygpath >/dev/null 2>&1; then
    WORKDIR_GIT="$(cygpath -w "$WORKDIR")"
  else
    WORKDIR_GIT="$WORKDIR"
  fi
  git clone "$REPO_URL" "$WORKDIR_GIT/repo" || die "clone failed: $REPO_URL"
  REPO_DIR="$WORKDIR/repo"
fi
cd "$REPO_DIR" || die "cannot enter $REPO_DIR"
[ -f contributors.json ] || die "contributors.json not found in repo root"
[ -f tasks.json ]        || die "tasks.json not found in repo root"
[ -d templates ]         || die "templates/ directory not found in repo root"

# Committer identity for merge/BUILD.log commits (feature commits carry the
# simulated contributor as author).
git config user.name "contrib-pipeline[bot]"
git config user.email "contrib-pipeline[bot]@localhost"

DEFAULT_BRANCH="$(git remote show origin 2>/dev/null | sed -n 's/.*HEAD branch: //p')"
DEFAULT_BRANCH="${DEFAULT_BRANCH:-main}"

# --- helpers -----------------------------------------------------------------
list_entries() {
  python3 - <<'PY'
import json, sys
contributors = json.load(open("contributors.json", encoding="utf-8"))["contributors"]
tasks = json.load(open("tasks.json", encoding="utf-8"))["tasks"]
seen = set()
for c in contributors:
    name, email, task = c["name"], c["email"], c["task"]
    if name in seen:
        continue
    seen.add(name)
    if task not in tasks:
        print(f"unknown task '{task}' for {name}", file=sys.stderr)
        continue
    t = tasks[task]
    print("\t".join([name, email, task, t["path"], t["message"], t["pr_title"], t["pr_body"]]))
PY
}

render_template() {
  python3 - "$1" "$2" "$3" <<'PY'
import json, os, sys, datetime
task, name, email = sys.argv[1], sys.argv[2], sys.argv[3]
t = json.load(open("tasks.json", encoding="utf-8"))["tasks"][task]
tpl = open(os.path.join("templates", t["template"]), encoding="utf-8").read()
out = (tpl.replace("{{NAME}}", name)
          .replace("{{EMAIL}}", email)
          .replace("{{DATE}}", datetime.date.today().isoformat()))
path = t["path"]
d = os.path.dirname(path)
if d:
    os.makedirs(d, exist_ok=True)
open(path, "w", encoding="utf-8", newline="\n").write(out)
PY
}

process_one() {
  local name="$1" email="$2" task="$3" path="$4" message="$5" pr_title="$6" pr_body="$7"
  local branch="${name}-${task}"
  local marker="contrib-pipeline:${task}"

  git fetch -q origin || return 1

  # idempotency: file already on the default branch?
  if git show "origin/$DEFAULT_BRANCH:$path" >/dev/null 2>&1; then
    if git show "origin/$DEFAULT_BRANCH:$path" | grep -qF "$marker"; then
      echo "SKIP $task (already merged)"
    else
      echo "SKIP $task ($path exists and is not pipeline-managed)"
    fi
    return 0
  fi

  git checkout -q -B "$branch" "origin/$DEFAULT_BRANCH" || return 1
  render_template "$task" "$name" "$email" || return 1
  git add "$path" || return 1
  git -c user.name="$name" -c user.email="$email" \
      commit -q -m "$message" \
                -m "Contributor: $name <$email> (simulated)" || return 1
  git push -q --force origin "$branch" || return 1

  if [ "$MODE" = "--pr" ]; then
    if ! gh pr view "$branch" >/dev/null 2>&1; then
      gh pr create --base "$DEFAULT_BRANCH" --head "$branch" \
        --title "$pr_title" \
        --body "$pr_body

Contributor: \`$name <$email>\` (simulated)" >/dev/null || return 1
    fi
    gh pr merge "$branch" --merge >/dev/null || return 1
  else
    git checkout -q -B "$DEFAULT_BRANCH" "origin/$DEFAULT_BRANCH" || return 1
    git merge -q --no-ff "$branch" -m "merge: $pr_title" || return 1
    git push -q origin "$DEFAULT_BRANCH" || return 1
  fi

  echo "MERGED $task ($branch)"
}

# --- main loop ---------------------------------------------------------------
merged=0; skipped=0; failed=0; failed_list=""
while IFS=$'\t' read -r name email task path message pr_title pr_body; do
  [ -z "${name:-}" ] && continue
  if out="$(process_one "$name" "$email" "$task" "$path" "$message" "$pr_title" "$pr_body")"; then
    echo "$out"
    case "$out" in
      MERGED*) merged=$((merged+1)) ;;
      *)       skipped=$((skipped+1)) ;;
    esac
  else
    failed=$((failed+1)); failed_list="$failed_list $task"
    echo "FAILED $task" >&2
  fi
done < <(list_entries)

# --- BUILD.log ---------------------------------------------------------------
git fetch -q origin || true
git checkout -q -B "$DEFAULT_BRANCH" "origin/$DEFAULT_BRANCH" || die "cannot checkout $DEFAULT_BRANCH"

{
  echo "# BUILD.log"
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "repo: $REPO_URL"
  echo "branch: $DEFAULT_BRANCH"
  echo "mode: $MODE"
  echo "merged: $merged"
  echo "skipped: $skipped"
  echo "failed: $failed"
  [ -n "$failed_list" ] && echo "failed tasks:$failed_list"
  echo
  echo "## git log ($DEFAULT_BRANCH, latest 60)"
  git log --oneline --decorate -n 60
} > BUILD.log

git add -f BUILD.log   # -f: the repo's .gitignore may ignore *.log
if git cat-file -e "HEAD:BUILD.log" 2>/dev/null && [ "$merged" -eq 0 ]; then
  echo "no new merges; leaving committed BUILD.log as-is"
elif ! git diff --cached --quiet; then
  git commit -q -m "chore: update BUILD.log [skip ci]"
  git push -q origin "$DEFAULT_BRANCH" || echo "WARN: could not push BUILD.log" >&2
fi

echo
echo "== summary: $merged merged, $skipped skipped, $failed failed =="
[ "$REPO_URL" != "." ] && echo "workspace: $REPO_DIR"
[ "$failed" -gt 0 ] && exit 1
exit 0

#!/usr/bin/env bash
# run.parallel.sh — run the four checks side by side from Git Bash, each from the folder its file lives in.
#
# What went wrong in the Julia REPL (2026-11-25):
#   1. run(`go run rust.go …`) and run(`julia Node.jl --verify`) ran from C:\WINDOWS\system32, where neither file is.
#   2. The gh and git lines were PowerShell (Select-Object, Get-ChildItem, $_ …) typed into Julia: a ParseError, never run.
#   3. The repository is elihu3tz/ring_of_alefbet (underscores); ring-of-alefbet (hyphens) does not exist.
#   4. In Git Bash an argument like /init is rewritten to C:/Program Files/Git/init unless MSYS_NO_PATHCONV=1.
#
# Use, in Git Bash (not in julia>, not in PowerShell):
#   bash run.parallel.sh                      look for rust.go and Node.jl under the usual folders
#   bash run.parallel.sh /c/path/to/folder    look under this folder first (more folders may follow)
#   RING_DRY=1 bash run.parallel.sh           print what would run, run nothing
#   RUST_GO=/c/…/rust.go NODE_JL=/c/…/Node.jl bash run.parallel.sh      name the files yourself
#   GO_ARGS="-mode both -ctx /init"  NODE_ARGS="--verify"                the arguments, as typed in the REPL
#
# It writes only its own logs (a few KB) into $RING_LOG, default a new folder under ${TMPDIR:-/tmp}.
# Verdict per job: T = ran and exit 0, F = ran and exit not 0, U = could not run (file or tool not found). U is not F.
set -u

REPO="${RING_REPO:-elihu3tz/ring_of_alefbet}"
GO_ARGS="${GO_ARGS:--mode both -ctx /init}"
NODE_ARGS="${NODE_ARGS:---verify}"
DRY="${RING_DRY:-0}"
LOG="${RING_LOG:-${TMPDIR:-/tmp}/ring-run.$$}"
DEPTH="${RING_DEPTH:-4}"

ROOTS=("$@")
[ -d "$PWD" ] && ROOTS+=("$PWD")
for d in "$HOME/Downloads" "/c/Users/${USERNAME:-${USER:-}}/Downloads" "$HOME"; do
  [ -d "$d" ] && ROOTS+=("$d")
done

find_file() {  # find_file <name>  → first match under the roots, or nothing
  local name="$1" r hit
  for r in "${ROOTS[@]}"; do
    hit=$(find "$r" -maxdepth "$DEPTH" -type f -name "$name" -not -path '*/node_modules/*' 2>/dev/null | head -n 1)
    [ -n "$hit" ] && { printf '%s\n' "$hit"; return 0; }
  done
  return 1
}

RUST_GO="${RUST_GO:-$(find_file rust.go || true)}"
NODE_JL="${NODE_JL:-$(find_file Node.jl || true)}"

mkdir -p "$LOG" || { echo "CHNK|run|log|U|cannot make $LOG"; exit 2; }

# ---------------------------------------------------------------- the four jobs
job_go() {
  [ -n "$RUST_GO" ] && [ -f "$RUST_GO" ] || { echo "rust.go not found under: ${ROOTS[*]}"; return 127; }
  command -v go >/dev/null 2>&1 || { echo "go is not on PATH"; return 127; }
  cd "$(dirname "$RUST_GO")" || return 127
  echo "cwd=$PWD"; echo "+ go run $(basename "$RUST_GO") $GO_ARGS"
  [ "$DRY" = 1 ] && return 0
  # shellcheck disable=SC2086  # the arguments are meant to split
  MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' go run "$(basename "$RUST_GO")" $GO_ARGS
}

job_julia() {
  [ -n "$NODE_JL" ] && [ -f "$NODE_JL" ] || { echo "Node.jl not found under: ${ROOTS[*]}"; return 127; }
  command -v julia >/dev/null 2>&1 || { echo "julia is not on PATH"; return 127; }
  cd "$(dirname "$NODE_JL")" || return 127
  echo "cwd=$PWD"; echo "+ julia --startup-file=no $(basename "$NODE_JL") $NODE_ARGS"
  [ "$DRY" = 1 ] && return 0
  # shellcheck disable=SC2086
  MSYS_NO_PATHCONV=1 julia --startup-file=no "$(basename "$NODE_JL")" $NODE_ARGS
}

job_gh() {
  command -v gh >/dev/null 2>&1 || { echo "gh is not on PATH"; return 127; }
  echo "+ gh auth status | head -n 6 ; gh repo view $REPO ; gh issue list -R $REPO --limit 5"
  [ "$DRY" = 1 ] && return 0
  local rc=0
  gh auth status 2>&1 | head -n 6
  gh repo view "$REPO" --json name,visibility,defaultBranchRef 2>&1 || rc=$?
  gh issue list -R "$REPO" --limit 5 2>&1 || rc=$?
  return "$rc"
}

job_git() {
  command -v git >/dev/null 2>&1 || { echo "git is not on PATH"; return 127; }
  git --version
  local base="${GIT_SCAN:-$HOME/Downloads}" g d r n=0
  [ -d "$base" ] || { echo "no folder $base"; return 127; }
  echo "+ every .git under $base, depth 3, with its first remote"
  [ "$DRY" = 1 ] && return 0
  while IFS= read -r g; do
    d=$(dirname "$g")
    r=$(git -C "$d" remote -v 2>/dev/null | head -n 1)
    printf '%s | %s\n' "$d" "${r:-no remote}"
    n=$((n + 1))
  done < <(find "$base" -maxdepth 4 -name .git 2>/dev/null)
  echo "repositories found: $n"
}

# ---------------------------------------------------------------- side by side
NAMES=(go julia gh git)
PIDS=()
START=$(date +%s)
for n in "${NAMES[@]}"; do
  ( "job_$n" ) >"$LOG/$n.log" 2>&1 &
  PIDS+=("$!")
done

FAIL=0
for i in "${!NAMES[@]}"; do
  n="${NAMES[$i]}"
  wait "${PIDS[$i]}"; rc=$?
  case "$rc" in
    0)   v=T ;;
    127) v=U ;;
    *)   v=F; FAIL=1 ;;
  esac
  echo "CHNK|run|$n|$v|exit=$rc|$LOG/$n.log"
  sed 's/^/    /' "$LOG/$n.log" | tail -n "${RING_TAIL:-12}"
done
echo "CHNK|run|all|$( [ "$FAIL" = 0 ] && echo 'no F' || echo 'F' )|seconds=$(( $(date +%s) - START ))|dry=$DRY|logs=$LOG"
exit "$FAIL"

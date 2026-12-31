#!/bin/bash
# watch.sh: the owner's watch of actions/runs (2026-12-31T00:25:52Z), completed for the ymlc shell. root=$elihu3tz env=$els
# Kept as he wrote it: the states, the CHNK line, .seen_runs, .last_ymlc_pack.sha256, the rotation by day and by MAX_CHNK_BYTES.
# Completed: REPO from outside (one state folder a repo), every completed run of the page and not the last one alone, MAX_POLLS and MAX_MINUTES (0 = his endless loop),
# an API error is said and the loop goes on, SHA256SUMS is looked for inside each artifact's folder, this run does not read itself.
# YMLC_STATE=UNREAD: the run has artifacts and the download did not hand them over (expired, or not open to this token).
# Owner, 2026-12-31T01:31:09Z: "כן, לבנות ולדחוף", on reading the pack from the commit of each run. Lines were only added.
# Where no artifact holds a ymlc.pack, the one of the run's own commit is read (PACK_PATH). BASELINE, SAME and CHANGED are then kept a branch,
# because two branches may hold two packs. A commit without a pack leaves the state as the artifact gave it.
set -euo pipefail

REPO="${REPO:-elihu3tz/ring_of_alefbet}"
OUT_ROOT="${RUNNER_TEMP:-/tmp}/els/runs/${REPO##*/}"
LAST_PACK_FILE="${OUT_ROOT}/.last_ymlc_pack.sha256"
SEEN_FILE="${OUT_ROOT}/.seen_runs"
CHNK_LOG="${OUT_ROOT}/runs.chnk"
MAX_CHNK_BYTES="${MAX_CHNK_BYTES:-1048576}" # 1 MiB ברירת מחדל לסיבוב לפי גודל
PAGE="${PAGE:-30}"; MAX_POLLS="${MAX_POLLS:-0}"; MAX_MINUTES="${MAX_MINUTES:-0}"; POLLS=0; API=0; ERRORS=0
CURRENT_DAY="$(date -u +%F)"

mkdir -p "$OUT_ROOT"
touch "$SEEN_FILE" "$CHNK_LOG"

rotate_chnk_if_needed() {
  local today size ts rotated
  today="$(date -u +%F)"
  size="$(wc -c < "$CHNK_LOG" 2>/dev/null || echo 0)"

  if [[ "$today" != "$CURRENT_DAY" || "$size" -ge "$MAX_CHNK_BYTES" ]]; then
    ts="$(date -u +%Y%m%dT%H%M%SZ)"
    rotated="${OUT_ROOT}/runs-${CURRENT_DAY}-${ts}.chnk"
    local n=0; while [[ -e "$rotated" ]]; do n=$((n + 1)); rotated="${OUT_ROOT}/runs-${CURRENT_DAY}-${ts}-${n}.chnk"; done # two in one second
    if [[ -s "$CHNK_LOG" ]]; then
      mv "$CHNK_LOG" "$rotated"
      sha256sum "$rotated" > "${rotated}.sha256"
      : > "$CHNK_LOG"
    fi
    CURRENT_DAY="$today"
  fi
}

PACK_PATH="${PACK_PATH:-idles-fuses/ymlc.pack}"
touch "$OUT_ROOT/.page" "$OUT_ROOT/.pack_heads"

# commit_pack <run id>: sets C_SHA (sha256 of the pack in the run's commit, or NONE) and C_LAST (the last one of its branch). 1 = API error.
commit_pack() {
  local row full branch blob rc=0 e="$OUT_ROOT/.err" f="$OUT_ROOT/.pack.tmp"
  C_SHA=NONE; C_LAST=""
  if ! grep -q "^$1"$'\t' "$OUT_ROOT/.page"; then
    gh api "repos/${REPO}/actions/runs?status=completed&per_page=${PAGE}" \
      --jq '.workflow_runs[] | "\(.id)\t\(.head_sha)\t\(.head_branch // "-")"' < /dev/null > "$OUT_ROOT/.page" || return 1
  fi
  row="$(grep -m 1 "^$1"$'\t' "$OUT_ROOT/.page" || true)"; [[ -n "$row" ]] || return 0
  full="$(cut -f2 <<< "$row")"; branch="$(cut -f3 <<< "$row")"
  C_LAST="$OUT_ROOT/.last_commit_pack.$(printf '%s' "$branch" | sha1sum | cut -c1-12)"
  C_SHA="$(awk -v h="$full" '$1 == h {print $2; exit}' "$OUT_ROOT/.pack_heads")"
  if [[ -z "$C_SHA" ]]; then
    blob="$(gh api "repos/${REPO}/contents/${PACK_PATH}?ref=${full}" --jq .sha < /dev/null 2> "$e")" || rc=$?
    if [[ "$rc" -ne 0 ]]; then
      grep -q 'HTTP 404' "$e" || { cat "$e" >&2; C_SHA=NONE; return 1; }
      C_SHA=NONE
    else
      C_SHA="$(awk -v b="$blob" '$3 == b {print $2; exit}' "$OUT_ROOT/.pack_heads")"
      if [[ -z "$C_SHA" ]]; then
        gh api -H 'Accept: application/vnd.github.raw+json' "repos/${REPO}/git/blobs/${blob}" < /dev/null > "$f" || return 1
        [[ "$(git hash-object --no-filters "$f")" == "$blob" ]] || return 1
        C_SHA="$(sha256sum < "$f" | cut -c1-64)"; rm -f "$f"
      fi
    fi
    printf '%s %s %s\n' "$full" "$C_SHA" "${blob:--}" >> "$OUT_ROOT/.pack_heads"
  fi
  return 0
}

read_run() {
  local RUN_ID="$1" HEAD_SHA="$2" RUN_DIR ART_COUNT PACK_FILE CUR_PACK_SHA PREV_PACK_SHA STATE d
  RUN_DIR="${OUT_ROOT}/${RUN_ID}"
  ART_COUNT="$(gh api "repos/${REPO}/actions/runs/${RUN_ID}/artifacts" --jq '.total_count // 0' < /dev/null)" || return 1
  rm -rf "$RUN_DIR"; mkdir -p "$RUN_DIR"
  if [[ "$ART_COUNT" -gt 0 ]]; then
    if gh run download "$RUN_ID" -R "$REPO" -D "$RUN_DIR/artifacts" < /dev/null; then
      (
        cd "$RUN_DIR/artifacts"
        find . -type f ! -name 'SHA256SUMS.local' -print0 \
          | sort -z \
          | xargs -0 sha256sum > "$RUN_DIR/SHA256SUMS"
      )
      printf 'run=%s artifacts=%s sha256=%s\n' "$RUN_ID" "$ART_COUNT" "$RUN_DIR/SHA256SUMS"

      while IFS= read -r d; do
        (cd "$(dirname "$d")" && sha256sum -c SHA256SUMS) || true
      done < <(find "$RUN_DIR/artifacts" -type f -name SHA256SUMS)

      PACK_FILE="$(find "$RUN_DIR/artifacts" -type f -name 'ymlc.pack' | sort | head -n 1 || true)"
      if [[ -n "$PACK_FILE" ]]; then
        CUR_PACK_SHA="$(sha256sum "$PACK_FILE" | awk '{print tolower($1)}')"
        PREV_PACK_SHA="$(cat "$LAST_PACK_FILE" 2>/dev/null || true)"

        if [[ -z "$PREV_PACK_SHA" ]]; then
          STATE="BASELINE"
        elif [[ "$CUR_PACK_SHA" == "$PREV_PACK_SHA" ]]; then
          STATE="SAME"
        else
          STATE="CHANGED"
        fi

        printf '%s\n' "$CUR_PACK_SHA" > "$LAST_PACK_FILE"
        printf 'run=%s ymlc_pack=%s state=%s\n' "$RUN_ID" "$CUR_PACK_SHA" "$STATE"
      else
        CUR_PACK_SHA="MISSING"
        STATE="MISSING"
        printf 'run=%s ymlc_pack=MISSING state=MISSING\n' "$RUN_ID"
      fi
    else
      CUR_PACK_SHA="NONE"
      STATE="UNREAD"
      printf 'run=%s artifacts=%s (not handed over)\n' "$RUN_ID" "$ART_COUNT"
    fi
  else
    CUR_PACK_SHA="NONE"
    STATE="NO_ARTIFACT"
    printf 'run=%s artifacts=0 (no artifact to download)\n' "$RUN_ID"
  fi

  if [[ "$CUR_PACK_SHA" == "NONE" || "$CUR_PACK_SHA" == "MISSING" ]]; then
    commit_pack "$RUN_ID" || return 1
    if [[ "$C_SHA" != "NONE" ]]; then
      CUR_PACK_SHA="$C_SHA"; PREV_PACK_SHA="$(cat "$C_LAST" 2>/dev/null || true)"
      if [[ -z "$PREV_PACK_SHA" ]]; then STATE="BASELINE"; elif [[ "$CUR_PACK_SHA" == "$PREV_PACK_SHA" ]]; then STATE="SAME"; else STATE="CHANGED"; fi
      printf '%s\n' "$CUR_PACK_SHA" > "$C_LAST"
      printf 'run=%s ymlc_pack=%s state=%s from=commit\n' "$RUN_ID" "$CUR_PACK_SHA" "$STATE"
    fi
  fi

  rotate_chnk_if_needed
  printf 'CHNK|RUN|%s|%s|YMLC_STATE=%s|YMLC_SHA256=%s\n' "$RUN_ID" "$HEAD_SHA" "$STATE" "$CUR_PACK_SHA" | tee -a "$CHNK_LOG"
  printf '%s\n' "$RUN_ID" >> "$SEEN_FILE"
}

while true; do
  API=0 # the exit is the one of the last poll; errors= counts them all
  rotate_chnk_if_needed

  # oldest first, so that SAME and CHANGED follow the order in time
  if LINES_NOW="$(gh api "repos/${REPO}/actions/runs?status=completed&per_page=${PAGE}" \
    --jq '.workflow_runs | reverse | .[] | "\(.id)\t\(.head_sha[0:8])"')"; then
    while IFS=$'\t' read -r id sha; do
      [[ -n "$id" && "$id" != "${GITHUB_RUN_ID:-}" ]] || continue
      grep -qx "$id" "$SEEN_FILE" && continue
      read_run "$id" "$sha" || { API=1; printf 'CHNK|API|%s|run=%s|exit=1\n' "$REPO" "$id"; }
    done <<< "$LINES_NOW"
  else
    API=1; printf 'CHNK|API|%s|runs|exit=1\n' "$REPO"
  fi

  POLLS=$((POLLS + 1)); ERRORS=$((ERRORS + API))
  [[ "$MAX_POLLS" -eq 0 || "$POLLS" -lt "$MAX_POLLS" ]] || break
  [[ "$MAX_MINUTES" -eq 0 || "$SECONDS" -lt $((MAX_MINUTES * 60)) ]] || break
  sleep 30
done
printf 'CHNK|END|%s|polls=%s|errors=%s|seen=%s|exit=%s\n' "$REPO" "$POLLS" "$ERRORS" "$(wc -l < "$SEEN_FILE")" "$API"
exit "$API"

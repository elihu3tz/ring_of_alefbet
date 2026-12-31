#!/usr/bin/env python3
from __future__ import annotations

import argparse
import glob
import os
import re
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class RunRow:
    source: str
    line_no: int
    run_id: str
    head_sha: str
    state: str
    ymlc_sha256: str


LINE_RE = re.compile(
    r"^CHNK\|RUN\|([^|]+)\|([^|]+)\|YMLC_STATE=([^|]+)\|YMLC_SHA256=([^|\s]+)$"
)


def load_rows(patterns: list[str], dedup_runs: bool = True) -> tuple[list[RunRow], int]:
    files: list[str] = []
    for pat in patterns:
        files.extend(glob.glob(pat))
    files = sorted(set(files))

    rows: list[RunRow] = []
    seen_runs: set[str] = set()
    duplicates = 0

    for path in files:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line_no, raw in enumerate(fh, start=1):
                line = raw.strip()
                m = LINE_RE.match(line)
                if not m:
                    continue
                run_id, head_sha, state, sha = m.groups()
                if dedup_runs and run_id in seen_runs:
                    duplicates += 1
                    continue
                seen_runs.add(run_id)
                rows.append(
                    RunRow(
                        source=os.path.basename(path),
                        line_no=line_no,
                        run_id=run_id,
                        head_sha=head_sha,
                        state=state,
                        ymlc_sha256=sha,
                    )
                )
    return rows, duplicates


def main() -> None:
    out_root = os.environ.get("RUNNER_TEMP", "/tmp") + "/els/runs"
    parser = argparse.ArgumentParser(
        description="Read-only audit of YMLC_SHA256 changes grouped by whether HEAD changed."
    )
    parser.add_argument(
        "patterns",
        nargs="*",
        default=[f"{out_root}/runs*.chnk"],
        help="Glob patterns for CHNK logs (default: $RUNNER_TEMP/els/runs/runs*.chnk)",
    )
    parser.add_argument(
        "--include-missing",
        action="store_true",
        help="Include MISSING/NONE sha values in transition checks",
    )
    parser.add_argument(
        "--keep-duplicates",
        action="store_true",
        help="Do not deduplicate repeated run_id entries across rotated logs",
    )
    args = parser.parse_args()

    rows, duplicates = load_rows(args.patterns, dedup_runs=not args.keep_duplicates)
    if not rows:
        print("NO_RUN_ROWS")
        return

    counts = Counter()
    same_head_changes: list[str] = []
    head_changed_changes: list[str] = []

    prev_valid: RunRow | None = None
    for row in rows:
        is_valid_sha = row.ymlc_sha256 not in {"MISSING", "NONE", ""}
        if not is_valid_sha and not args.include_missing:
            counts["skipped_missing_sha"] += 1
            continue

        if prev_valid is None:
            prev_valid = row
            counts["baseline_rows"] += 1
            continue

        head_same = row.head_sha == prev_valid.head_sha
        sha_same = row.ymlc_sha256 == prev_valid.ymlc_sha256

        if not sha_same and head_same:
            counts["same_head_sha_changed"] += 1
            same_head_changes.append(
                f"{prev_valid.run_id}->{row.run_id} head={row.head_sha} "
                f"{prev_valid.ymlc_sha256[:12]}..{row.ymlc_sha256[:12]} ({row.source}:{row.line_no})"
            )
        elif not sha_same and not head_same:
            counts["head_changed_sha_changed"] += 1
            head_changed_changes.append(
                f"{prev_valid.run_id}->{row.run_id} head={prev_valid.head_sha}->{row.head_sha} "
                f"{prev_valid.ymlc_sha256[:12]}..{row.ymlc_sha256[:12]} ({row.source}:{row.line_no})"
            )
        elif sha_same and not head_same:
            counts["head_changed_sha_same"] += 1
        else:
            counts["same_head_sha_same"] += 1

        prev_valid = row

    print(f"total_parsed_rows={len(rows)} deduped_duplicates={duplicates}")
    for k in (
        "baseline_rows",
        "same_head_sha_changed",
        "head_changed_sha_changed",
        "head_changed_sha_same",
        "same_head_sha_same",
        "skipped_missing_sha",
    ):
        print(f"{k}={counts[k]}")

    if same_head_changes:
        print("\n[SAME_HEAD_SHA_CHANGED]")
        for item in same_head_changes:
            print(" ", item)

    if head_changed_changes:
        print("\n[HEAD_CHANGED_SHA_CHANGED]")
        for item in head_changed_changes:
            print(" ", item)


if __name__ == "__main__":
    main()

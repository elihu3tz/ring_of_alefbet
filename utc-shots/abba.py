#!/usr/bin/env python3
# Owner, 2026-12-31T00:45:15Z: find_abba_patterns, as he sent it, beside his audit.py. root=$elihu3tz|env=$els|co-authored
# Joined by hand: RunRow and load_rows are imported from audit.py; his last five lines, which came after the return, stand in main(), with the arguments they read.
# One condition added: "prev_idx >= 0 and". A value seen for the first time has prev_idx = -10**9, and collapsed[-10**9] stops with IndexError on the first row.
from __future__ import annotations

import argparse
import os

from audit import RunRow, load_rows
from collections import defaultdict


def find_abba_patterns(rows: list[RunRow], include_missing: bool = False) -> dict[str, list[str]]:
    valid = [
        r for r in rows
        if include_missing or (r.ymlc_sha256 not in {"MISSING", "NONE", ""})
    ]

    strict_abba: list[str] = []
    for i in range(len(valid) - 3):
        r0, r1, r2, r3 = valid[i : i + 4]
        s0, s1, s2, s3 = r0.ymlc_sha256, r1.ymlc_sha256, r2.ymlc_sha256, r3.ymlc_sha256
        if s0 == s3 and s1 == s2 and s0 != s1:
            heads = f"{r0.head_sha}->{r1.head_sha}->{r2.head_sha}->{r3.head_sha}"
            strict_abba.append(
                f"{r0.run_id}..{r3.run_id} sha={s0[:12]}<->{s1[:12]} heads={heads}"
            )

    # גרסה מכווצת: כיווץ כפילויות סמוכות ואז איתור A -> B -> A (כולל ABBA שמתכווץ ל-ABA)
    collapsed: list[RunRow] = []
    for r in valid:
        if not collapsed or collapsed[-1].ymlc_sha256 != r.ymlc_sha256:
            collapsed.append(r)

    collapsed_aba: list[str] = []
    for i in range(len(collapsed) - 2):
        c0, c1, c2 = collapsed[i : i + 3]
        if c0.ymlc_sha256 == c2.ymlc_sha256 and c0.ymlc_sha256 != c1.ymlc_sha256:
            collapsed_aba.append(
                f"{c0.run_id}->{c1.run_id}->{c2.run_id} "
                f"sha={c0.ymlc_sha256[:12]} via {c1.ymlc_sha256[:12]} "
                f"heads={c0.head_sha}->{c1.head_sha}->{c2.head_sha}"
            )

    # חזרות מרוחקות של אותו SHA אחרי לפחות שני ערכים אחרים
    last_seen: dict[str, int] = defaultdict(lambda: -10**9)
    revisits: list[str] = []
    for idx, r in enumerate(collapsed):
        prev_idx = last_seen[r.ymlc_sha256]
        if prev_idx >= 0 and idx - prev_idx >= 3:
            prev_r = collapsed[prev_idx]
            revisits.append(
                f"{prev_r.run_id}->{r.run_id} gap={idx - prev_idx} "
                f"sha={r.ymlc_sha256[:12]} heads={prev_r.head_sha}->{r.head_sha}"
            )
        last_seen[r.ymlc_sha256] = idx

    return {
        "strict_abba": strict_abba,
        "collapsed_aba": collapsed_aba,
        "revisits": revisits,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("patterns", nargs="*", default=[os.environ.get("RUNNER_TEMP", "/tmp") + "/els/runs/runs*.chnk"])
    parser.add_argument("--include-missing", action="store_true")
    args = parser.parse_args()
    rows, _ = load_rows(args.patterns)
    patterns = find_abba_patterns(rows, include_missing=args.include_missing)
    for name, items in patterns.items():
        print(f"{name}_count={len(items)}")
        for item in items:
            print(f"  [{name}] {item}")


if __name__ == "__main__":
    main()

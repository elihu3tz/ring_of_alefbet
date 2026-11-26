"""Finite numerical benchmark of selected zeta zeros; not a proof of RH."""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path

import mpmath as mp

COUNT = 30
DPS = 60
SCALE_DIGITS = 45
BOUND = 100_000  # scaled residual threshold: 1e-40
REFERENCE = "40e56bab026552e089d7afcfeff08d2defb9c005"


def serialize(value):
    return mp.nstr(value, 50)


def sign(value):
    return int(mp.sign(value))


def canonical_digest(rows):
    ordered = sorted(rows, key=lambda row: row["case"])
    payload = json.dumps(ordered, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def run(direction, output):
    mp.mp.dps = DPS
    indices = list(range(1, COUNT + 1))
    if direction == "reverse":
        indices.reverse()
    radius = mp.mpf("0.000001")
    rows = []
    started = time.monotonic()
    for i in indices:
        # zetazero locates known zeros on the critical line; it does not search
        # for all zeros off the line. The sign check is numerical, not interval proof.
        zero = mp.zetazero(i)
        ordinate = zero.imag
        residual = abs(mp.zeta(zero))
        scaled = int(mp.ceil(residual * mp.mpf(10) ** SCALE_DIGITS))
        left = sign(mp.siegelz(ordinate - radius))
        right = sign(mp.siegelz(ordinate + radius))
        passed = scaled < BOUND and left * right == -1
        rows.append({"case": i, "real": serialize(zero.real),
                     "imaginary": serialize(ordinate), "residual": serialize(residual),
                     "scaled_residual_ceiling": scaled, "bound": BOUND,
                     "bracket_radius": str(radius), "sign_left": left, "sign_right": right,
                     "result": "T" if passed else "F"})
    elapsed = time.monotonic() - started
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    summary = {"direction": direction, "total": COUNT,
               "pass": sum(r["result"] == "T" for r in rows),
               "fail": sum(r["result"] == "F" for r in rows),
               "elapsed_seconds": round(elapsed, 6),
               "max_residual": serialize(max(mp.mpf(r["residual"]) for r in rows)),
               "precision_decimal_digits": DPS, "mpmath_version": mp.__version__,
               "canonical_results_sha256": canonical_digest(rows),
               "source_commit": os.getenv("GITHUB_SHA"), "run_id": os.getenv("GITHUB_RUN_ID"),
               "reference_riemann_commit": REFERENCE,
               "scope": "Finite numerical sign-change and residual checks for selected known zeros; no proof of RH, no rigorous interval certificate, no verification of the published Lean proof."}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    lines = ["-- Lean 4 checks only integer assertions extracted from numerical observations.",
             "-- This is not a proof of the Riemann hypothesis."]
    for expected, row in zip(indices, rows):
        lines.extend([f"example : ({row['case']} : Nat) = {expected} := by decide",
                      f"example : ({row['scaled_residual_ceiling']} : Nat) < {BOUND} := by decide",
                      f"example : ({row['sign_left']} : Int) * ({row['sign_right']} : Int) = -1 := by decide"])
    (output / "Certificate.lean").write_text("\n".join(lines) + "\n")
    print(json.dumps(summary, indent=2))
    if summary["fail"]:
        raise SystemExit(1)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("direction", choices=["forward", "reverse"])
    p.add_argument("output", type=Path)
    args = p.parse_args()
    run(args.direction, args.output)

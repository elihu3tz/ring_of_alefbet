"""Create a finite rational-bound certificate from a numerical benchmark.

Lean checks integer inequalities and case order, not the PDE or floating
point evaluations. Units are 10^-12; residuals round upward, tolerances down.
"""
import json
import sys
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

version, direction, source, target = sys.argv[1:]
rows = [json.loads(line, parse_float=Decimal) for line in Path(source).read_text().splitlines() if line]
expected = list(range(1, 31)) if direction == "forward" else list(range(30, 0, -1))
assert len(rows) == len(expected)
assert [r["case"] for r in rows] == expected
scale = Decimal(10**12)
nat = "nat" if version == "3" else "Nat"
proof = "dec_trivial" if version == "3" else "by decide"
lines = ["-- Integer certificate for reported numerical residuals, not a PDE proof."]
for row, expected_case in zip(rows, expected):
    lines.append(f"example : ({row['case']} : {nat}) = {expected_case} := rfl")
    tolerance = row["tolerance"]
    assert tolerance.is_finite() and tolerance > 0
    bound = int((tolerance * scale).to_integral_value(rounding=ROUND_FLOOR))
    for key in ("max_divergence_residual", "max_momentum_residual"):
        number = row[key]
        assert number.is_finite() and number >= 0
        measured = int((number * scale).to_integral_value(rounding=ROUND_CEILING))
        lines.append(f"example : ({measured} : {nat}) < {bound} := {proof}")
Path(target).write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Generated {len(lines)-1} integer assertions for Lean {version}.")

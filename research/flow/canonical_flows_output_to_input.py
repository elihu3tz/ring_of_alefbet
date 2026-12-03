"""Output -> input: rebuild the canonical-flow input from a lane's results.

Usage: canonical_flows_output_to_input.py RESULTS_JSONL ORIGINAL_INPUT_JSON OUT_JSON

The results of canonical_flows_room.py (forward) or canonical_flows_reverse.py
(reverse) carry, per case: case number, family, amplitude, nu, test_time and
tolerance. From those alone this script recovers the input's families (in case
order), parameters (amplitude, nu), test_time and residual_tolerance, and checks
each against the original input. The fields the results do not carry
(sample_grid, finite_difference_step, wave_number, transverse_velocity,
oscillation_frequency, description) are copied from the original input and are
listed as "carried" in the report, not as "recovered".
"""
import json
import sys
from pathlib import Path

results_path, original_path, out_path = map(Path, sys.argv[1:4])
rows = [json.loads(line) for line in results_path.read_text(encoding="utf-8").splitlines() if line.strip()]
original = json.loads(original_path.read_bytes())
assert original["format"] == "canonical-flow-input/v1"

rows.sort(key=lambda r: r["case"])
assert [r["case"] for r in rows] == list(range(1, len(rows) + 1)), "case numbers must be 1..N"

families = []
for r in rows:
    if r["family"] not in families:
        families.append(r["family"])
per_family = len(rows) // len(families)
assert per_family * len(families) == len(rows)
parameters = [{"amplitude": r["amplitude"], "nu": r["nu"]} for r in rows[:per_family]]
for i, r in enumerate(rows):
    assert r["family"] == families[i // per_family], f"case {r['case']}: family out of order"
    p = parameters[i % per_family]
    assert (r["amplitude"], r["nu"]) == (p["amplitude"], p["nu"]), f"case {r['case']}: parameters differ"
test_times = {r["test_time"] for r in rows}
tolerances = {r["tolerance"] for r in rows}
assert len(test_times) == 1 and len(tolerances) == 1

recovered = {
    "families": families,
    "parameters": parameters,
    "test_time": test_times.pop(),
    "residual_tolerance": tolerances.pop(),
}
carried = [k for k in original if k not in recovered and k != "format"]
rebuilt = {"format": original["format"]}
for k in original:
    if k == "format":
        continue
    rebuilt[k] = recovered[k] if k in recovered else original[k]

def same(a, b):
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return float(a) == float(b)
    return a == b

checks = {k: same(recovered[k], original[k]) for k in recovered}
Path(out_path).write_text(json.dumps(rebuilt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
report = {"results": str(results_path), "cases": len(rows), "recovered": checks, "carried": carried,
          "result": "T" if all(checks.values()) else "F"}
print(json.dumps(report, indent=2, ensure_ascii=False))
sys.exit(0 if report["result"] == "T" else 1)

#!/usr/bin/env python3
"""Read-only Ring of MA projection of a K3IDLE SPICE netlist."""
import argparse
import hashlib
import json
from pathlib import Path
import re

PINS = ("input", "verify", "unknown", "idle")
RAILS = {"hi": True, "lo": False}

def project(raw):
    rows = []
    subckt_seen = False
    instances, outputs = set(), set()
    for number, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        code, _, comment = line.partition(";")
        parts = code.split()
        if not parts or parts[0].startswith("*"):
            continue
        if parts[0] == "...":
            raise ValueError(f"line {number}: excerpt marker, not a complete netlist")
        low = [p.lower() for p in parts]
        if low[:2] == [".subckt", "k3idle"]:
            if subckt_seen or tuple(low[2:]) != PINS:
                raise ValueError(f"line {number}: unexpected K3IDLE declaration")
            subckt_seen = True
        if low[0].startswith("x") and "k3idle" in low:
            if len(low) != 6 or low[-1] != "k3idle":
                raise ValueError(f"line {number}: invalid K3IDLE instance")
            instance, a, v, u, out, _ = parts
            if instance.lower() in instances or out.lower() in outputs:
                raise ValueError(f"line {number}: duplicate instance or output")
            instances.add(instance.lower())
            outputs.add(out.lower())
            values = [RAILS.get(x.lower()) for x in (a, v, u)]
            # Describes the posted K3IDLE equation only; no circuit execution.
            modeled = None if any(x is None for x in values) else not (
                values[0] and values[1] and not values[2])
            rows.append({
                "instance": instance, "output": out, "label": comment.strip() or None,
                "line": number, "signals": dict(zip(PINS[:3], (a, v, u))),
                "modeled_idle": "U" if modeled is None else "T" if modeled else "F",
                "observed_idle": "U",
            })
    if not subckt_seen or not rows:
        raise ValueError("missing K3IDLE declaration or instances")
    return {
        "schema": "ring-of-ma/k3idle-projection/1",
        "source_sha256": hashlib.sha256(raw).hexdigest(), "simulation": "NOT_RUN",
        "modeled_rule": "NOT(input AND verify AND NOT(unknown))",
        "wake_dispatched": False, "rows": rows,
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("netlist", type=Path)
    p.add_argument("--expect-slots", type=int, required=True,
                   help="expected count of X instances, not grep matches")
    args = p.parse_args()
    try:
        result = project(args.netlist.read_bytes())
        if args.expect_slots < 1 or len(result["rows"]) != args.expect_slots:
            raise ValueError(f"expected {args.expect_slots} slots, found {len(result['rows'])}")
    except (OSError, ValueError) as e:
        p.exit(2, f"{e}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

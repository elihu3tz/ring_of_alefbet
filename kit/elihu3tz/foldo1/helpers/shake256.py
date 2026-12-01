#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path

def main():
        root = Path(__file__).resolve().parent
        trigger = root / "suffix.xof"
        if not trigger.is_file():
                return
        cfg = json.loads(trigger.read_text())
        n = cfg["output_bytes"]
        if type(n) is not int or not 1 <= n <= 4096:
                raise ValueError("invalid output_bytes")
        rows = {}
        for name in ("meta-repo.cac", "meta-repo.casc"):
                h = hashlib.shake_256()
                with (root / name).open("rb") as f:
                        for chunk in iter(lambda: f.read(65536), b""):
                                h.update(chunk)
                rows[name] = h.hexdigest(n)
        result = {"algorithm": "SHAKE256", "output_bytes": n,
                  "digests": rows}
        (root / "SHAKE256.json").write_text(
                json.dumps(result, indent=8) + "\n")
        print("XOF = PASS")

if __name__ == "__main__":
        main()

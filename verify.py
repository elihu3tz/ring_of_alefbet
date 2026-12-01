import hashlib, json
from pathlib import Path
root = Path(__file__).resolve().parent
for name, expected in json.loads((root / "inventory.json").read_text()).items():
        data = (root / name).read_bytes()
        if hashlib.sha1(data).hexdigest() != expected["sha1"]:
                raise SystemExit("SHA1 mismatch: " + name)
        if hashlib.shake_256(data).hexdigest(32) != expected["shake256"]:
                raise SystemExit("XOF mismatch: " + name)
print("INTEGRITY = PASS")

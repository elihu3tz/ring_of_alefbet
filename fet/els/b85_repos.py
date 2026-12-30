#!/usr/bin/env python3
# CHNK|b85|repo names from fet/els/fet.mos|repos=NOT(read)|requests=0
import base64
import json
import sys
import tomllib
from pathlib import Path

names = tomllib.loads(Path(__file__).with_name("fet.mos").read_text(encoding="utf-8"))["repo"]["names"]
raw = json.dumps(names, separators=(",", ":")).encode("utf-8")
encoded = base64.b85encode(raw).decode("ascii")
Path("bundle.b85").write_text(encoded + "\n", encoding="ascii")
same = base64.b85decode(Path("bundle.b85").read_text(encoding="ascii").strip()) == raw
print(f"CHNK|b85|repo={len(names)}|repos=NOT(read)|roundtrip={'==' if same else '!='}|{encoded}")
sys.exit(0 if same else 1)

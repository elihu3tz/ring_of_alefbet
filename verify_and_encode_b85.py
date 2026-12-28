#!/usr/bin/env python3
"""
verify_and_encode_b85.py
Verifies TOML, TTL, MMD, and x86-64 assembly compilation, then encodes all
artifacts into a single Base85 bundle with strict exit status ($?).
"""
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

FILES = ("mmd.toml", "mmd.ttl", "mmd.mmd", "gate_x86.asm")
BUNDLE_OUT = Path("bundle.b85")


def run_cmd(cmd: list[str]) -> bool:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAIL: {' '.join(cmd)} (exit={res.returncode})")
        if res.stderr.strip():
            print(res.stderr.strip())
        return False
    return True


def verify_all() -> int:
    # 1. TOML
    try:
        tomllib.load(Path("mmd.toml").open("rb"))
        print("OK: mmd.toml")
    except Exception as exc:
        print(f"FAIL: mmd.toml -> {exc}")
        return 1

    # 2. TTL (optional rdflib check if installed)
    try:
        import rdflib  # type: ignore

        g = rdflib.Graph()
        g.parse("mmd.ttl", format="turtle")
        print(f"OK: mmd.ttl ({len(g)} triples)")
    except ImportError:
        print("SKIP: rdflib not installed (syntax check skipped for mmd.ttl)")
    except Exception as exc:
        print(f"FAIL: mmd.ttl -> {exc}")
        return 2

    # 3. MMD (optional mermaid-cli check if installed)
    if shutil.which("mmdc"):
        if not run_cmd(["mmdc", "-i", "mmd.mmd", "-o", "/tmp/mmd.svg"]):
            return 3
        print("OK: mmd.mmd")
    else:
        print("SKIP: mmdc not installed (render check skipped for mmd.mmd)")

    # 4. x86-64 NASM
    if shutil.which("nasm") and shutil.which("ld"):
        if not run_cmd(["nasm", "-f", "elf64", "gate_x86.asm", "-o", "/tmp/gate_x86.o"]):
            return 4
        if not run_cmd(["ld", "/tmp/gate_x86.o", "-o", "/tmp/gate_x86"]):
            return 5
        if not run_cmd(["/tmp/gate_x86"]):
            return 6
        print("OK: gate_x86.asm (exit=0)")
    else:
        print("SKIP: nasm/ld not installed (assemble check skipped for gate_x86.asm)")

    return 0


def encode_bundle_b85() -> None:
    payload = {name: Path(name).read_text(encoding="utf-8") for name in FILES}
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    encoded = base64.b85encode(raw).decode("ascii")
    BUNDLE_OUT.write_text(encoded + "\n", encoding="ascii")
    # Round-trip assert
    assert base64.b85decode(encoded.encode("ascii")) == raw
    print(f"OK: wrote {BUNDLE_OUT} ({len(encoded)} b85 chars, roundtrip=T)")


def main() -> int:
    missing = [f for f in FILES if not Path(f).is_file()]
    if missing:
        print(f"FAIL: missing files: {', '.join(missing)}")
        return 10

    status = verify_all()
    if status != 0:
        return status

    encode_bundle_b85()
    return 0


if __name__ == "__main__":
    exit_code = main()
    print(f"STATUS={exit_code}")
    sys.exit(exit_code)
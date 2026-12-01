#!/usr/bin/env python3
"""Read-only Commit/Blob/Note XOR-NOT-NAND gate for a local bare Git repository."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

HEX = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")

def gate(c, b, n):
    if any(v not in ("0", "1", "U") for v in (c, b, n)):
        raise ValueError("Expected 0, 1, or U")
    xor = "U" if "U" in (c, b) else str(int(c != b))
    nx = {"0": "1", "1": "0", "U": "U"}[xor]
    inputs = (c, b, n, nx)
    nand = "1" if "0" in inputs else ("0" if all(v == "1" for v in inputs) else "U")
    not_bit = {"0": "1", "1": "0", "U": "U"}
    inverse_bits = "".join(not_bit[v] for v in (c, b, n))
    inverse_inputs = (*inverse_bits, nx)
    inverse_nand = "1" if "0" in inverse_inputs else ("0" if all(v == "1" for v in inverse_inputs) else "U")
    bits = c+b+n
    hot = None if "U" in bits else bits.count("1")
    forward_closed = nand == "0"
    inverse_closed = inverse_nand == "0"
    return {"bits": bits, "inverse_bits": inverse_bits,
            "HOT": hot, "inverse_HOT": None if hot is None else 3-hot,
            "XOR": xor, "NOT_XOR": nx, "NAND": nand,
            "inverse_NOT": not_bit[nand], "inverse_NAND": inverse_nand,
            "forward_closed": forward_closed, "inverse_closed": inverse_closed,
            "state": "FIX" if forward_closed else ("fix" if inverse_closed else "Open"),
            "closed": forward_closed or inverse_closed,
            "feedback": "Reference" if forward_closed or inverse_closed else "Recheck",
            "unresolved": "U" in inputs}

def inspect(repo, commit, blob):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    def git(*args, data=None):
        try:
            return subprocess.run(["git", "--git-dir="+repo, *args], input=data,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  env=env, check=False, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None

    bare = git("rev-parse", "--is-bare-repository")
    if bare is None or bare.returncode or bare.stdout.strip() != b"true":
        raise ValueError("A readable bare Git repository is required")

    def kind(oid):
        p = git("cat-file", "--batch-check=%(objectname) %(objecttype)", data=(oid+"\n").encode())
        if p is None or p.returncode:
            return None
        fields = p.stdout.decode("ascii", errors="replace").split()
        return fields[1] if len(fields) == 2 and fields[0] == oid else None

    k = kind(commit)
    c = "1" if k == "commit" else ("0" if k is not None else "U")
    bk = kind(blob)
    b = "1" if bk == "blob" else ("0" if bk is not None else "U")
    paths = []
    membership = "U"
    if c == "0":
        membership = "0"
    elif c == "1":
        p = git("ls-tree", "-r", "-z", commit)
        if p is not None and p.returncode == 0:
            for entry in p.stdout.split(b"\0"):
                if not entry:
                    continue
                meta, path = entry.split(b"\t", 1)
                if meta.split()[1:] == [b"blob", blob.encode()]:
                    paths.append(os.fsdecode(path))
            membership = "1" if paths else "0"

    # Pack index membership is informational, not a condition of closure.
    # Loose blobs are valid Git objects too.
    packed = []
    pack_unknown = False
    try:
        pack_dir = Path(repo) / "objects" / "pack"
        for idx in pack_dir.glob("*.idx"):
            try:
                res = git("show-index", data=idx.read_bytes())
                if res is None or res.returncode:
                    pack_unknown = True
                    continue
                if any(len(line.split()) >= 2 and line.split()[1] == blob.encode()
                       for line in res.stdout.splitlines()):
                    if idx.with_suffix(".pack").is_file():
                        packed.append(idx.with_suffix(".pack").name)
                    else:
                        pack_unknown = True
            except OSError:
                pack_unknown = True
    except OSError:
        pack_unknown = True
    pack_status = "1" if packed else ("U" if pack_unknown else "0")

    notes = []
    bad_notes = False
    refs = git("for-each-ref", "--format=%(refname)", "refs/notes/")
    if refs is None or refs.returncode:
        n = "U"
    else:
        for ref in refs.stdout.decode("utf-8", errors="surrogateescape").splitlines():
            t = git("ls-tree", "-r", "-z", ref)
            if t is None or t.returncode:
                bad_notes = True
                continue
            for entry in t.stdout.split(b"\0"):
                if not entry:
                    continue
                meta, path = entry.split(b"\t", 1)
                if path.replace(b"/", b"") != commit.encode():
                    continue
                note_oid = meta.split()[-1].decode("ascii")
                raw = git("cat-file", "blob", note_oid)
                if raw is None or raw.returncode:
                    bad_notes = True
                    continue
                if note_oid == blob or re.search(rb"(?<![0-9a-f])"+blob.encode()+rb"(?![0-9a-f])", raw.stdout, re.I):
                    notes.append({"ref": ref, "note_blob": note_oid})
        n = "1" if notes else ("U" if bad_notes else "0")
    # A syntactically matching note is not a valid link if either endpoint
    # is absent; missing evidence remains unknown rather than affirmative.
    if n == "1":
        n = "0" if "0" in (c, b) else ("U" if "U" in (c, b) else "1")
    return {"commit": commit, "blob": blob, "C": c, "B": b, "N": n,
            "commit_tree_membership": membership, "blob_paths": paths,
            "pack_index_membership": pack_status, "packs": packed,
            "matching_notes": notes, **gate(c, b, n),
            "scope": "Local object and notes snapshot only; no proof or workflow execution"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bare_repo")
    p.add_argument("commit")
    p.add_argument("blob")
    args = p.parse_args()
    if not HEX.fullmatch(args.commit) or not HEX.fullmatch(args.blob):
        p.error("Use full lowercase Git object IDs")
    try:
        result = inspect(args.bare_repo, args.commit, args.blob)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result, sort_keys=True, ensure_ascii=True))

if __name__ == "__main__":
    main()

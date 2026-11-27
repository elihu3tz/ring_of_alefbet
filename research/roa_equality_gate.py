#!/usr/bin/env python3
"""Read-only Commit/Blob/Note equality gate for a local bare Git repository."""
import argparse
import json
import os
import re
import subprocess

HEX = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")

def gate(c, b, n):
    bits = "".join((c, b, n))
    return {"bits": bits, "state": {"111": "FIX", "000": "fix"}.get(bits, "Open"),
            "closed": bits in ("111", "000")}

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
    paths = []
    if c == "0":
        b = "0"
    elif c == "U":
        b = "U"
    else:
        p = git("ls-tree", "-r", "-z", commit)
        b = "U"
        if p is not None and p.returncode == 0:
            for entry in p.stdout.split(b"\0"):
                if not entry:
                    continue
                meta, path = entry.split(b"\t", 1)
                if meta.split()[1:] == [b"blob", blob.encode()]:
                    paths.append(os.fsdecode(path))
            b = "1" if paths else "0"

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
    return {"commit": commit, "blob": blob, "C": c, "B": b, "N": n,
            "blob_paths": paths, "matching_notes": notes, **gate(c, b, n),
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

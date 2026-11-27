#!/usr/bin/env python3
"""Verify or deliberately create a local, append-only Git-note evidence link."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

SCHEMA = "roa-fix/v1"
NOTE_REF = "refs/notes/roa-fix"

class Unknown(RuntimeError):
    pass

def git(repo, *args, data=None, check=True):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    p = subprocess.run(["git", "--git-dir", str(repo), *args], input=data,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    if check and p.returncode:
        raise Unknown(f"Git {args[0]} failed (exit {p.returncode})")
    return p

def oid_type(repo, oid):
    result = git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype)",
                 data=(oid + "\n").encode()).stdout.decode("ascii").strip()
    if result == oid + " missing":
        return None
    parts = result.split()
    if len(parts) != 2 or parts[0] != oid:
        raise Unknown("Unexpected object lookup")
    return parts[1]

def checked_path(path):
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts or str(p) != path or not p.parts or "\x00" in path:
        raise ValueError("Use a normalized relative Git path")
    return path

def commit_blob(repo, commit, path):
    raw = git(repo, "ls-tree", "-z", commit, "--", ":(literal)" + path).stdout
    entries = [x for x in raw.split(b"\0") if x]
    if not entries:
        return None
    if len(entries) != 1:
        raise Unknown("Ambiguous tree path")
    meta, name = entries[0].split(b"\t", 1)
    mode, kind, oid = meta.decode("ascii").split()
    return oid if kind == "blob" and mode in ("100644", "100755") and name.decode("utf-8") == path else None

def note_oid(repo, commit):
    # A missing notes ref or missing exact note is a verified absent link.
    result = git(repo, "show-ref", "--verify", "--quiet", NOTE_REF, check=False)
    if result.returncode == 1:
        return None
    if result.returncode:
        raise Unknown("Cannot resolve notes ref")
    rows = git(repo, "notes", "--ref=" + NOTE_REF, "list").stdout.decode("ascii").splitlines()
    matches = [row.split()[0] for row in rows if len(row.split()) == 2 and row.split()[1] == commit]
    if len(matches) > 1:
        raise Unknown("Ambiguous Git note")
    return matches[0] if matches else None

def record(repo, commit, path, blob):
    return {"schema": SCHEMA, "commit": commit, "path": path, "blob": blob,
            "sha256": hashlib.sha256(git(repo, "cat-file", "blob", blob).stdout).hexdigest()}

def pack_membership(repo, blob):
    packdir = repo / "objects" / "pack"
    if not packdir.exists():
        return "F", []
    found = []
    unreadable = False
    for idx in sorted(packdir.glob("*.idx")):
        # Verify the entire pack/index before treating a matching OID as evidence.
        proc = git(repo, "verify-pack", "-v", str(idx), check=False)
        if proc.returncode:
            unreadable = True
            continue
        if any(line.split(b" ", 1)[0] == blob.encode("ascii")
               for line in proc.stdout.splitlines()):
            found.append(idx.with_suffix(".pack").name)
    if found:
        return "T", found
    return ("U" if unreadable else "F"), []

def and3(values):
    return "F" if "F" in values else "T" if all(v == "T" for v in values) else "U"

def inspect(repo, commit, path, expected_blob=None):
    out = {"schema": SCHEMA, "commit": commit, "path": path, "note_ref": NOTE_REF,
           "commit_exists": "U", "blob_exists": "U", "note_link_valid": "U",
           "pack_verified": "U", "link_valid": "U", "reasons": []}
    try:
        kind = oid_type(repo, commit)
        out["commit_exists"] = "T" if kind == "commit" else "F"
        if kind != "commit":
            out["reasons"].append("Commit object missing or not a commit")
        else:
            actual = commit_blob(repo, commit, path)
            blob = expected_blob or actual
            out["tree_blob"] = actual
            out["blob"] = blob
            if blob is None:
                out["blob_exists"] = "F"
                out["note_link_valid"] = "F"
                out["reasons"].append("No regular blob at the specified commit path")
            else:
                out["blob_exists"] = "T" if oid_type(repo, blob) == "blob" else "F"
                if out["blob_exists"] == "T":
                    out["pack_verified"], out["packs"] = pack_membership(repo, blob)
                if actual != blob or out["blob_exists"] != "T":
                    out["note_link_valid"] = "F"
                    out["reasons"].append("Expected blob does not match the commit tree or is absent")
                else:
                    n = note_oid(repo, commit)
                    out["note_blob"] = n
                    if n is None:
                        out["note_link_valid"] = "F"
                        out["reasons"].append("No note in the dedicated evidence ref")
                    elif oid_type(repo, n) != "blob":
                        out["note_link_valid"] = "F"
                    else:
                        try:
                            note = json.loads(git(repo, "cat-file", "blob", n).stdout)
                            out["note_link_valid"] = "T" if note == record(repo, commit, path, blob) else "F"
                        except (ValueError, UnicodeError):
                            out["note_link_valid"] = "F"
                        if out["note_link_valid"] == "F":
                            out["reasons"].append("Note does not bind exact commit, path, blob and SHA-256")
                if out["pack_verified"] != "T":
                    out["reasons"].append("No independently verified local pack containing the blob")
    except (Unknown, OSError, UnicodeError, ValueError) as e:
        out["reasons"].append(str(e))
    out["link_valid"] = and3([out["note_link_valid"], out["pack_verified"]])
    out["AND"] = and3([out["commit_exists"], out["blob_exists"], out["link_valid"]])
    out["state"] = "FIX · Closed" if out["AND"] == "T" else "fix · Open"
    out["next"] = "Reference" if out["AND"] == "T" else "Recheck"
    return out

def link_local(repo, commit, path, expected_blob=None):
    # Explicit local operation. Never overwrites notes, deletes objects, updates a
    # branch, executes hooks/workflows, or contacts a remote.
    if oid_type(repo, commit) != "commit":
        raise Unknown("Commit unavailable")
    blob = commit_blob(repo, commit, path)
    if blob is None or oid_type(repo, blob) != "blob" or (expected_blob and blob != expected_blob):
        raise Unknown("Expected regular blob unavailable at commit path")
    wanted = record(repo, commit, path, blob)
    n = note_oid(repo, commit)
    if n:
        try:
            existing = json.loads(git(repo, "cat-file", "blob", n).stdout)
        except (ValueError, UnicodeError) as e:
            raise Unknown("Existing note is not a matching receipt") from e
        if existing != wanted:
            raise Unknown("Existing note differs; not overwritten")
    else:
        git(repo, "notes", "--ref=" + NOTE_REF, "add", "-F", "-", commit,
            data=json.dumps(wanted, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    # Add a pack for this exact blob if needed; keep all existing loose objects.
    state, _ = pack_membership(repo, blob)
    if state != "T":
        if state == "U":
            raise Unknown("A pack could not be verified; inspect before writing")
        prefix = repo / "objects" / "pack" / "pack"
        prefix.parent.mkdir(parents=True, exist_ok=True)
        git(repo, "pack-objects", str(prefix), data=(blob + "\n").encode())
    return inspect(repo, commit, path, expected_blob)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=["verify", "link-local"])
    p.add_argument("--bare", type=Path, required=True)
    p.add_argument("--commit", required=True, help="Full immutable commit OID")
    p.add_argument("--path", required=True, help="Exact receipt path in the commit")
    p.add_argument("--blob", help="Optional independently pinned full blob OID")
    args = p.parse_args()
    repo = args.bare.resolve()
    try:
        if git(repo, "rev-parse", "--is-bare-repository").stdout.strip() != b"true":
            raise Unknown("Expected a bare repository")
        fmt = git(repo, "rev-parse", "--show-object-format").stdout.decode().strip()
        width = {"sha1":40,"sha256":64}[fmt]
        for oid in [args.commit] + ([args.blob] if args.blob else []):
            if not re.fullmatch("[0-9a-f]{%d}" % width, oid):
                raise ValueError("Expected full lowercase object ID")
        path = checked_path(args.path)
        result = (inspect if args.operation == "verify" else link_local)(repo, args.commit, path, args.blob)
    except (Unknown, OSError, UnicodeError, ValueError, KeyError) as e:
        result = {"schema":SCHEMA, "state":"fix · Open", "AND":"U", "next":"Recheck", "reasons":[str(e)]}
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    return {"T":0, "F":1, "U":2}[result["AND"]]

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Git HTTP STATUS / SCH-K3 / audit-only commit wiring."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REF = "refs/heads/sch-k3/http-axis"


def enc(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def register(http):
    if http is None:
        return None
    if type(http) is not int or not 100 <= http <= 599:
        raise ValueError("invalid HTTP status")
    v = http & 255
    nt = v ^ 255
    xr = v ^ nt
    an = v & nt
    status = ((http > 255) << 15) | v
    return dict(ident=f"{http:03X}", overflow=int(http > 255),
                u8=f"{v:02X}", status=f"{status:04X}",
                binary=f"{status:016b}", not_u8=f"{nt:02X}",
                inv=f"{(-v) & 255:02X}", xor=f"{xr:02X}",
                and_u8=f"{an:02X}", nand=f"{255 ^ an:02X}",
                nand_xor_self=f"{255 ^ (xr & xr):02X}")


def git(repo, *args, data=None):
    return subprocess.run(["git", "-C", str(repo), *args],
                          input=data, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=True).stdout


def obj(repo, *args, data=None):
    return git(repo, *args, data=data).decode().strip()


def entries(path):
    rows = [json.loads(l) for l in Path(path).read_text().splitlines()]
    rows = [r for r in rows if "x" in r]
    rows.append(dict(type="runtime_receipt", x=24, inode=None,
                     ref="els/gpdot-acku", sha="329c2e4868d5084f"
                     "22fa54ac69c9ea6693a3f196",
                     run_id=50196392494, job_id=154806394142,
                     gates=960, k3=5184, exit_decoder=256,
                     host_exit_zero=5, observed="T",
                     source="existing GitHub Actions job logs"))
    assert [r["x"] for r in rows] == list(range(1, 25))
    return rows


def make_event(row, prev):
    http = row.get("status")
    if type(http) is not int:
        http = None
    # No numeric HTTP code invented for read or job success.
    e = dict(x=row["x"], source=row, http=http, register=register(http),
             http_ok="F" if http in (403, 404) else "U",
             auth="U", activation="F", idle="T",
             previous_sha256=prev, dispatch="F")
    e["sha256"] = digest(enc(e))
    return e


def set_file(repo, name, contents):
    blob = obj(repo, "hash-object", "-w", "--stdin", data=contents)
    git(repo, "update-index", "--add", "--cacheinfo",
        "100644", blob, name)


def build(repo, path):
    repo = Path(repo).resolve()
    repo.mkdir()
    git(repo, "init", "--bare", "--quiet")
    git(repo, "config", "user.name", "SCH-K3 audit")
    git(repo, "config", "user.email", "audit@invalid")
    git(repo, "read-tree", "--empty")
    set_file(repo, "wire.py", Path(__file__).read_bytes())
    set_file(repo, "source.inodes", Path(path).read_bytes())
    prefix, prev, parent = b"", "0" * 64, ""
    for row in entries(path):
        e = make_event(row, prev)
        prefix += enc(e) + b"\n"
        set_file(repo, "events.jsonl", prefix)
        tree = obj(repo, "write-tree")
        args = ["commit-tree", tree]
        if parent:
            args += ["-p", parent]
        status = e["register"]["status"] if e["register"] else "U"
        message = f"CHNK|X={e['x']:02d}|STATUS={status}|AUTH=U|IDLE=T"
        parent = obj(repo, *args, "-m", message)
        prev = e["sha256"]
    git(repo, "update-ref", REF, parent, "0" * len(parent))
    git(repo, "symbolic-ref", "HEAD", REF)
    verify(repo, path)


def verify(repo, path):
    rows = entries(path)
    commits = obj(repo, "rev-list", "--reverse", REF).splitlines()
    assert len(commits) == len(rows)
    prefix, prev, parent = b"", "0" * 64, ""
    for c, row in zip(commits, rows):
        assert obj(repo, "show", "-s", "--format=%P", c) == parent
        e = make_event(row, prev)
        prefix += enc(e) + b"\n"
        assert git(repo, "show", c + ":events.jsonl") == prefix
        assert e["activation"] == "F"
        prev, parent = e["sha256"], c
    r = register(404)
    assert (r["status"], r["not_u8"], r["inv"], r["xor"],
            r["and_u8"], r["nand"], r["nand_xor_self"]) == (
                "8094", "6B", "6C", "FF", "00", "FF", "00")
    assert register(403)["status"] == "8093"
    print("COMMITS=24; PREFIX=24/24; SHA256_CHAIN=24/24")
    print("STATUS_403=8093; STATUS_404=8094; DISPATCH=F")
    print("TIP=" + parent)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("build", "verify"):
        raise SystemExit("usage: wire.py build|verify REPO source.inodes")
    (build if sys.argv[1] == "build" else verify)(*sys.argv[2:])

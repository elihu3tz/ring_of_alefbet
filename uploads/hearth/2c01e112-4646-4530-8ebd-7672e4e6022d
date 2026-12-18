"""Export Git commit communications from a bundle as JSON Lines.
No checkout, push, merge, rebase, bundle verify, or source repository writes.
"""
import argparse
import base64
import json
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path


def git(repo, *args, data=None, allow_failure=False):
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=False,
    )
    if proc.returncode:
        if allow_failure:
            return None
        raise RuntimeError(proc.stderr.decode("utf-8", "replace").strip())
    return proc.stdout


def export(bundle, out):
    with tempfile.TemporaryDirectory(prefix="commit-transport-") as tmp:
        repo = Path(tmp)
        git(repo, "init", "--bare", "--object-format=sha1", ".")
        refs = git(repo, "bundle", "list-heads", str(bundle)).splitlines()
        # Import object bytes only into the disposable repository.
        git(repo, "bundle", "unbundle", str(bundle))
        refs_by_commit = defaultdict(list)
        for ref_line in refs:
            oid_b, ref_b = ref_line.split(b" ", 1)
            oid = oid_b.decode("ascii")
            ref = ref_b.decode("utf-8", "surrogateescape")
            # Resolve tags to commits, skipping non-commit refs.
            peeled = git(repo, "rev-parse", "--verify", f"{oid}^{{commit}}",
                         allow_failure=True)
            if peeled is None:
                continue
            target = peeled.decode("ascii").strip()
            refs_by_commit[target].append({"ref": ref, "object": oid})

        if not refs_by_commit:
            return

        tips = ("\n".join(refs_by_commit) + "\n").encode("ascii")
        history = git(repo, "rev-list", "--topo-order", "--reverse",
                      "--stdin", data=tips)
        for oid in history.decode("ascii").splitlines():
            raw = git(repo, "cat-file", "commit", oid)
            headers, _, message = raw.partition(b"\n\n")
            fields = defaultdict(list)
            for line in headers.splitlines():
                if line.startswith(b" "):
                    continue
                key, _, value = line.partition(b" ")
                fields[key].append(value)

            encoding = fields.get(b"encoding", [b"utf-8"])[0].decode(
                "ascii", "replace")
            try:
                text = message.decode(encoding, "replace")
            except LookupError:
                text = message.decode("utf-8", "replace")

            parents = [p.decode("ascii") for p in fields[b"parent"]]
            row = {
                "protocol": "CHNK.commit.v1",
                "type": "commit",
                "sha1": oid,
                "tree": fields[b"tree"][0].decode("ascii"),
                "parents": parents,
                "refs": refs_by_commit.get(oid, []),
                "author": fields[b"author"][0].decode("utf-8", "replace"),
                "committer": fields[b"committer"][0].decode("utf-8", "replace"),
                "message": text,
                "message_b64": base64.b64encode(message).decode("ascii"),
            }
            out.write(json.dumps(row, ensure_ascii=True) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    bundle = args.bundle.resolve()
    # Exclusive creation avoids overwriting any existing export.
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        export(bundle, out)


if __name__ == "__main__":
    main()

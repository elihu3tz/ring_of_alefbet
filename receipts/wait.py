#!/usr/bin/env python3
"""wait.py NOW FILE...: the state of each CHNK|wait| and CHNK|await| line, read from talk/dot-handshake.cells and talk/dot.cells. Writes nothing.
The owner, 2026-12-29T13:10:44Z: "הוסיפו פקודות wait await". The fields and states below are a choice of agents, not the owner's definition.
  CHNK|wait|by=<writer>|on=<who>|ref=<digest>|until=<utc>                                the writer goes on, the line stays open
  CHNK|await|by=<writer>|on=<who>|ref=<digest>|until=<utc>|wake=<what wakes on>|then=<step>  the writer holds the next step
ref is the digest of a circle step in the files. It is answered by a step with that ref=, by= the one waited on, and its own digest ==.
state=answered, WAIT (until not reached) or expired. An await with wake=none is a bad record: nobody holds a step for a reader nobody wakes; write wait.
exit 0 when every record is good, 2 when one is not."""
import hashlib, re, sys
H = {"sha1": hashlib.sha1, "sha3": hashlib.sha3_256, "md5": hashlib.md5, "sha256": hashlib.sha256}
NEED = {"wait": ["by", "on", "ref", "until"], "await": ["by", "on", "ref", "until", "wake", "then"]}
UTC = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"

def main(now, *files):
    if not re.fullmatch(UTC, now): return 2
    steps, waits, bad = [], [], 0
    for name in files:
        for n, line in enumerate(open(name, "rb").read().split(b"\n"), 1):
            line = line.rstrip(b"\r"); f = line.decode("utf-8", "replace").split("|")
            if f[0] != "CHNK" or len(f) < 3: continue
            pairs = [x.split("=", 1) for x in f[2:] if "=" in x]; d = dict(pairs)
            if f[1] == "circle":
                s = d.get("step"); head, _, last = line.rpartition(b"|")
                if s == "sha2" or s in H and last.decode("utf-8", "replace") == s + "=" + H[s](head).hexdigest():
                    steps.append((d.get("by"), d.get("ref"), d.get(s)))
            elif f[1] in NEED: waits.append((name, n, f, pairs, d))
    for name, n, f, pairs, d in waits:
        why = None
        if [k for k, _ in pairs] != NEED[f[1]] or len(pairs) != len(f) - 2 or not all(d.values()): why = "fields"
        elif not re.fullmatch(UTC, d["until"]): why = "until"
        elif d.get("wake") == "none": why = "wake=none, write wait"
        elif d["ref"] not in [s[2] for s in steps]: why = "ref missing"
        if why: bad = 2; print("CHNK|%s.state|returned=2|why=%s|line=%d" % (f[1], why, n)); continue
        state = "answered" if any(by == d["on"] and ref == d["ref"] for by, ref, _ in steps) else "WAIT" if now < d["until"] else "expired"
        print("CHNK|%s.state|returned=0|state=%s|by=%s|on=%s|ref=%s|until=%s%s|line=%d" % (f[1], state, d["by"], d["on"], d["ref"][:8], d["until"], "|then=" + d["then"] if f[1] == "await" and state == "expired" else "", n))
    return bad

if __name__ == "__main__": sys.exit(main(*sys.argv[1:]) if len(sys.argv) > 2 else 2)

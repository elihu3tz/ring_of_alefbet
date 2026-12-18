# SPDX-License-Identifier: Apache-2.0
"""Run one step and append it to logs/EXECUTION.log (append only).

  python3 meta/logstep.py --in A --in B --out C -- <command ...>

Line per step: UTC time, exact command, inputs with sha256, exit code, outputs with
sha256, then a CHECK line: src/root anchor before and after, files written outside
the repository during the step, and the READING lines the step printed (choices the
sources leave open). Runs with the repository as working directory.
"""
import hashlib, os, subprocess, sys, time, datetime, shlex

GRAM = os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = os.path.join(GRAM, "logs", "EXECUTION.log")
WATCH = ["/home/user", "/tmp", "/mnt/attach/project-files"]
# /tmp/claude-0 holds the tool harness's own output files, not files a step writes
HARNESS = "/tmp/claude-0"

def h(p):
    p = os.path.join(GRAM, p)
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.isfile(p) else "MISSING"

def anchor():
    return ",".join(f"{d}/HEAD.git={h(d + '/HEAD.git')[:16]}" for d in ("src", "root"))

def outside_since(t0):
    hits = []
    for top in WATCH:
        for dp, dns, fns in os.walk(top):
            if dp.startswith(GRAM) or dp.startswith(HARNESS) or "/.task-notes" in dp or "/.cache" in dp:
                dns[:] = []; continue
            for fn in fns:
                p = os.path.join(dp, fn)
                try:
                    if os.lstat(p).st_mtime >= t0: hits.append(p)
                except OSError: pass
    return hits

def main():
    a = sys.argv[1:]; ins, outs = [], []
    while a and a[0] != "--":
        k, v = a[0], a[1]; a = a[2:]
        (ins if k == "--in" else outs).append(v)
    cmd = a[1:]
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    n = sum(1 for l in open(LOG) if l.startswith("STEP")) + 1 if os.path.exists(LOG) else 1
    before = anchor(); t0 = time.time() - 1
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    inh = " ".join(f"{p}={h(p)}" for p in ins) or "-"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(cmd, cwd=GRAM, capture_output=True, env=env)
    sys.stdout.buffer.write(r.stdout); sys.stderr.buffer.write(r.stderr)
    outh = " ".join(f"{p}={h(p)}" for p in outs) or "-"
    after = anchor(); ext = outside_since(t0)
    readings = [l.split("\t", 1)[1] for l in r.stdout.decode("utf-8", "replace").splitlines() if l.startswith("READING\t")]
    diffs = sum(1 for l in r.stdout.decode("utf-8", "replace").splitlines() if l.endswith("\tDIFF"))
    stdout_sha = hashlib.sha256(r.stdout).hexdigest()
    with open(LOG, "a") as f:
        f.write(f"STEP {n}\t{ts}\t$ {shlex.join(cmd)}\n")
        f.write(f"  in\t{inh}\n  rc\t{r.returncode}\n  out\t{outh}\n  stdout\tsha256={stdout_sha} lines={len(r.stdout.splitlines())}\n")
        f.write(f"  CHECK\tanchor {'UNCHANGED' if before == after else 'CHANGED'} ({after})"
                f"\toutside_writes={len(ext)}{(' ' + ','.join(ext[:5])) if ext else ''}"
                f"\tdiffs={diffs}\treadings={len(readings)}\n")
        for rr in readings: f.write(f"  READING\t{rr}\n")
        if before != after or ext or r.returncode != 0 or diffs:
            f.write(f"  VIOLATION_OR_DEVIATION\t"
                    f"{'anchor changed; ' if before != after else ''}{'writes outside repository; ' if ext else ''}"
                    f"{'non-zero exit; ' if r.returncode else ''}{f'{diffs} fields differ; ' if diffs else ''}\n")
    sys.exit(r.returncode)

if __name__ == "__main__":
    main()

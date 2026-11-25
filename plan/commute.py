"""plan/commute.py — .gitignore and .githistory as two complementary fields, and whether they commute.

I  = the ignore field : every path the rules of .gitignore would leave out.
H  = the history field: every path git holds (tracked), i.e. that has history.
Complementary: no path is in both. A path in both is where the order matters:
  ignore, then add  -> the path is never taken (it was dag/chnkstream.log until it was forced in);
  add, then ignore  -> the path stays. The two orders differ, so there [I,H] != 0.
[I,H] = I ∩ H. The fields commute when it is empty.

The two files also answer each other, line for line:
  every "# not(ignore) <pattern>" / "# not(delete)" line of .gitignore has a line in .githistory
      # commute gitignore=<pattern>|...
  and every such .githistory line names a not() line that is in .gitignore.
Mode. For a path x let I(x), H(x) be 1 or 0. One exchange of the two fields is a NOT: H(x) = NOT I(x).
  mode pi  = every path has I(x) != H(x): the fields are each other's complement; one exchange flips, two return.
  mode 2pi = some path has I(x) == H(x): there the exchange changes nothing (both 1: in both fields; both 0: in neither),
             and a check that only goes there and back (gitignore -> githistory -> gitignore) cannot see it.
The round trip is 2pi by construction and shows only that no line is lost; the mode is read from ONE hop, per path.

Verdicts, K3: T = holds, F = measured and broken, U = could not be read. Reads only; changes nothing.
Usage: python3 plan/commute.py        (from the repository root)
"""
import re
import subprocess
import sys


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.splitlines()


def not_lines(path=".gitignore"):
    out = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^# not\((ignore|delete)\)\s*(.*?)\s*(?:--|$)", line)
        if m:
            out.append(m.group(2) if m.group(1) == "ignore" else "not(delete)")
    return out


def commute_lines(path=".githistory"):
    out = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^# commute gitignore=(.*?)\|", line)
        if m:
            out.append(m.group(1))
    return out


def main():
    try:
        both = git("ls-files", "-ci", "--exclude-standard")
        tracked = git("ls-files")
    except Exception as e:  # not a repository, git missing
        print("CHNK|nasm|commute|read|U|%s" % e)
        return 2
    print("CHNK|nasm|commute|H|%d paths with history" % len(tracked))
    print("CHNK|nasm|commute|[I,H]|%s|%d path(s) in both fields%s"
          % ("T" if not both else "F", len(both), (": " + ", ".join(both)) if both else ""))
    g, h = not_lines(), commute_lines()
    miss_h = [p for p in g if p not in h]
    miss_g = [p for p in h if p not in g]
    print("CHNK|nasm|commute|gitignore→githistory|%s|%d not() lines, %d without a history line%s"
          % ("T" if not miss_h else "F", len(g), len(miss_h), (": " + ", ".join(miss_h)) if miss_h else ""))
    print("CHNK|nasm|commute|githistory→gitignore|%s|%d commute lines, %d naming no not() line%s"
          % ("T" if not miss_g else "F", len(h), len(miss_g), (": " + ", ".join(miss_g)) if miss_g else ""))
    # ---- mode: one hop, per path
    try:
        neither = git("ls-files", "-o", "--exclude-standard")          # on disk, not ignored, no history: I=0 H=0
        ign_disk = git("ls-files", "-o", "-i", "--exclude-standard")   # on disk and ignored:              I=1 H=0
    except Exception as e:
        print("CHNK|nasm|commute|mode|U|%s" % e)
        return 2
    n_pi = len(tracked) - len(both) + len(ign_disk)
    n_same = len(both) + len(neither)
    print("CHNK|nasm|commute|mode paths|%s|I!=H on %d path(s) (H only %d, I only %d)|I==H on %d (both %d, neither %d)%s"
          % ("T" if n_same == 0 else "F", n_pi, len(tracked) - len(both), len(ign_disk), n_same, len(both), len(neither),
             (": " + ", ".join((both + neither)[:8])) if n_same else ""))
    # each not(ignore) line: a path under its pattern must be out of I, and the pattern must hold history
    flat = []
    for pat in g:
        if pat == "not(delete)":
            continue
        probe = pat.replace("*.py[codz]", "a.pyc").replace("*", "a")
        probe = probe + "probe" if probe.endswith("/") else probe
        ignored = subprocess.run(["git", "check-ignore", "-q", probe]).returncode == 0
        key = pat.rstrip("/").replace("*.py[codz]", ".pyc").replace("*", "")
        held = [t for t in tracked if (key + "/" in t + "/" if pat.endswith("/") else t.endswith(key))]
        phase = "pi" if (not ignored and held) else ("2pi: ignored and held" if (ignored and held)
                 else ("0: neither field holds it yet" if not ignored else "0: ignored, no history"))
        if phase != "pi":
            flat.append("%s (%s)" % (pat, phase))
    print("CHNK|nasm|commute|mode lines|%s|%d not(ignore) line(s) not at pi%s"
          % ("T" if not flat else "F", len(flat), (": " + "; ".join(flat)) if flat else ""))
    mode_pi = n_same == 0 and not flat
    print("CHNK|nasm|commute|mode|%s|%s" % ("T" if mode_pi else "F", "pi" if mode_pi else "not pi everywhere"))
    ok = not both and not miss_h and not miss_g and mode_pi
    print("CHNK|nasm|commute|all|%s" % ("T" if ok else "F"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

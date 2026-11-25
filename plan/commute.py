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
    ok = not both and not miss_h and not miss_g
    print("CHNK|nasm|commute|all|%s" % ("T" if ok else "F"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

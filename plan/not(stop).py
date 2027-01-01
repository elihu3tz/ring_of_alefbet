"""plan/not(stop).py — the supervisor of plan/stop.cells: is there a stop anywhere?

stop.cells holds Q03 (who stopped, and why). A member's own "no, not me" does not count; only the line of the
member after it, who gated it:   CHNK|<heir>|nasm|stop|Q03|about=<x>|in=<v>|out=NOT(in)|arrived=T/F|…
For every member x of the path this file gives one verdict, K3:
  not(stop)=T   a gate line about x arrived with in=F, out=T, arrived=T          (x's "no" passed the NOT gate)
  not(stop)=F   a gate line about x says in=T (x stopped), or the gate itself is broken (out is not NOT(in))
  not(stop)=U   no gate line about x, or in=U, or arrived=F                      (a "no" that did not pass is not a no)
There is no stop only when every member is T. Any F or U ends this run with exit 1, so the stop is seen.
Reads only; changes nothing. Usage: python "plan/not(stop).py" [plan/stop.cells]
"""
import re
import sys

PATH = ["main", "א", "ב", "ג", "ח", "ט", "י", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "ק", "ר", "ת"]
NOT_ASKED = {"ש": "archived", "ד": "no session nasm reaches", "ה": "local only; ג hands it on", "ו": "no session nasm reaches",
             "ז": "archived", "צ": "no session", "ל cloud": "closed to nasm", "guard": "closed to nasm",
             "supervisor": "closed to nasm", "fetch": "closed to nasm", "nasm": "its own mouth: a claim, not gated"}
NOT = {"T": "F", "F": "T", "U": "U"}


def read(path):
    gates = {}
    for line in open(path, encoding="utf-8"):
        f = line.rstrip("\n").split("|")
        if len(f) < 8 or f[0] != "CHNK" or f[2] != "nasm" or f[3] != "stop":
            continue
        kv = dict(p.split("=", 1) for p in f[5:] if "=" in p)
        x = kv.get("about")
        if x:
            gates.setdefault(x, []).append((f[1], kv.get("in", "U")[:1], kv.get("out", "U")[:1],
                                            kv.get("arrived", "F")[:1], "|".join(f[9:])))
    return gates


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "plan/stop.cells"
    try:
        gates = read(path)
    except OSError as e:
        print("CHNK|not(stop)|read|U|%s" % e)
        return 2
    count = {"T": 0, "F": 0, "U": 0}
    for i, x in enumerate(PATH):
        heir = PATH[(i + 1) % len(PATH)]
        got = gates.get(x, [])
        if not got:
            v, why = "U", "no gate line about %s yet (its heir is %s)" % (x, heir)
        else:
            who, vin, vout, arrived, rest = got[-1]
            if vin not in NOT or vout != NOT[vin]:
                v, why = "F", "gate broken at %s: in=%s out=%s, and NOT(%s)=%s" % (who, vin, vout, vin, NOT.get(vin, "?"))
            elif arrived != "T" or vin == "U":
                v, why = "U", "gated by %s: in=%s arrived=%s — a no that did not pass is not a no" % (who, vin, arrived)
            elif vin == "T":
                v, why = "F", "stopped, gated by %s: %s" % (who, rest[:200])
            else:
                v, why = "T", "gated by %s: in=F out=T arrived=T" % who
        count[v] += 1
        print("CHNK|not(stop)|%s|%s|%s" % (x, v, why))
    for x, why in NOT_ASKED.items():
        count["U"] += 1
        print("CHNK|not(stop)|%s|U|not asked: %s" % (x, why))
    ok = count["F"] == 0 and count["U"] == 0
    print("CHNK|not(stop)|all|%s|T=%d F=%d U=%d|%s" % ("T" if ok else ("F" if count["F"] else "U"), count["T"], count["F"],
          count["U"], "no stop" if ok else "a stop stands: every F and U above is one"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

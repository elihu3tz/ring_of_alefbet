#!/usr/bin/env python3
"""error_tar.py: a returned that is not 0 travels in a tar, with the log it came from.
Owner, 2026-12-29T02:06:52Z: "לסמן כשגיאה כרגיב git blob או tar שנע עם השגיאה / תלוי עד כמה tar גמיש, כי הכותרת שלו טובה"; 02:08:09Z: "24 מחזורים מיצלחים, זה המינימום להצלחה";
02:09:21Z: "המלצה לכותרת tar ולשגיאה - משהו גם עובד טוב עם אלגוריתם luhn וספרת ביקורת כמו בת״ז ישראלי".
Each member's header holds  run= | returned= | exit= | check= | gitblob=  in the pax keyword "comment", the one git archive uses, so GNU tar reads it in silence.
check is the Luhn digit of run, returned and exit (three digits each), last and with weight 1 as in an Israeli ID; it is compared first, the git blob after it.
tar's own checksum does not cover the pax body and Luhn does not see 09 turned to 90, so a git blob over the whole tar closes it from outside; that blob is the file's name.
One cycle: open the tar, compare digit, blob and every member, find a changed digit in a header and a changed byte in a body, build again; the output is the next input.
Cycle k adds member cycle/k with the blob of the tar before it, so no two cycles have the same bytes.
Usage: error_tar.py <dir with run.json, jobs.json, exit-read.chnk, <job>.log, <job>.rc, <job>.err> <out dir> <what exit_read.py returned>
Exit: 0 all cycles held (or no error to carry), 125 a cycle broke, 2 bad input."""
import hashlib, io, json, re, subprocess, sys, tarfile, tempfile
from pathlib import Path
CYCLES = 24
HEAD = re.compile(r"run=(\d+)\|returned=(\d+(?:,\d+)*)\|exit=(\d+(?:,\d+)*)\|check=(\d)\|gitblob=([0-9a-f]{40})")

blob = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
class Broken(Exception): pass
def need(ok, why):
    if not ok: raise Broken(why)

def digit(run, returned, x):
    """The Luhn check digit: the digit before it counts twice, the next once, and so on to the start."""
    s = "%s%s" % (run, "".join("%03d" % int(n) for n in (returned + "," + x).split(",")))
    return -sum(sum(divmod(int(c) * (2 - i % 2), 10)) for i, c in enumerate(reversed(s))) % 10

def build(run, members):
    """members: [(name, returned, exit, body)] -> tar bytes, the same for the same members."""
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.PAX_FORMAT) as t:
        for name, returned, x, body in members:
            i = tarfile.TarInfo(name); i.size, i.mode = len(body), 0o644
            i.pax_headers = {"comment": "run=%s|returned=%s|exit=%s|check=%d|gitblob=%s" % (run, returned, x, digit(run, returned, x), blob(body))}
            t.addfile(i, io.BytesIO(body))
    return out.getvalue()

def read(run, data):
    """tar bytes -> members; in each header the check digit is compared first, the gitblob of the body after it."""
    out = []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as t:
        for i in t:
            m = HEAD.fullmatch(i.pax_headers.get("comment", "")); need(m, "header of " + i.name)
            need(digit(m[1], m[2], m[3]) == int(m[4]), "check digit of " + i.name); need(m[1] == run, "run of " + i.name)
            body = t.extractfile(i).read(); need(blob(body) == m[5], "gitblob of " + i.name); out.append((i.name, m[2], m[3], body))
    return out

def opened(run, data, outer):
    out = read(run, data); need(blob(data) == outer, "gitblob of the tar"); return out

def why(f, *a):
    try: f(*a)
    except (Broken, tarfile.TarError, UnicodeError, ValueError) as e: return str(e) or type(e).__name__
    return ""

def cycle(run, data, outer, want, k):
    """One cycle on the tar of the cycle before; gives (tar, blob, members) for the next one."""
    got = opened(run, data, outer); need(got == want, "members differ from the ones that went in")
    need(build(run, got) == data, "a second build has other bytes")
    with tempfile.TemporaryDirectory() as d:
        p, o = Path(d, "in.tar"), Path(d, "o"); p.write_bytes(data); o.mkdir()
        r = subprocess.run(["tar", "-xf", p, "-C", o], capture_output=True); need(r.returncode == 0 and not r.stderr, "GNU tar: %d %s" % (r.returncode, r.stderr[:80]))
        need(all((o / n).read_bytes() == b for n, _, _, b in got), "GNU tar gives other bytes")
        g = subprocess.run(["git", "hash-object", "--no-filters", p], capture_output=True, text=True).stdout.strip(); need(g == outer, "git hash-object")
    at = [m.start(1) for m in re.finditer(rb"comment=run=\d+\|returned=(\d)", data)]; h = at[k % len(at)]
    head = bytearray(data); head[h] = 0x30 + (head[h] - 0x30 + 1 + k % 9) % 10
    need(why(read, run, bytes(head)).startswith("check digit"), "a changed returned= passed the check digit"); need(blob(bytes(head)) != outer, "a changed header has the same gitblob")
    full = [m for m in got if m[3]]; b = full[k % len(full)][3]; j = data.index(b) + (k * 7919) % len(b)
    body = bytearray(data); body[j] ^= 1
    need(why(read, run, bytes(body)).startswith("gitblob"), "a changed byte in a body was not caught"); need(blob(bytes(body)) != outer, "a changed body has the same gitblob")
    nxt = got + [("cycle/%02d" % k, "0", "0", ("CHNK|cycle|%d|before=%s\n" % (k, outer)).encode())]
    data = build(run, nxt); return data, blob(data), nxt

def collect(d, rc):
    """The members: what exit_read.py printed, then the log of every job that returned something other than 0, or that was not read."""
    text = (d / "exit-read.chnk").read_bytes(); lines = text.decode("utf-8").splitlines(); out = []
    for j in json.loads((d / "jobs.json").read_text("utf-8"))["jobs"]:
        part = lambda s: p.read_bytes() if (p := d / ("%d.%s" % (j["id"], s))).is_file() else b""
        if part("rc").strip() != b"0" or not part("log"):
            out.append(("logs/%d.err" % j["id"], "2", "2", part("err")))
            if part("log"): out.append(("logs/%d.part" % j["id"], "2", "2", part("log")))
            continue
        rows = [re.search(r"\|returned=(\d+)\|other=\d+\|exit=(\d+)$", l) for l in lines if l.startswith("CHNK|%s|" % j["name"])]
        bad = [m for m in rows if m and m[1] != "0"]
        if bad: out.append(("logs/%d.log" % j["id"], ",".join(m[1] for m in bad), ",".join(m[2] for m in bad), part("log")))
    return [("exit-read.chnk", str(rc), str(rc), text)] + out if out or rc else []

def main(d, out, rc):
    try: run = str(int(json.loads((d / "run.json").read_text("utf-8"))["id"])); members = collect(d, rc)
    except (OSError, ValueError, KeyError) as e: print("CHNK|error-tar|%s|returned=2" % type(e).__name__); return 2
    if not members: print("CHNK|error-tar|every returned is 0, no error to carry|returned=0"); return 0
    data = build(run, members); outer = blob(data); held = 0
    print("CHNK|error-tar|run=%s|members=%d|bytes=%d|gitblob=%s" % (run, len(members), len(data), outer))
    for n, r, x, b in members: print("CHNK|error-tar|%s|returned=%s|exit=%s|check=%d|gitblob=%s" % (n, r, x, digit(run, r, x), blob(b)))
    out.mkdir(parents=True, exist_ok=True); (out / (outer + ".tar")).write_bytes(data)
    for k in range(1, CYCLES + 1):
        try: data, outer, members = cycle(run, data, outer, members, k)
        except (Broken, tarfile.TarError, OSError) as e: print("CHNK|cycle|%d|%s|returned=125" % (k, e)); break
        held += 1; print("CHNK|cycle|%d|gitblob=%s|returned=0" % (k, outer))
    returned = 0 if held == CYCLES else 125
    print("CHNK|error-tar|cycles=%d/%d|returned=%d" % (held, CYCLES, returned)); return returned

if __name__ == "__main__": sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])))

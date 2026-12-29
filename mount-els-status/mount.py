# mount.py: mount a mos.pyamlc on a directory, without rewriting or splitting the source file.
# Layout read (as mos.pyamlc is written): "mos:" / "  files:" / "    - name: '<name>'" / "      content: |2+"
# then the content lines, each indented 8 spaces. Every entry is written as a copy under DST; the source stays whole.
#   python3 -I mount.py SRC.pyamlc DST            mount the entries
#   python3 -I mount.py --attached DIR DST        copy DIR/attached/* named in DIR/attached.chnk, compare sha256
# Exit: 0, or 125 when a sha256 named in attached.chnk differs (reported as an exit, per entry).
import hashlib, os, sys

IND = 8


def entries(src):
    name, buf, out = None, [], []
    lines = open(src, encoding="utf-8", newline="").read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    for line in lines:
        if line.startswith("    - name: '") and line.endswith("'"):
            if name is not None:
                out.append((name, buf))
            name, buf = line[len("    - name: '"):-1], None
        elif name is not None and buf is None and line.startswith("      content: |"):
            buf = []
        elif buf is not None:
            buf.append(line[IND:])
    if name is not None:
        out.append((name, buf))
    return out


def mount(src, dst):
    os.makedirs(dst, exist_ok=True)
    whole = open(src, "rb").read()
    print("CHNK|owner|all|mount|MOS|source|%s|bytes=%d|sha256=%s" % (src, len(whole), hashlib.sha256(whole).hexdigest()))
    for name, buf in entries(src):
        body = "".join(l + "\n" for l in (buf or [])).encode("utf-8")
        open(os.path.join(dst, name), "wb").write(body)
        print("CHNK|owner|all|mount|MOS|%s|bytes=%d|sha256=%s" % (name, len(body), hashlib.sha256(body).hexdigest()))
    return 0


def attached(d, dst):
    lst = os.path.join(d, "attached.chnk")
    if not os.path.exists(lst):
        print("CHNK|owner|all|mount|ATTACHED|attached.chnk|NOT(present)")
        return 0
    os.makedirs(dst, exist_ok=True)
    worst = 0
    for line in open(lst, encoding="utf-8").read().splitlines():
        f = line.split("|")
        if len(f) < 5 or f[:2] != ["CHNK", "attach"]:
            continue
        name, want = f[2], f[4].split("=", 1)[1]
        p = os.path.join(d, "attached", name)
        if not os.path.exists(p):
            print("CHNK|owner|all|mount|ATTACHED|%s|NOT(present)|exit=125" % name)
            worst = 125
            continue
        b = open(p, "rb").read()
        open(os.path.join(dst, name), "wb").write(b)
        got = hashlib.sha256(b).hexdigest()
        rc = 0 if got == want else 125
        worst = max(worst, rc)
        print("CHNK|owner|all|mount|ATTACHED|%s|bytes=%d|sha256=%s|exit=%d" % (name, len(b), got, rc))
    return worst


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(attached(a[1], a[2]) if a[0] == "--attached" else mount(a[0], a[1]))

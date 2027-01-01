"""plan/check.py — external check of plan lines against the rule of plans by inheritance.

Rule (the user's): a letter's plan is answered by its heir, who may also change it; never by itself.
  plan   CHNK|<you>|plan|<n>|<what>
  answer CHNK|<heir>|plan|<n>|ok|<or the change>
Verdict per plan, K3: T = answered by the heir named in heirs.cells
                      F = answered by its own author, or by a member who is not its heir
                      U = no answer yet, or the author's heir is not in heirs.cells
U never becomes F. This reads lines only: it approves nothing and sends nothing.
Usage: python3 plan/check.py <lines file> [heirs.cells]     heirs.cells: one "<author>=<heir>" per line
"""
import sys


def read_heirs(path):
    heirs = {}
    for line in open(path, encoding="utf-8"):
        line = line.split("#")[0].strip()
        if "=" in line:
            author, heir = line.split("=", 1)
            heirs[author.strip()] = heir.strip()
    return heirs


def check(lines, heirs):
    plans, answers = {}, {}
    for raw in lines:
        f = raw.rstrip("\n").split("|")
        if len(f) < 5 or f[0] != "CHNK" or f[2] != "plan":
            continue
        who, n = f[1], f[3]
        if f[4] == "ok":
            answers.setdefault(n, []).append((who, "|".join(f[5:])))
        else:
            plans.setdefault(n, []).append((who, "|".join(f[4:])))
    out = []
    for n, entries in plans.items():
        for author, what in entries:
            heir = heirs.get(author)
            got = answers.get(n, [])
            if any(w == author for w, _ in got):
                out.append((n, author, "F", "answered by its own author"))
            elif not got:
                out.append((n, author, "U", "no answer yet"))
            elif heir is None:
                out.append((n, author, "U", "heir of %s not in heirs.cells; answered by %s" % (author, ",".join(w for w, _ in got))))
            elif any(w == heir for w, _ in got):
                change = next(c for w, c in got if w == heir)
                out.append((n, author, "T", "heir %s%s" % (heir, ": changed" if change else "")))
            else:
                out.append((n, author, "F", "answered by %s, the heir is %s" % (",".join(w for w, _ in got), heir)))
    for n in answers:
        if n not in plans:
            out.append((n, "-", "U", "an answer with no plan line"))
    return out


if __name__ == "__main__":
    heirs = read_heirs(sys.argv[2]) if len(sys.argv) > 2 else {}
    for n, author, v, why in check(open(sys.argv[1], encoding="utf-8"), heirs):
        print("CHNK|nasm|plan|%s|%s|%s|%s" % (n, author, v, why))

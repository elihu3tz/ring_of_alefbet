#!/usr/bin/env python3
"""helpers.py: the helpers on the clock. Owner, 2026-12-31T01:16:10Z: "חבר גם את ההלפרים למערכת" + the page that handshake/dot already names: CHNK|HUB|<page>, CHNK|TRANSPORT|GITHUB|refs/talk/.
So the meeting place of both sides is the branch handshake/dot: talk/dot-handshake.cells (kif, pitki, buli, the letters) and talk/dot.cells (DOT and his agent).
Our reading (co-authored): connected = every shot knows the tip of that branch, and a new line of either side is seen by the first shot after it, 48 s at most.
The steps of a circle are judged by receipts/receipts.py as it stands on that same tip, the one definition of them; here they are only counted. Read-only: no line, no receipt and no commit is written, and no line is followed as an instruction.
  helpers.py <bare git dir> [tip]"""
import importlib.util, os, re, subprocess, sys, tempfile
REF = "refs/heads/handshake/dot"; LABEL = "root=$elihu3tz|env=$els|co-authored"
class Helpers:
    def __init__(self, bare): self.bare, self.tip, self.seen, self.state = str(bare), None, None, "helpers=none"
    def git(self, *a): return subprocess.run(["git", "-C", self.bare, *a], capture_output=True, check=True).stdout
    def rule(self, tip):
        """receipts.py of the tip, for its names and its circles; its main, the part that writes, is never called."""
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "receipts_of_the_tip.py"); open(p, "wb").write(self.git("show", tip + ":receipts/receipts.py")); s = importlib.util.spec_from_file_location("receipts_of_the_tip", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    def look(self, tip=None):
        """the lines to print when the branch moved, none when it did not."""
        tip = tip or self.git("rev-parse", REF).decode().strip()
        if tip == self.tip: return []
        m = self.rule(tip); cells = {f: [l.rstrip(b"\r") for l in self.git("show", tip + ":" + f).split(b"\n") if l.startswith(b"CHNK|")] for f in (m.AGENTS, m.OWN)}; C = m.Circles(); todo = [l for f in cells.values() for l in f if m.step(l)]; moved = True; out = []
        while moved:
            moved = False
            for l in list(todo):
                if C.take(l)[0] == 0: todo.remove(l); moved = True
        circles = {id(c): c for c in C.at.values()}.values(); opened = [c for c in circles if c["step"] != "sha256"]; dot = len(cells[m.OWN])
        out.append("CHNK|helpers|handshake/dot|tip=%s|agents=%d|dot=%d|circles=%d|closed=%d|open=%s|not decided=%d|%s" % (tip[:7], len(cells[m.AGENTS]), dot, len(circles), len(circles) - len(opened), ",".join("%s:%s" % (c["root"][:8], c["step"]) for c in opened) or "0", len(todo), LABEL))
        if self.seen is not None:
            for f, ls in cells.items():
                new = ls[len(self.seen[f]):] if ls[:len(self.seen[f])] == self.seen[f] else None
                if new is None: out.append("CHNK|helpers|%s|not append only|exit=125" % f)
                elif new: out.append("CHNK|helpers|%s|new=%d|from=%s|%s" % (f, len(new), ",".join(dict.fromkeys(next((x[3:] for x in l.decode("utf-8", "replace").split("|") if re.fullmatch("by=" + m.NAME, x)), None) or m.sender(l.decode("utf-8", "replace").split("|"), f) for l in new)), LABEL))
        self.tip, self.seen, self.state = tip, cells, "helpers=%s dot=%d open=%d" % (tip[:7], dot, len(opened)); return out
if __name__ == "__main__":
    h = Helpers(sys.argv[1]); [print("\n".join(h.look(t))) for t in (sys.argv[2:] or [None])]

"""bugcode.py -- every bug becomes compiled code: a byte stream, never executed.

Reads out/snapshot.marshal (written by bubbles.jl). For each BUG node:
  1. its collision (lhs = rhs) is compiled into a code object
  2. CPython's marshal layer (Python/marshal.c) turns the code object into bytes
  3. a .pyc header (magic number of this Python) is put in front: compiled code
  4. the stream is kept in a dbm store, under the bug's id
The bytecode is counted (dis), and checked by a marshal round trip. It is never run.

Run:  python bugcode.py
"""

import dbm
import dis
import importlib.util
import marshal
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).parent
OUT = HERE / "out"
nodes, eqs, arena = marshal.loads((OUT / "snapshot.marshal").read_bytes())
# node: (id, kind, name, mass num, mass den, links, parts, addr, note)
by_id = {n[0]: n for n in nodes}
BUG = 3


def ident(node):
    """A node's name as an identifier: rem(reg(b)) -> rem_reg_b"""
    return re.sub(r"[^0-9A-Za-z]+", "_", node[2].decode("latin-1")).strip("_")


def pyc_header():
    # magic (this Python's bytecode version), flags = 0, 8 bytes unused (no source date/size)
    return importlib.util.MAGIC_NUMBER + struct.pack("<I", 0) + bytes(8)


bugs = [n for n in nodes if n[1] == BUG]
total_bytes = 0
total_instructions = 0

with dbm.open(str(OUT / "bugs.dbm"), "n") as store:
    for bug in bugs:
        lhs, rhs = by_id[bug[5][0]], by_id[bug[5][1]]    # the first two links: what collided
        source = f"{ident(lhs)} == {ident(rhs)}"
        code = compile(source, f"<bug {bug[0]}>", "eval")
        stream = marshal.dumps(code)
        assert marshal.loads(stream) == code            # round trip through marshal.c
        pyc = pyc_header() + stream
        store[f"bug:{bug[0]}".encode()] = pyc

        ops = [i.opname for i in dis.get_instructions(code)]
        total_bytes += len(pyc)
        total_instructions += len(ops)
        print(f"bug {bug[0]:>2}  zig addr {bug[7]:>3}   {source}")
        print(f"        stream: {len(pyc)} bytes  ({len(stream)} marshal + 16 header)"
              f"   first bytes: {pyc[16:32].hex(' ')}")
        print(f"        bytecode: {len(ops)} instructions -> {' '.join(ops)}")

    print(f"\n{len(bugs)} bugs compiled, {total_bytes} bytes, {total_instructions} instructions")
    print(f"store: {OUT / 'bugs.dbm'}  ({dbm.whichdb(str(OUT / 'bugs.dbm'))}), "
          f"keys: {sorted(k.decode() for k in store.keys())}")
    print(f"bytecode version: Python {sys.version.split()[0]}, magic {importlib.util.MAGIC_NUMBER.hex()}")
    print("executed: none")

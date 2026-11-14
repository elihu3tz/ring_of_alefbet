"""
x86-64 mini emulator -- a learning tool.

It runs a small subset of x86-64 assembly (Intel syntax, NASM-like) and shows,
instruction by instruction, what happens to the registers, flags and memory.

It is NOT a real x86 decoder: it reads assembly text, not machine code bytes.
Everything else tries to behave like the real chip, including the historical
quirks (e.g. writing EAX clears the top half of RAX, but writing AX does not).

Usage:
    python emulator.py programs/registers.asm          # trace every step
    python emulator.py programs/sum.asm --step         # press Enter per step
    python emulator.py programs/sum.asm --quiet        # final state only
"""

import argparse
import re
import sys

MEM_SIZE = 0x10000          # 64 KiB of memory (2**16 bytes)
MAX_STEPS = 100_000         # guard against infinite loops

# ---------------------------------------------------------------------------
# Registers
#
# There are 16 physical 64-bit registers. Every other name (EAX, AX, AH, AL...)
# is just a "window" onto part of one of them. Each name maps to:
#     (physical register, width in bits, bit offset)
# ---------------------------------------------------------------------------

BASES = ["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "rbp", "rsp"] + \
        [f"r{i}" for i in range(8, 16)]


def _build_reg_table():
    table = {}
    # The original four: A(ccumulator), B(ase), C(ount), D(ata)  -- 8086, 1978
    for x in "abcd":
        base = f"r{x}x"
        table[base] = (base, 64, 0)        # AMD64, 2003
        table[f"e{x}x"] = (base, 32, 0)    # 386, 1985 ("Extended")
        table[f"{x}x"] = (base, 16, 0)     # 8086, 1978
        table[f"{x}h"] = (base, 8, 8)      # high byte of the 16-bit register
        table[f"{x}l"] = (base, 8, 0)      # low byte
    # Pointer/index registers (no "high byte" version)
    for x in ["si", "di", "bp", "sp"]:
        base = "r" + x
        table[base] = (base, 64, 0)
        table["e" + x] = (base, 32, 0)
        table[x] = (base, 16, 0)
        table[x + "l"] = (base, 8, 0)
    # R8-R15 were only added in 64-bit mode -- hence numbers instead of letters
    for i in range(8, 16):
        base = f"r{i}"
        table[base] = (base, 64, 0)
        table[base + "d"] = (base, 32, 0)
        table[base + "w"] = (base, 16, 0)
        table[base + "b"] = (base, 8, 0)
    return table


REGS = _build_reg_table()
SIZES = {"byte": 8, "word": 16, "dword": 32, "qword": 64}


def mask(width):
    return (1 << width) - 1


def sign_bit(value, width):
    return (value >> (width - 1)) & 1


def to_signed(value, width):
    return value - (1 << width) if sign_bit(value, width) else value


def hexw(value, width):
    return f"0x{value:0{width // 4}X}"


class AsmError(Exception):
    """Error found while reading the program text."""


class CpuError(Exception):
    """Error found while running the program."""


# ---------------------------------------------------------------------------
# Parsing: text -> list of instructions
# Operands are tuples:
#   ("reg", name)  ("imm", value)  ("mem", terms, size_or_None)  ("label", name)
# ---------------------------------------------------------------------------

ARITY = {
    "mov": 2, "add": 2, "sub": 2, "and": 2, "or": 2, "xor": 2, "cmp": 2,
    "test": 2, "imul": 2, "shl": 2, "shr": 2, "lea": 2, "xchg": 2,
    "inc": 1, "dec": 1, "neg": 1, "not": 1, "push": 1, "pop": 1, "div": 1,
    "jmp": 1, "je": 1, "jz": 1, "jne": 1, "jnz": 1, "jl": 1, "jle": 1,
    "jg": 1, "jge": 1, "jb": 1, "jbe": 1, "ja": 1, "jae": 1, "js": 1,
    "jns": 1, "loop": 1, "call": 1,
    "ret": 0, "hlt": 0, "nop": 0,
}
JUMPS = {"jmp", "je", "jz", "jne", "jnz", "jl", "jle", "jg", "jge", "jb",
         "jbe", "ja", "jae", "js", "jns", "loop", "call"}


class Instr:
    def __init__(self, mnem, ops, lineno, text):
        self.mnem, self.ops, self.lineno, self.text = mnem, ops, lineno, text


def _parse_term(token):
    if token in REGS:
        if REGS[token][1] != 64:
            raise AsmError(f"addresses use 64-bit registers, not '{token}'")
        return ("reg", token)
    try:
        return ("imm", int(token, 0))
    except ValueError:
        raise AsmError(f"bad address part '{token}'")


def parse_operand(text):
    s = text.strip().lower()
    size = None
    parts = s.split(None, 1)
    if parts and parts[0] in SIZES and len(parts) == 2:
        size = SIZES[parts[0]]
        s = parts[1].strip()
        if s.startswith("ptr"):
            s = s[3:].strip()
    if s.startswith("["):
        if not s.endswith("]"):
            raise AsmError(f"missing ']' in '{text.strip()}'")
        inner = s[1:-1].replace(" ", "")
        terms, token, sign = [], "", 1
        for ch in inner + "+":
            if ch in "+-":
                if token:
                    terms.append((sign, _parse_term(token)))
                    token = ""
                sign = 1 if ch == "+" else -1
            else:
                token += ch
        if not terms:
            raise AsmError("empty address []")
        return ("mem", terms, size)
    if size is not None:
        raise AsmError("byte/word/dword/qword only go before a memory operand [..]")
    if s in REGS:
        return ("reg", s)
    try:
        return ("imm", int(s, 0))
    except ValueError:
        pass
    if re.fullmatch(r"[a-z_.][a-z0-9_.]*", s):
        return ("label", s)
    raise AsmError(f"don't understand operand '{text.strip()}'")


def parse_program(source):
    program, labels = [], {}
    for lineno, raw in enumerate(source.splitlines(), 1):
        line = raw.split(";", 1)[0].strip()
        while True:
            m = re.match(r"^([A-Za-z_.][\w.]*):\s*(.*)$", line)
            if not m:
                break
            name = m.group(1).lower()
            if name in labels:
                raise AsmError(f"line {lineno}: label '{name}' defined twice")
            labels[name] = len(program)
            line = m.group(2)
        if not line:
            continue
        parts = line.split(None, 1)
        mnem = parts[0].lower()
        if mnem not in ARITY:
            raise AsmError(f"line {lineno}: unknown instruction '{mnem}'")
        try:
            ops = [parse_operand(o) for o in parts[1].split(",")] if len(parts) > 1 else []
        except AsmError as e:
            raise AsmError(f"line {lineno}: {e}")
        if len(ops) != ARITY[mnem]:
            raise AsmError(f"line {lineno}: '{mnem}' takes {ARITY[mnem]} operand(s), got {len(ops)}")
        if mnem in JUMPS and ops[0][0] != "label":
            raise AsmError(f"line {lineno}: '{mnem}' needs a label to jump to")
        program.append(Instr(mnem, ops, lineno, line))
    for ins in program:
        for op in ins.ops:
            if op[0] == "label" and op[1] not in labels:
                raise AsmError(f"line {ins.lineno}: unknown label '{op[1]}'")
            if op[0] == "label" and ins.mnem not in JUMPS:
                raise AsmError(f"line {ins.lineno}: '{op[1]}' is not a register or a number")
    return program, labels


# ---------------------------------------------------------------------------
# The CPU
# ---------------------------------------------------------------------------

class CPU:
    def __init__(self, program, labels):
        self.program, self.labels = program, labels
        self.regs = {b: 0 for b in BASES}
        self.regs["rsp"] = MEM_SIZE          # stack starts at the top, grows down
        self.mem = bytearray(MEM_SIZE)
        self.flags = {"ZF": 0, "SF": 0, "CF": 0, "OF": 0}
        self.ip = 0                          # index of the next instruction
        self.halted = False
        self.mem_writes = []

    # --- registers ---------------------------------------------------------
    def read_reg(self, name):
        base, width, off = REGS[name]
        return (self.regs[base] >> off) & mask(width)

    def write_reg(self, name, value):
        base, width, off = REGS[name]
        value &= mask(width)
        if width >= 32:
            # 64-bit writes replace everything. 32-bit writes ALSO clear the
            # upper 32 bits -- AMD's design choice in 2003, to avoid depending
            # on the old value (faster for the out-of-order core).
            self.regs[base] = value
        else:
            # 8/16-bit writes keep the other bits -- the 1978 behaviour.
            full = self.regs[base] & ~(mask(width) << off) & mask(64)
            self.regs[base] = full | (value << off)

    # --- memory (little-endian: lowest byte at the lowest address) --------
    def address(self, terms):
        a = 0
        for sign, (kind, v) in terms:
            a += sign * (self.read_reg(v) if kind == "reg" else v)
        return a & mask(64)

    def _check(self, addr, width):
        if addr + width // 8 > MEM_SIZE:
            raise CpuError(f"address {hexw(addr, 64)} is outside memory (size {hexw(MEM_SIZE, 32)})")

    def read_mem(self, addr, width):
        self._check(addr, width)
        return int.from_bytes(self.mem[addr:addr + width // 8], "little")

    def write_mem(self, addr, width, value):
        self._check(addr, width)
        self.mem[addr:addr + width // 8] = (value & mask(width)).to_bytes(width // 8, "little")
        self.mem_writes.append((addr, width, value & mask(width)))

    # --- generic operand access ---------------------------------------------
    @staticmethod
    def op_width(op):
        if op[0] == "reg":
            return REGS[op[1]][1]
        if op[0] == "mem":
            return op[2]
        return None

    def width_of(self, *ops):
        widths = {self.op_width(o) for o in ops} - {None}
        if len(widths) > 1:
            raise CpuError("operand sizes don't match (e.g. 'mov rax, bl' is not allowed)")
        if not widths:
            raise CpuError("operation size not specified -- write e.g. 'qword [rsi]'")
        return widths.pop()

    def get(self, op, width):
        kind = op[0]
        if kind == "reg":
            return self.read_reg(op[1])
        if kind == "imm":
            v = op[1]
            if not -(1 << (width - 1)) <= v <= mask(width):
                raise CpuError(f"number {v} doesn't fit in {width} bits")
            return v & mask(width)
        if kind == "mem":
            return self.read_mem(self.address(op[1]), width)
        raise CpuError("a label can't be used as a value")

    def put(self, op, width, value):
        if op[0] == "reg":
            self.write_reg(op[1], value)
        elif op[0] == "mem":
            self.write_mem(self.address(op[1]), width, value)
        else:
            raise CpuError("can't write into a number -- the destination must be a register or memory")

    # --- stack ---------------------------------------------------------------
    def push(self, value):
        self.regs["rsp"] = (self.regs["rsp"] - 8) & mask(64)
        self.write_mem(self.regs["rsp"], 64, value)

    def pop(self):
        if self.regs["rsp"] >= MEM_SIZE:
            raise CpuError("pop/ret with an empty stack")
        value = self.read_mem(self.regs["rsp"], 64)
        self.regs["rsp"] += 8
        return value

    # --- flags ---------------------------------------------------------------
    def set_zs(self, r, w):
        self.flags["ZF"] = int(r == 0)
        self.flags["SF"] = sign_bit(r, w)

    def alu_add(self, a, b, w):
        r = (a + b) & mask(w)
        self.set_zs(r, w)
        self.flags["CF"] = int(a + b > mask(w))                       # unsigned overflow
        self.flags["OF"] = int(sign_bit(a, w) == sign_bit(b, w) != sign_bit(r, w))  # signed overflow
        return r

    def alu_sub(self, a, b, w):
        r = (a - b) & mask(w)
        self.set_zs(r, w)
        self.flags["CF"] = int(a < b)                                 # unsigned borrow
        self.flags["OF"] = int(sign_bit(a, w) != sign_bit(b, w) and sign_bit(r, w) != sign_bit(a, w))
        return r

    def alu_logic(self, r, w):
        self.set_zs(r, w)
        self.flags["CF"] = self.flags["OF"] = 0
        return r

    def condition(self, mnem):
        f = self.flags
        return {
            "jmp": True,
            "je": f["ZF"], "jz": f["ZF"],
            "jne": not f["ZF"], "jnz": not f["ZF"],
            "jl": f["SF"] != f["OF"],                       # signed <
            "jle": f["ZF"] or f["SF"] != f["OF"],           # signed <=
            "jg": not f["ZF"] and f["SF"] == f["OF"],       # signed >
            "jge": f["SF"] == f["OF"],                      # signed >=
            "jb": f["CF"],                                  # unsigned <
            "jbe": f["CF"] or f["ZF"],                      # unsigned <=
            "ja": not f["CF"] and not f["ZF"],              # unsigned >
            "jae": not f["CF"],                             # unsigned >=
            "js": f["SF"], "jns": not f["SF"],
        }[mnem]

    # --- one fetch/decode/execute cycle -------------------------------------
    def step(self):
        ins = self.program[self.ip]
        m, ops = ins.mnem, ins.ops
        next_ip = self.ip + 1

        if m == "hlt":
            self.halted = True
        elif m == "nop":
            pass
        elif m == "mov":
            w = self.width_of(*ops)
            self.put(ops[0], w, self.get(ops[1], w))
        elif m == "xchg":
            w = self.width_of(*ops)
            a, b = self.get(ops[0], w), self.get(ops[1], w)
            self.put(ops[0], w, b)
            self.put(ops[1], w, a)
        elif m == "lea":
            if ops[0][0] != "reg" or ops[1][0] != "mem":
                raise CpuError("lea needs: register, [address]")
            self.write_reg(ops[0][1], self.address(ops[1][1]))
        elif m in ("add", "sub", "cmp", "and", "or", "xor", "test"):
            w = self.width_of(*ops)
            a, b = self.get(ops[0], w), self.get(ops[1], w)
            if m == "add":
                r = self.alu_add(a, b, w)
            elif m in ("sub", "cmp"):
                r = self.alu_sub(a, b, w)
            elif m in ("and", "test"):
                r = self.alu_logic(a & b, w)
            elif m == "or":
                r = self.alu_logic(a | b, w)
            else:
                r = self.alu_logic(a ^ b, w)
            if m not in ("cmp", "test"):          # cmp/test only set flags
                self.put(ops[0], w, r)
        elif m == "imul":
            if ops[0][0] != "reg":
                raise CpuError("imul destination must be a register")
            w = self.width_of(*ops)
            full = to_signed(self.get(ops[0], w), w) * to_signed(self.get(ops[1], w), w)
            r = full & mask(w)
            self.flags["CF"] = self.flags["OF"] = int(to_signed(r, w) != full)
            self.put(ops[0], w, r)
        elif m in ("shl", "shr"):
            w = self.width_of(ops[0])
            if ops[1][0] == "imm":
                count = ops[1][1]
            elif ops[1] == ("reg", "cl"):
                count = self.read_reg("cl")
            else:
                raise CpuError("shift count must be a number or CL")
            count &= 63 if w == 64 else 31
            a = self.get(ops[0], w)
            if count:
                if m == "shl":
                    r = (a << count) & mask(w)
                    self.flags["CF"] = (a >> (w - count)) & 1 if count <= w else 0
                    if count == 1:
                        self.flags["OF"] = sign_bit(r, w) ^ self.flags["CF"]
                else:
                    r = a >> count
                    self.flags["CF"] = (a >> (count - 1)) & 1
                    if count == 1:
                        self.flags["OF"] = sign_bit(a, w)
                self.set_zs(r, w)
                self.put(ops[0], w, r)
        elif m == "div":
            # Unsigned divide. The dividend is TWO registers glued together
            # (high:low), the divisor is the operand:
            #   64-bit: RDX:RAX / op -> RAX = quotient, RDX = remainder
            #   32-bit: EDX:EAX, 16-bit: DX:AX, 8-bit: AX / op -> AL, AH
            if ops[0][0] == "imm":
                raise CpuError("div needs a register or memory operand, not a number")
            w = self.width_of(ops[0])
            divisor = self.get(ops[0], w)
            names = {64: ("rdx", "rax"), 32: ("edx", "eax"), 16: ("dx", "ax")}
            if w == 8:
                dividend = self.read_reg("ax")
            else:
                hi, lo = names[w]
                dividend = (self.read_reg(hi) << w) | self.read_reg(lo)
            if divisor == 0:
                raise CpuError("divide error (#DE): division by zero -- the CPU itself stops here")
            q, r = divmod(dividend, divisor)
            if q > mask(w):
                raise CpuError("divide error (#DE): quotient doesn't fit in the register")
            if w == 8:
                self.write_reg("al", q)
                self.write_reg("ah", r)
            else:
                self.write_reg(lo, q)
                self.write_reg(hi, r)
        elif m in ("inc", "dec"):
            w = self.width_of(ops[0])
            cf = self.flags["CF"]                 # INC/DEC famously leave CF alone
            a = self.get(ops[0], w)
            r = self.alu_add(a, 1, w) if m == "inc" else self.alu_sub(a, 1, w)
            self.flags["CF"] = cf
            self.put(ops[0], w, r)
        elif m == "neg":
            w = self.width_of(ops[0])
            a = self.get(ops[0], w)
            r = self.alu_sub(0, a, w)
            self.put(ops[0], w, r)
        elif m == "not":
            w = self.width_of(ops[0])
            self.put(ops[0], w, ~self.get(ops[0], w))
        elif m == "push":
            if ops[0][0] == "reg" and REGS[ops[0][1]][1] != 64:
                raise CpuError("in 64-bit mode push works on 64-bit registers")
            self.push(self.get(ops[0], 64))
        elif m == "pop":
            if ops[0][0] != "reg" or REGS[ops[0][1]][1] != 64:
                raise CpuError("pop needs a 64-bit register")
            self.write_reg(ops[0][1], self.pop())
        elif m == "call":
            self.push(next_ip)                    # remember where to come back
            next_ip = self.labels[ops[0][1]]
        elif m == "ret":
            next_ip = self.pop()
        elif m == "loop":
            # LOOP is hard-wired to RCX -- a leftover of CX being the "Count" register
            self.regs["rcx"] = (self.regs["rcx"] - 1) & mask(64)
            if self.regs["rcx"] != 0:
                next_ip = self.labels[ops[0][1]]
        elif m in JUMPS:
            if self.condition(m):
                next_ip = self.labels[ops[0][1]]
        else:
            raise CpuError(f"'{m}' not implemented")

        self.ip = next_ip


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def describe_reg(cpu, base):
    v = cpu.regs[base]
    if base in ("rax", "rbx", "rcx", "rdx"):
        x = base[1]
        return (f"{base.upper()}={hexw(v, 64)}  E{x.upper()}X={hexw(v & mask(32), 32)}  "
                f"{x.upper()}X={hexw(v & 0xFFFF, 16)}  {x.upper()}H={hexw((v >> 8) & 0xFF, 8)}  "
                f"{x.upper()}L={hexw(v & 0xFF, 8)}   ({to_signed(v, 64)})")
    return f"{base.upper()}={hexw(v, 64)}   ({to_signed(v, 64)})"


def flags_str(flags):
    return " ".join(f"{k}={v}" for k, v in flags.items())


def dump_state(cpu):
    print("\n=== final state " + "=" * 50)
    for base in BASES:
        if base in ("rax", "rbx", "rcx", "rdx") or cpu.regs[base] != 0 or base == "rsp":
            print("  " + describe_reg(cpu, base))
    print(f"  FLAGS: {flags_str(cpu.flags)}")


def run(path, step_mode=False, quiet=False, clock=None):
    with open(path, encoding="utf-8") as f:
        source = f.read()
    try:
        program, labels = parse_program(source)
    except AsmError as e:
        print(f"assembly error: {e}")
        return 1
    if not program:
        print("program is empty")
        return 1

    cpu = CPU(program, labels)
    steps = 0
    while not cpu.halted:
        if cpu.ip >= len(program):
            print("\n(ran past the last instruction without HLT -- stopping)")
            break
        if clock is not None and steps >= clock:
            print(f"\n(the clock stopped it after {clock} instructions -- the program itself never decides)")
            break
        if steps >= MAX_STEPS:
            print(f"\n(stopped after {MAX_STEPS} steps -- maybe an infinite loop? "
                  "There is no general way to know: the halting problem.)")
            break
        ins = program[cpu.ip]
        before_regs, before_flags = dict(cpu.regs), dict(cpu.flags)
        cpu.mem_writes = []
        try:
            cpu.step()
        except CpuError as e:
            print(f"\nruntime error at line {ins.lineno} ('{ins.text}'): {e}")
            dump_state(cpu)
            return 1
        steps += 1

        if not quiet:
            print(f"[{steps:4}] line {ins.lineno:<3} {ins.text}")
            for base in BASES:
                if cpu.regs[base] != before_regs[base]:
                    print(f"         {base.upper()}: {hexw(before_regs[base], 64)} -> "
                          f"{hexw(cpu.regs[base], 64)}")
            for addr, width, val in cpu.mem_writes:
                print(f"         MEM[{hexw(addr, 16)}] <- {hexw(val, width)} ({width // 8} bytes)")
            if cpu.flags != before_flags:
                changed = [f"{k}:{before_flags[k]}->{v}" for k, v in cpu.flags.items()
                           if v != before_flags[k]]
                print("         flags " + "  ".join(changed))
            if step_mode and not cpu.halted:
                input("         (Enter for next step)")

    print(f"\n{steps} instructions executed.")
    dump_state(cpu)
    return 0


def main():
    p = argparse.ArgumentParser(description="x86-64 mini emulator (learning tool)")
    p.add_argument("file", help="assembly file (.asm)")
    p.add_argument("--step", action="store_true", help="pause after every instruction")
    p.add_argument("--quiet", action="store_true", help="print only the final state")
    p.add_argument("--clock", type=int, help="stop after N instructions (an external clock)")
    args = p.parse_args()
    sys.exit(run(args.file, step_mode=args.step, quiet=args.quiet, clock=args.clock))


if __name__ == "__main__":
    main()

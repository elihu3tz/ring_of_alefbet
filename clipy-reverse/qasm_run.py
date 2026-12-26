# runs an OpenQASM 3.0 file of U / cx gates forward, then its reverse; standard library only
import ast, cmath, math, re, sys

def angle(s):
    return eval(compile(ast.parse(s.strip(), mode="eval"), s, "eval"), {"__builtins__": {}, "pi": math.pi})

def load(path):
    ops, n, other = [], 0, []
    with open(path) as f:
        text = f.read()
    for st in (x.strip() for x in text.split(";")):
        if m := re.fullmatch(r"qubit\[(\d+)\] q", st):
            n = int(m[1])
        elif m := re.fullmatch(r"U\((.+)\) q\[(\d+)\]", st):
            ops.append(("U", [angle(a) for a in m[1].split(",")], int(m[2])))
        elif m := re.fullmatch(r"cx q\[(\d+)\], q\[(\d+)\]", st):
            ops.append(("cx", int(m[1]), int(m[2])))
        elif st and not re.match(r"OPENQASM|include|bit\[|barrier|c\[\d+\] = measure", st):
            other.append(st)
    if other:
        raise SystemExit(f"CHNK|qasm|{path}|statement outside U/cx|{other}")
    return n, ops

def step(v, op):
    out = v[:]
    if op[0] == "cx":
        c, t = 1 << op[1], 1 << op[2]
        return [v[i ^ t] if i & c else v[i] for i in range(len(v))]
    th, ph, la = op[1]
    c, s, b = math.cos(th / 2), math.sin(th / 2), 1 << op[2]
    for i in range(len(v)):
        if not i & b:
            x, y = v[i], v[i | b]
            out[i] = c * x - cmath.exp(1j * la) * s * y
            out[i | b] = cmath.exp(1j * ph) * s * x + cmath.exp(1j * (ph + la)) * c * y
    return out

def inverse(op):
    if op[0] == "cx":
        return op
    th, ph, la = op[1]
    return "U", [-th, -la, -ph], op[2]

def expected(builder, name):
    with open(builder) as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and node.targets[0].id == name:
            return ast.literal_eval(node.value.args[0])

path, builder, name = sys.argv[1:]
n, ops = load(path)
v = [1 + 0j] + [0j] * (2 ** n - 1)
for op in ops:
    v = step(v, op)
got = [abs(a) ** 2 for a in v]
want = expected(builder, name)
total = sum(want)
gap = max(abs(g - w / total) for g, w in zip(got, want))
label = path.rsplit("/", 1)[-1]
for i, (g, w) in enumerate(zip(got, want)):
    print(f"CHNK|qasm|{label}|{i:0{n}b}|{g:.12f}|{name}[{i}]={w:.12f}")
print(f"CHNK|qasm|{label}|{len(ops)} gates|max gap={gap:.1e}|atol=1e-10")
for op in reversed(ops):
    v = step(v, inverse(op))
back = abs(v[0]) ** 2
print(f"CHNK|qasm reverse|{label}|P({'0' * n})={back:.12f}")
raise SystemExit(0 if gap < 1e-10 and abs(back - 1) < 1e-10 else 125)

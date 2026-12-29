#!/usr/bin/env python3
"""va2cir.py <wave.vams> <T0> <seconds> <so> <out.cir>: the module wave_ams, statement by statement, as a netlist of ngspice; the discrete module runs beside it as itself (d_cosim, Verilator).
Every statement between `ifndef WAVE_DISCRETE and `endif must be read by one of the rules below; one that is not answers exit=125, so nothing of the circuit is left out in silence.
Prints CHNK|line|<line of the source>|<card>. A number, a name and an expression are taken from the source, never written here."""
import re, sys
src, T0, secs, so, out = sys.argv[1:6]; text = open(src, encoding="utf-8").read().splitlines()
a = next(i for i, l in enumerate(text) if l.startswith("`ifndef WAVE_DISCRETE")); b = next(i for i, l in enumerate(text) if i > a and l.startswith("`endif"))
CONST = {"`M_TWO_PI": ("{m_two_pi}", "6.283185307179586"), "`M_PI_2": ("{m_pi_2}", "1.570796326794897"), "`M_PI": ("{m_pi}", "3.141592653589793")}   # constants.vams of the LRM; as parameters, because ngspice cuts a number written inside a B source to 11 digits
P, var, cards, rows, left = {}, {}, [], [], []
def ex(e):
    e = e.strip()
    for k, v in CONST.items(): e = e.replace(k, v[0])
    e = re.sub(r"\$abstime\b", "time", e)
    for n in sorted(var, key=len, reverse=True): e = re.sub(r"(?<![\w.])%s(?!\w)" % n, lambda m: "(" + var[n] + ")", e)
    return re.sub(r"(?<![\w.(])(%s)(?!\w)" % "|".join(P), lambda m: "{%s}" % m[1].lower(), e) if P else e
def par(e): return re.sub(r"(?<![\w.])(%s)(?!\w)" % "|".join(P), lambda m: m[1].lower(), e) if P else e
def rule(l):
    m = re.fullmatch(r"parameter (?:real|integer)\s+(\w+)\s*=\s*(.*)", l)
    if m: v = T0 if m[1] == "T0" else par(m[2]); P[m[1]] = v; return ".param %s={%s}" % (m[1].lower(), v)
    m = re.fullmatch(r"@\(timer\(0, (\w+)\)\) ;", l)
    if m: return "Vtimer timer 0 pulse(0 1 0 1u 1u {%s/2} {%s})" % (m[1].lower(), m[1].lower())            # a source with a corner there makes ngspice solve there
    m = re.fullmatch(r"V\((\w+)\)\s*<\+ transition\((\w+)\*(\w+), 0, (\w+)\);", l)
    if m: return "a%s [d%s] [%s] d2a_%s\n.model d2a_%s dac_bridge(out_low=0 out_high={%s} out_undef={%s/2} t_rise={%s} t_fall={%s})" % (m[1].lower(), m[3], m[1].lower(), m[1].lower(), m[1].lower(), m[2].lower(), m[2].lower(), m[4].lower(), m[4].lower())
    m = re.fullmatch(r"V\((\w+)\)\s*<\+ (.*);", l)
    if m and not re.search(r"transition|ddt|idt|@", m[2]): return "B%s %s 0 V = %s" % (m[1].lower(), m[1].lower(), ex(m[2]))
    m = re.fullmatch(r"(theta|c)\s*= (.*);", l)
    if m: var[m[1]] = ex(m[2]); return "(in the cards below) %s = %s" % (m[1], var[m[1]])
    m = re.fullmatch(r"always @\(cross\(V\((\w+)\) - (\w+)/2\.0, ([+-]1)\)\)\s+(\w+)\s*= 1'b([01]);", l)
    if m and (m[3] == "+1") == (m[5] == "1"): return "a%s [%s] [d%s] a2d_%s\n.model a2d_%s adc_bridge(in_low={%s/2} in_high={%s/2} rise_delay=1e-9 fall_delay=1e-9)" % (m[4], m[1].lower(), m[4], m[4], m[4], m[2].lower(), m[2].lower())
    m = re.fullmatch(r"wave_shots #\(\.T0\(T0\), \.ELS\(ELS\)\) shots\((.*)\);", l)
    if m: p = re.findall(r"\.(\w+)\((\w+)\)", m[1]); return "ashots [%s] [%s] null shots\n.model shots d_cosim simulation=\"%s\"" % (" ".join("d" + x[1] for x in p[:2]), " ".join("d" + x[1] for x in p[2:]), so)
    if re.fullmatch(r"output electrical \w+(, output electrical \w+)*|initial begin clk = 1'b1; turn = 1'b0; end", l): return "(a node of the netlist, or its level at the operating point)"
    if re.fullmatch(r"real theta, c;|reg  clk, turn;|wire shot, ctl;|analog begin|end|endmodule|module wave_ams #\(|\)\(|\);|`include \"\w+\.vams\"", l): return ""
    return None
for i in range(a + 1, b):
    l = re.sub(r"\s*//.*$", "", text[i]).strip().rstrip(",") if "//" in text[i] or text[i].rstrip().endswith(",") else text[i].strip()
    if not l: continue
    c = rule(l)
    if c is None: left.append(i + 1); print("CHNK|line|%d|not read|%s|exit=125" % (i + 1, l)); continue
    if c: rows.append(i + 1); print("CHNK|line|%d|%s" % (i + 1, c.split("\n")[0]))
    if c and not c.startswith("("): cards.append(c)
seen = set(); keep = []
for c in cards:
    if c not in seen: keep.append(c); seen.add(c)                                                          # the two crossings of one bit are one bridge
names = [m[1] for c in keep for m in re.finditer(r"^B(\w+) ", c)] + [re.search(r"\] \[(\w+)\] d2a", c)[1] for c in keep if "dac_bridge" in c]
open(out, "w").write("* wave_ams of wave.vams, lines %d-%d, made by va2cir.py\n%s\n.options reltol=1e-6 vntol=1e-9 abstol=1e-13\n.tran 10m %s 0 10m\n.control\nset wr_singlescale\nset wr_vecnames\nset numdgt=16\nrun\nwrdata wave.dat %s\nquit 0\n.endc\n.end\n"
    % (a + 1, b + 1, "\n".join([".param %s=%s" % (v[0][1:-1], v[1]) for v in CONST.values()] + keep), float(secs) + .25, " ".join("v(%s)" % n for n in names)))
print("CHNK|lines|statements read=%d|not read=%d|exit=%d" % (len(rows), len(left), 125 if left else 0)); sys.exit(125 if left else 0)

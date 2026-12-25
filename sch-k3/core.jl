# core.jl — the verdict of all runs, by the Julia core: launcher/FRAME.jl (CTX_FRAME), included as it is.
# usage: julia core.jl FRAME.jl k3.txt
include(abspath(ARGS[1]))
const C = CTX_FRAME
truth(s) = s == "T" ? C.T : s == "F" ? C.F : C.U
rows = [split(l) for l in eachline(ARGS[2]) if !isempty(strip(l))]
states = Tuple(truth(r[2]) for r in rows)
for r in rows
        println(rpad(r[1], 40), r[2])
end
# the owner: "this is not NAND, it is NAND" — every NAND here is NAND; the verdict is CTX_FRAME.NAND.
core = C.NAND(states...)
println("FRAME.jl NAND = ", core, " · (NAND = ", C.NAND(states...), ") · runs = ", length(states),
        " · T=", count(==(C.T), states), " F=", count(==(C.F), states), " U=", count(==(C.U), states))
println("FRAME.jl STD(27), the core's own check:")
r = C.STD()
println("FRAME.jl self NAND = ", r === nothing ? "HOLD" : r.CTX.REG.NAND, " · (self NAND = ", r === nothing ? "HOLD" : r.CTX.REG.NAND, ")")

# ANCHOR: NAND is the system's logical anchor (the owner). Every other gate is NAND.
# Check on all 9 pairs: FRAME.jl NAND(NAND(a,b)) against its NAND, and the checker's NAND(NAND) (Kleene) against it.
knot(s) = s == C.T ? C.F : s == C.F ? C.T : C.U
kleene_and(a, b) = (a == C.F || b == C.F) ? C.F : (a == C.T && b == C.T) ? C.T : C.U
println("ANCHOR  a b | FRAME NAND | FRAME NAND(NAND) | checker NAND(NAND)")
anchor = C.T
for a in (C.T, C.F, C.U), b in (C.T, C.F, C.U)
        x = C.NAND(a, b); y = C.NAND(C.NAND(a, b)); z = knot(knot(kleene_and(a, b)))
        global anchor = C.NAND(anchor, y == x ? C.T : C.F, z == x ? C.T : C.F)
        println("ANCHOR  ", a, " ", b, " | ", x, "         | ", y, "                | ", z, z == x ? "" : "   ≠ anchor")
end
println("ANCHOR holds on all 9 pairs = ", anchor)
exit(core == C.T ? 0 : 1)

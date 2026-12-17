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
core = C.AND(states...)
println("FRAME.jl AND = ", core, " · NAND = ", C.NAND(states...), " · runs = ", length(states),
        " · T=", count(==(C.T), states), " F=", count(==(C.F), states), " U=", count(==(C.U), states))
println("FRAME.jl STD(27), the core's own check:")
r = C.STD()
println("FRAME.jl self AND = ", r === nothing ? "HOLD" : r.CTX.REG.AND)
exit(core == C.T ? 0 : 1)

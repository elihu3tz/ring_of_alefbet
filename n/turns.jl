# n: turns of log, one turn per line, all turns kept. ה's algebra, recomputed by n.
# readings of the angle: A [0,pi)  C (0,pi]  P (-pi,pi] (the 2pi branch, kept as bug)
const STD = joinpath(@__DIR__, "..", "std")
const T = 60
const GAP = 1/256
const FP = 0.31813150520476413 + 1.3372357014306895im   # fixed point log(z)=z

function lg(z::Complex, r::Char)
    ρ = abs(z); ρ == 0 && return complex(-Inf, 0.0)       # log(0): the turn dies (kept)
    θ = angle(z)
    if r == 'A'; θ = mod(θ, π)
    elseif r == 'C'; θ = mod(θ, π); θ == 0 && (θ = π)
    end
    complex(log(ρ), θ)
end
turns(x, r) = (s = Vector{ComplexF64}(undef, T+1); s[1] = complex(float(x)); for n in 1:T; s[n+1] = lg(s[n], r); end; s)
first(f) = (i = findfirst(f, 1:T+1); i === nothing ? -1 : i-1)
meet(a, b)  = first(n -> isfinite(a[n]) && isfinite(b[n]) && abs(a[n]-b[n]) < GAP)
next(a, b)  = first(n -> n <= T && isfinite(a[n+1]) && isfinite(b[n]) && abs(a[n+1]-b[n]) < GAP)  # a one turn later on b
fpt(a)      = first(n -> isfinite(a[n]) && abs(a[n]-FP) < GAP)

files = ["final_ף.cells" => "ף", "final_ן.cells" => "ן", "return_01.cells" => "א", "return_04.cells" => "ד"]
cnt = Dict{String,Tuple{Int,Int}}()
for (f, k) in files
    b = read(joinpath(STD, f)); cnt[k] = (count(==(0x0a), b), length(b))
end
println("# n: counts lines|bytes ", join(["$k $(cnt[k][1])|$(cnt[k][2])" for (_, k) in files], ", "))
for r in ('A', 'C', 'P'), (w, j) in (("lines", 1), ("bytes", 2))
    S = Dict(k => turns(cnt[k][j], r) for (_, k) in files)
    println("# n: $r $w fp: ", join(["$k $(fpt(S[k]))" for (_, k) in files], " "))
    for (x, y) in (("ן","א"), ("ף","א"), ("ן","ד"), ("ף","ד"), ("ד","א"), ("ן","ף"))
        println("  $r $w $x|$y meet $(meet(S[x],S[y]))  $x-next-on-$y $(next(S[x],S[y]))  $y-next-on-$x $(next(S[y],S[x]))")
    end
end
# per-line reading: line i of x against line i of y (byte length of each line as start), reading C
println("# n: per line, reading C, byte length of line i, meet turn per line pair")
L(f) = [length(codeunits(l)) for l in split(String(read(joinpath(STD, f))), '\n')]
for (fx, x) in (("final_ן.cells","ן"), ("final_ף.cells","ף")), (fy, y) in (("return_01.cells","א"), ("return_04.cells","ד"))
    lx, ly = L(fx), L(fy); m = min(length(lx), length(ly))
    ts = [meet(turns(max(lx[i],1), 'C'), turns(max(ly[i],1), 'C')) for i in 1:m]
    println("  $x|$y lines 1..$m: ", join(ts, " "), "   min ", minimum(ts), " sum ", sum(ts))
end

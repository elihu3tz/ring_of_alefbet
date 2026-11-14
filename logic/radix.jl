# radix.jl -- numbers arranged by radix, not by index.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# For a fraction p/q and a radix r, the flow is the long division of p/q in base r.
#   remainders before the repeat  = the lead
#   the part that repeats          = the vortex (the tail)
#   for each remainder x in it     = a pair of inverse vertices (x, q - x)  [OPEN]
#   the moment a remainder repeats = a collision = a bug that breaks the sequence
#
# Run:  julia radix.jl [steps]      (default 24 steps per membership)

const OUT = joinpath(@__DIR__, "out")
const STD = raw"C:\Users\elihu\Downloads\std_node_windows\std_node\std_node.py"

fr(f::Rational) = "$(numerator(f))/$(denominator(f))"

# ---------------------------------------------------------------- the projection
struct Projection
    radix::Int
    remainders::Vector{Int}
    digits::Vector{Int}
    tail::Int                   # index where the vortex starts; 0 = it terminates
end

function project(f::Rational{Int}, radix::Int)
    q = denominator(f)
    rem = mod(numerator(f), q)
    seen = Dict{Int,Int}()
    rems, digs = Int[], Int[]
    while rem != 0
        haskey(seen, rem) && return Projection(radix, rems, digs, seen[rem])   # the collision
        seen[rem] = length(rems) + 1
        push!(rems, rem)
        d, rem = divrem(rem * radix, q)
        push!(digs, d)
    end
    return Projection(radix, rems, digs, 0)
end

vortex(p::Projection) = p.tail == 0 ? Int[] : p.remainders[p.tail:end]
lead(p::Projection) = p.tail == 0 ? p.remainders : p.remainders[1:p.tail-1]

# ---------------------------------------------------------------- a membership
# Each one has its own runtime: its own clocks and its own link memory.
mutable struct Membership
    f::Rational{Int}
    p::Projection
    T::Int                                  # [T] cumulative time: every step, never resets
    t::Int                                  # [T] running time: position in the flow, wraps
    s::Int                                  # bugs so far
    weights::Dict{Tuple{Int,Int},Int}       # link strength between consecutive remainders
    stopped::Bool
end
Membership(f, p) = Membership(f, p, 0, 0, 0, Dict{Tuple{Int,Int},Int}(), false)

function flow!(m::Membership, steps::Int, log::IO)
    p, rems = m.p, m.p.remainders
    for _ in 1:steps
        m.stopped && return
        m.T += 1
        m.t += 1
        if m.t > length(rems)
            if p.tail == 0
                # the remainder reached 0 and the flow stops -- this logic has no 0,
                # so this radix cannot hold the membership
                m.stopped = true
                println(log, "STOP\t", fr(m.f), "\t", p.radix, "\t", m.T)
                return
            end
            # [T] a remainder repeats: a collision, a bug that breaks the sequence.
            # [T] memory forms there: the bug strengthens the links.
            # [OPEN] it strengthens every link of the loop it closes.
            m.s += 1
            loop = vortex(p)
            for i in eachindex(loop)
                edge = (loop[i], loop[mod1(i + 1, length(loop))])
                m.weights[edge] = get(m.weights, edge, 0) + 1
            end
            println(log, "VORTEX\t", fr(m.f), "\t", p.radix, "\t", m.T, "\t", m.s)
            m.t = p.tail                    # the flow goes on inside the vortex
        end
        println(log, "STEP\t", fr(m.f), "\t", p.radix, "\t", m.T, "\t", m.t, "\t", rems[m.t])
    end
end

# [OPEN] memory time = the exponential excess over the linear, computed here as
#     e^s - (1 + s) = sum over k >= 2 of s^k / k!   (exact rationals, series cut far out)
#     NOT confirmed: the user's axiom is e^s = log(s), true exactly because it has no
#     solution -- that non-solution is what creates the bug (the continuous part).
function memtime(s::Int)
    s == 0 && return big(0) // 1
    return sum(big(s)^k // factorial(big(k)) for k in 2:(3s + 25))
end

# ---------------------------------------------------------------- cross-check with std_node
function std_cycles(f::Rational{Int}, radixes)
    isfile(STD) || return nothing
    db = joinpath(OUT, "std_check.sqlite3")
    out = read(`python $STD --db $db project $(fr(f)) --bases $(join(radixes, ","))`, String)
    return [parse.(Int, split(m.captures[1], ", "; keepempty=false))
            for m in eachmatch(r"\"cycle_remainders\": \[([^\]]*)\]", out)]
end

# ---------------------------------------------------------------- report
function report(f::Rational{Int}, ms::Vector{Membership}, radixes)
    q = denominator(f)
    println("\n== $(fr(f)) ==")
    println(rpad("radix", 7), rpad("member", 8), rpad("lead", 7), rpad("vortex", 9),
            rpad("vertex pairs", 16), rpad("bugs", 6), rpad("T", 5),
            rpad("memory time", 14), "link weights")
    for m in ms
        p, v = m.p, vortex(m.p)
        pairs = isempty(v) ? "-" : join(["($x,$(q - x))" for x in v], " ")
        w = isempty(m.weights) ? "-" :
            join(["$a->$b:$c" for ((a, b), c) in sort(collect(m.weights))], " ")
        tau = m.s == 0 ? "-" : string(round(Float64(memtime(m.s)); sigdigits=6))
        println(rpad(p.radix, 7), rpad(m.stopped ? "no" : "yes", 8),
                rpad(isempty(lead(p)) ? "-" : join(lead(p), ","), 7),
                rpad(isempty(v) ? "-" : join(v, ","), 9), rpad(pairs, 16),
                rpad(m.s, 6), rpad(m.T, 5), rpad(tau, 14), w)
    end
    members = [m.p.radix for m in ms if !m.stopped]
    println("membership of $(fr(f)): radixes ", join(members, ","))

    cycles = std_cycles(f, radixes)
    if cycles === nothing
        println("std_node not found -- no cross-check")
    else
        same = length(cycles) == length(ms) && all(cycles[i] == vortex(ms[i].p) for i in eachindex(ms))
        println("cross-check with std_node cycle_remainders: ",
                same ? "identical in all $(length(ms)) radixes" : "DIFFERENT")
    end
end

function main(steps::Int)
    mkpath(OUT)
    fractions = [1//3, 2//3, 1//6]
    radixes = collect(2:10)
    open(joinpath(OUT, "radix.log"), "w") do log
        for f in fractions
            ms = [Membership(f, project(f, r)) for r in radixes]
            foreach(m -> flow!(m, steps, log), ms)
            report(f, ms, radixes)
        end
        println(log, "END")
    end
    println("\nsteps per membership: $steps    log: $(joinpath(OUT, "radix.log"))")
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(isempty(ARGS) ? 24 : parse(Int, ARGS[1]))
end

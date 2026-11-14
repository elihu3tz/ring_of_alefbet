# possibilities.jl -- the reg/rem logic with no numbers at all.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# [T] the logic forces you to hold several possibilities until resolution; a possibility
#     closes only through feedback -- and the feedback comes from renormalization.
#     That is why memory is a necessity here.
# [T] the logic is formulated without numbers; the ratios were only an aid.
# [T] pin the ticks to UTC time: then nothing has to be remembered by itself -- only let
#     the information in the computer flow. No byte counting: division by relations only.
# [T] there is structure, and also PHASE, which completes equivalence: structure alone
#     is not flexible enough to keep continuity.
#
# Terms are names; relations are equivalences. Nothing is decided.
#   structure: the stated equivalences and the parts (whole -> small, big)
#   phase:     the role a term has in a renormalized group (max or min). A term can be
#              min in its parent's group and max in its own -- its phase turns as it flows.
# A possibility closes when structure feeds back (a chain derives it), or when phase does
# (both sides share a phase) -- phase closes it without forcing a structural binding.
#
# Run:  julia possibilities.jl [ticks]      (default 3; one tick per UTC second)

using Dates

struct Edge
    a::String
    b::String
    why::String
end

mutable struct Possibility
    a::String
    b::String
    meaning::String
    born::String                    # UTC
    closed::String                  # UTC when feedback closed it ("" = held)
    how::String
end

mutable struct Logic
    edges::Vector{Edge}
    parts::Dict{String,Tuple{String,String}}   # whole => (small, big)
    phase::Dict{String,Symbol}                 # term => its CURRENT role (:max or :min)
    held::Vector{Possibility}
    bugs::Vector{String}            # memory, never closed
end
Logic() = Logic(Edge[], Dict(), Dict(), Possibility[], String[])

# [T] the engine is digital time: one tick per UTC second, read from the clock.
function utc_tick()
    t = now(UTC)
    sleep(1 - millisecond(t) / 1000)
    return Dates.format(now(UTC), "HH:MM:SS")
end

# ---------------------------------------------------------------- structure
function chain(L::Logic, from::String, to::String; extra::Vector{Edge}=Edge[])
    from == to && return [from]
    es = vcat(L.edges, extra)
    prev = Dict{String,Tuple{String,String}}(from => ("", ""))
    queue = [from]
    while !isempty(queue)
        x = popfirst!(queue)
        for e in es, (p, q) in ((e.a, e.b), (e.b, e.a))
            p == x && !haskey(prev, q) || continue
            prev[q] = (x, e.why)
            q == to && @goto found
            push!(queue, q)
        end
    end
    return String[]
    @label found
    path, x = String[], to
    while x != from
        p, why = prev[x]
        pushfirst!(path, "$p = $x  [$why]")
        x = p
    end
    return path
end

class(L::Logic, x::String) =
    [y for y in union([x], [e.a for e in L.edges], [e.b for e in L.edges]) if !isempty(chain(L, x, y))]

# ---------------------------------------------------------------- phase
# the phase turns: a term is min in its parent's group until its own group forms, then max.
phase_of(L::Logic, x::String) = Set(L.phase[y] for y in class(L, x) if haskey(L.phase, y))

# what a relation would bind in structure, if it held -- recorded, not decided
function would_bind(L::Logic, p::Possibility)
    extra = [Edge(p.a, p.b, p.meaning)]
    out = String[]
    for (w, (s, b)) in L.parts
        !isempty(chain(L, w, s; extra)) && isempty(chain(L, w, s)) &&
            push!(out, "$w = its own part $s  -> $b is min (no 0)")
        !isempty(chain(L, s, b; extra)) && isempty(chain(L, s, b)) &&
            push!(out, "$s = $b  -> the parts mirror each other: 1/2, binary")
    end
    return out
end

# ---------------------------------------------------------------- the logic
function unfold!(L::Logic, reg::String, rem::String, stamp::String)
    s, b = "$reg(s)", "$reg(b)"
    L.parts[reg] = (s, b)                               # [T] reg splits; rem stays whole
    remb = "rem($b)"
    push!(L.edges, Edge(remb, s, "nesting"))            # [T] rem(reg(b)) = reg(s)
    push!(L.held, Possibility(rem, b, "balance: reg(s) in the middle", stamp, "", ""))
    push!(L.held, Possibility(rem, s, "mirror of the balance", stamp, "", ""))
    return s, remb
end

# [T] renormalization: each group, by its own min and max, at every moment.
# [OPEN] at a group's own resolution its min sinks to the floor: whole ~ big part.
function renormalize!(L::Logic, stamp::String)
    for (w, (s, b)) in L.parts
        L.phase[s] = :min
        any(e -> e.a == w && e.b == b, L.edges) ||
            push!(L.edges, Edge(w, b, "renormalization $stamp: $s is min here"))
    end
    for w in keys(L.parts)
        L.phase[w] = :max                   # a group of its own: the phase has turned
    end
end

function feedback!(L::Logic, stamp::String)
    for p in L.held
        isempty(p.closed) || continue
        c = chain(L, p.a, p.b)
        if !isempty(c)
            p.closed, p.how = stamp, "structure: " * join(c, "; ")
            continue
        end
        shared = intersect(phase_of(L, p.a), phase_of(L, p.b))
        if !isempty(shared)
            p.closed, p.how = stamp, "phase: both $(join(string.(collect(shared)), ", "))"
        end
    end
end

function main(ticks::Int)
    L = Logic()
    stamp = utc_tick()
    push!(L.edges, Edge("reg", "rem", "equilibrium, and a collision"))
    push!(L.bugs, "reg = rem  [$stamp]")
    reg, rem = "reg", "rem"
    for t in 1:ticks
        if t > 1
            stamp = utc_tick()
            push!(L.bugs, "$reg = $rem  [$stamp]  (derived: nesting)")
        end
        reg, rem = unfold!(L, reg, rem, stamp)
        renormalize!(L, stamp)
        feedback!(L, stamp)
        println("$stamp UTC  phases: ", join(["$x=$ph" for (x, ph) in sort(collect(L.phase); by = first)], "  "))
    end

    println("\npossibilities:")
    for p in L.held
        println("  ", p.a, " = ", p.b, "   -- ", p.meaning, "   [born ", p.born, "]")
        if isempty(p.closed)
            println("      held")
            foreach(x -> println("      would bind in structure: ", x), would_bind(L, p))
        else
            println("      closed ", p.closed, " by ", p.how)
        end
    end
    println("\nbugs (memory, never closed):")
    foreach(b -> println("  ", b), L.bugs)
end

main(isempty(ARGS) ? 3 : parse(Int, ARGS[1]))

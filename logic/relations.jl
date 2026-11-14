# relations.jl -- the base logic as functions, not numbers.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# [T] everything is functions: numbers are normalization, not renormalization.
# [T] each group is renormalized by its own min and max at every moment.
#     that is the feedback: the division made anew each time, which smooths continuity.
#     like resolution -- but the goal here is conservation.
#
# So a component is not stored as a value. It is stored as its position inside its
# group, given by a function built from the group's min and max at that moment.
# Between two moments, the change of a group is itself a function.
#
# [T] there is no 0, only min. No element is 0.
# [T] 1 exists: it is the relation of full equivalence, the inverse complement.
# [T] 2 and 1/2 do not exist -- they are a bug. Binary is an incompleteness here:
#     it cuts the continuity. (It will have a role later.)
# [T] each sample is a point on the way to a continuous function; derive between points.
#     numbers are nothing in themselves: the derivative of a number is 0.
# [T] linearity is not a structural axiom -- it is a result of equilibrium.

const BINARY_BUGS = String[]        # every 2 or 1/2 met -- kept, never closed
is_binary(r::Rational) = r == 2//1 || r == 1//2

# landmarks the ratios between derivatives are compared with
const LANDMARKS = ["1/6" => 1/6, "1/3" => 1/3, "2/3" => 2/3, "1" => 1.0, "e" => ℯ, "π" => π]
#
# Run:  julia relations.jl [tolerance]      (default 0.05)

include("flow.jl")           # read_snapshot, analyze, magnitude, decimal_digits, fr, SNAPDIR

# The renormalization of one group at one moment: a function, built from min and max.
function renormalizer(values::Dict{String,Int}, group::Vector{String})
    lo = minimum(values[n] for n in group)
    hi = maximum(values[n] for n in group)
    hi == lo && return nothing                  # no range: the group has one level only
    return x -> (x - lo) // (hi - lo)
end

label(p::Rational) = p == 0 ? "min" : p == 1 ? "max" : fr(p)

# Groups at one moment: by order of magnitude, and the islands of the memberships.
function groups_at(snap, tol)
    loaded = filter(c -> !c.deferred, snap)
    total = sum(c.units for c in loaded)
    orders = Dict{Int,Vector{String}}()
    for c in loaded
        m = magnitude(decimal_digits(c.units // total, DIGITS))
        push!(get!(orders, m, String[]), c.name)
    end
    named = ["order 10^-$m" => sort(g) for (m, g) in orders if length(g) > 1]
    _, isl = analyze(snap, tol)
    append!(named, ["island $i" => g for (i, g) in enumerate(isl)])
    return sort(named; by = first)
end

# [T] the feedback: how a group's positions moved from one moment to the next.
# If every inner member moved by the same factor, the whole change is ONE function.
function transition(before::Dict{String,Rational{Int}}, after::Dict{String,Rational{Int}})
    inner = [n for n in keys(after) if haskey(before, n) &&
             0 < before[n] < 1 && 0 < after[n] < 1]
    isempty(inner) && return "endpoints only (min, max) -- conserved"
    factors = unique([after[n] // before[n] for n in inner])
    if length(factors) == 1
        f = factors[1]
        f == 1 && return "x -> x   (conserved)"
        is_binary(f) && push!(BINARY_BUGS, "feedback factor $(fr(f))")
        length(inner) == 1 && return "x -> x * $(fr(f))   (one inner member)"
        return "x -> x * $(fr(f))   one function for all $(length(inner)) inner members " *
               "-> their relations to each other are conserved"
    end
    return "no single function: " * join(["$n x$(fr(after[n] // before[n]))" for n in inner], ", ")
end

function main_relations(tol::Real)
    tol = exact_tol(tol)
    files = sort(filter(f -> endswith(f, ".txt"), readdir(SNAPDIR; join=true)))
    snaps = [read_snapshot(f) for f in files]
    previous = Dict{String,Tuple{Vector{String},Dict{String,Rational{Int}}}}()
    for (k, snap) in enumerate(snaps)
        values = Dict(c.name => c.units for c in snap if !c.deferred)
        println("\n== T=$k ==")
        current = Dict{String,Tuple{Vector{String},Dict{String,Rational{Int}}}}()
        for (gname, group) in groups_at(snap, tol)
            f = renormalizer(values, group)
            f === nothing && continue
            pos = Dict(n => f(values[n]) for n in group)
            current[gname] = (group, pos)
            inner = [n for n in group if 0 < pos[n] < 1]
            for a in inner, b in inner
                a < b && is_binary(pos[a] // pos[b]) &&
                    push!(BINARY_BUGS, "T=$k $gname: $a / $b = $(fr(pos[a] // pos[b]))")
            end
            ordered = sort(group; by = n -> pos[n])
            println("  ", rpad(gname, 15), join(["$n=$(label(pos[n]))" for n in ordered], "  "))
            if haskey(previous, gname)
                g0, pos0 = previous[gname]
                if Set(g0) == Set(group)
                    println("  ", " "^15, "feedback from T=$(k - 1): ", transition(pos0, pos))
                else
                    println("  ", " "^15, "regrouped since T=$(k - 1): ",
                            join(["+$n" for n in setdiff(group, g0)], " "), " ",
                            join(["-$n" for n in setdiff(g0, group)], " "))
                end
            end
        end
        previous = current
    end

    println("\n== between the samples: derivatives ==")
    names = [c.name for c in snaps[end] if !c.deferred]
    vals = [Dict(c.name => c.units for c in s if !c.deferred) for s in snaps]
    numbers = String[]
    for n in names
        d1 = [vals[k][n] - vals[k-1][n] for k in 2:length(vals)]
        if all(==(0), d1)
            push!(numbers, n)
            continue
        end
        d2 = [d1[k] - d1[k-1] for k in 2:length(d1)]
        println("  ", n, "   d1: ", join(signedk.(d1), " "), "   d2: ", join(signedk.(d2), " "))
        for k in 2:length(d1)
            d1[k-1] == 0 && continue
            r = d1[k] // d1[k-1]
            name, val = argmin(l -> abs(l.second - Float64(r)) / l.second, LANDMARKS)
            off = abs(val - Float64(r)) / val
            is_binary(r) && push!(BINARY_BUGS, "$n: d1 ratio $(fr(r))")
            println("    d1 T=$(k+1)/T=$k = $(fr(r))", off <= 0.02 ? "   ~ $name ($(pct(off)))" : "")
        end
    end
    println("  derivative 0 -- numbers, not functions: ", join(numbers, ", "))

    println("\n== binary bugs (2, 1/2) in memory ==")
    isempty(BINARY_BUGS) ? println("  none met") : foreach(b -> println("  ", b), BINARY_BUGS)
end

if abspath(PROGRAM_FILE) == @__FILE__
    main_relations(isempty(ARGS) ? 0.05 : parse(Float64, ARGS[1]))
end

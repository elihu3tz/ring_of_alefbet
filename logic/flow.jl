# flow.jl -- groups, sparse memory and renormalization over the snapshot history.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# [T] the logic is relative and scalable, so manage groups.
# [T] it depends on where the counting started and what the state is now;
#     from that you can even predict the future a little. It grows, linearly.
# [T] memory explodes if it is not managed: no byte counting --
#     sparse, and renormalization at every moment.
# [T] decimals: use up to 30 digits after the point and count what is missing too --
#     it works as the inverse complement. The order of magnitude after the point
#     is more interesting than the value.
#
# Run:  julia flow.jl [tolerance]      (default 0.05)

include("fit.jl")            # read_snapshot, analyze, islands, fr, SNAPDIR, LOGDIR, kfmt, signedk

const DIGITS = 30

# ---------------------------------------------------------------- 30 digits + what is missing
function decimal_digits(x::Rational, n::Int)            # the first n digits after the point
    r, den = mod(big(numerator(x)), big(denominator(x))), big(denominator(x))
    io = IOBuffer()
    for _ in 1:n
        d, r = divrem(r * 10, den)
        print(io, d)
    end
    return String(take!(io))
end

complement_digits(s::String) = map(c -> '0' + (9 - (c - '0')), s)    # 9 - d, digit by digit

# the order of magnitude: the position of the first non-zero digit (the value is ~10^-order)
magnitude(s::String) = something(findfirst(!=('0'), s), 0)

digits_value(s::String) = parse(BigInt, s) // big(10)^length(s)

# ---------------------------------------------------------------- groups over time
function compare_groups(now::Vector{Vector{String}}, before::Vector{Vector{String}})
    out = String[]
    for g in now
        overlap = [length(intersect(g, p)) for p in before]
        if isempty(overlap) || maximum(overlap) == 0
            push!(out, "NEW {$(join(g, ", "))}")
        else
            p = before[argmax(overlap)]
            if Set(p) == Set(g)
                push!(out, "SAME {$(join(g, ", "))}")
            else
                plus, minus = setdiff(g, p), setdiff(p, g)
                push!(out, "CHANGED {$(join(g, ", "))}" *
                           (isempty(plus) ? "" : "  +" * join(plus, ", +")) *
                           (isempty(minus) ? "" : "  -" * join(minus, ", -")))
            end
        end
    end
    for p in before
        all(g -> isempty(intersect(g, p)), now) && push!(out, "GONE {$(join(p, ", "))}")
    end
    return out
end

function main_flow(tol::Real)
    tol = exact_tol(tol)
    files = sort(filter(f -> endswith(f, ".txt"), readdir(SNAPDIR; join=true)))
    snaps = [filter(c -> !c.deferred, read_snapshot(f)) for f in files]
    K = length(snaps)
    names = [c.name for c in snaps[end]]
    units = [Dict(c.name => c.units for c in s) for s in snaps]
    total = sum(c.units for c in snaps[end])
    println("snapshots: $K   origin T=1   now T=$K")

    # ------------------------------------------------ sparse memory
    println("\n== sparse memory: the origin, then only what changed ==")
    deltas = Tuple{Int,String,Int}[]
    for k in 2:K, n in names
        d = units[k][n] - units[k-1][n]
        d != 0 && push!(deltas, (k, n, d))
    end
    for (k, n, d) in deltas
        println("  T=$k  ", rpad(n, 25), signedk(d))
    end
    dense, sparse = K * length(names), length(names) + length(deltas)
    println("  stored: $sparse entries (origin $(length(names)) + changes $(length(deltas)))",
            "  instead of $dense dense")
    for k in 2:K
        moved = sum(abs(d) for (kk, _, d) in deltas if kk == k; init=0)
        net = sum(d for (kk, _, d) in deltas if kk == k; init=0)
        println("  T=$k: moved $(moved / 20)k between components, net $(net / 10)k")
    end

    # ------------------------------------------------ renormalization now
    println("\n== renormalized at T=$K: share in $DIGITS digits, what is missing, order ==")
    exact = true
    for n in names
        sh = units[K][n] // total
        s = decimal_digits(sh, DIGITS)
        c = complement_digits(s)
        exact &= big(sh) + digits_value(c) + big(1) // big(10)^DIGITS == 1
        grow = units[K][n] // units[1][n]
        println("  ", rpad(n, 25), "10^-", rpad(magnitude(s), 3), "0.", s, "   missing 0.", c,
                "   x", fr(grow), " since origin")
    end
    println("  share + missing + 10^-$DIGITS = 1 for every component: ", exact ? "yes" : "NO")

    println("\n== groups by order of magnitude ==")
    orders = Dict{Int,Vector{String}}()
    for n in names
        push!(get!(orders, magnitude(decimal_digits(units[K][n] // total, DIGITS)), String[]), n)
    end
    for m in sort(collect(keys(orders)))
        println("  10^-$m: ", join(orders[m], ", "))
    end

    # [T] linearity is a real result -- of equilibrium -- but it is not derived from:
    #     it carries no meaning beyond an indication of time, and brings little information.
    #     (The linear prediction that was here was removed.)
    println("\n== time indication ==\n  T=$K moments since the origin")

    # ------------------------------------------------ groups over time
    println("\n== groups over time (islands at $(round(Int, tol * 100))%) ==")
    mkpath(LOGDIR)
    before = Vector{String}[]
    open(joinpath(LOGDIR, "groups.log"), "w") do io
        for k in 1:K
            _, isl = analyze(snaps[k], tol)
            events = compare_groups(isl, before)
            println(io, "T=$k\t", join(events, "\t"))
            println("  T=$k")
            foreach(e -> println("    ", e), events)
            before = isl
        end
    end
    println("  group log: $(joinpath(LOGDIR, "groups.log"))")
end

if abspath(PROGRAM_FILE) == @__FILE__
    main_flow(isempty(ARGS) ? 0.05 : parse(Float64, ARGS[1]))
end

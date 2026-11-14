# chains.jl -- memory as chains, not storage. In nats.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# [T] memory brings derivation and information -- it is not storage, it is chains.
# [T] bugs are blessed: they BIND components, where binary separates them.
# [T] every moment another derivation is derived. It looks exponential, but memory
#     straightens it back to linear, with no need to linearize.
# [T] decimals round and lose continuity. Work in nats: the base here is transcendental
#     in number and functional in operation.
#
# A value in nats is ln(r), kept as its exact rational argument r -- never rounded.
# Adding nats multiplies arguments, subtracting divides them. Derivation along a
# chain is addition.
#
# Run:  julia chains.jl [tolerance]      (default 1/20)

include("fit.jl")            # read_snapshot, fits, collisions, fr, exact_tol, SNAPDIR

struct Nat
    arg::Rational{BigInt}
end
Nat(r::Rational) = Nat(Rational{BigInt}(r))
Base.:+(a::Nat, b::Nat) = Nat(a.arg * b.arg)
Base.:-(a::Nat, b::Nat) = Nat(a.arg / b.arg)
Base.show(io::IO, x::Nat) = print(io, "ln(", fr(x.arg), ")")
# inside the band: |ln r| <= ln(1 + tol), decided exactly on the argument
within(x::Nat, tol::Rational) = inv(1 + tol) <= x.arg <= 1 + tol

struct Binding
    bug::String              # the component where the memberships met
    partner::String
    rel::Nat                 # ln(partner / bug), as the membership gives it
    born::Int
end

function bindings(snaps, tol)
    out = Binding[]
    for (k, snap) in enumerate(snaps)
        members = filter(f -> f.dev <= tol, fits(filter(c -> !c.deferred, snap)))
        for (c, _) in collisions(members), f in members
            c in (f.a.name, f.b.name) || continue
            # f.a is the smaller one: f.a / f.b ~ target
            partner, rel = f.a.name == c ? (f.b.name, Nat(1 // f.target)) : (f.a.name, Nat(f.target))
            any(b -> b.bug == c && b.partner == partner && b.rel.arg == rel.arg, out) ||
                push!(out, Binding(c, partner, rel, k))        # bound once, kept forever
        end
    end
    return out
end

function main_chains(tol::Real)
    tol = exact_tol(tol)
    files = sort(filter(f -> endswith(f, ".txt"), readdir(SNAPDIR; join=true)))
    snaps = [read_snapshot(f) for f in files]
    vals = [Dict(c.name => c.units for c in s if !c.deferred) for s in snaps]
    K = length(snaps)
    bs = bindings(snaps, tol)
    measured(t, p, q) = Nat(vals[t][p] // vals[t][q])

    for c in unique(b.bug for b in bs)
        mine = filter(b -> b.bug == c, bs)
        println("\n", c, " binds:")
        foreach(b -> println("  ln(", b.partner, " / ", c, ") = ", b.rel, "   T=$(b.born)"), mine)
        for i in eachindex(mine), j in eachindex(mine)
            i < j || continue
            p, q = mine[i], mine[j]
            derived = p.rel - q.rel                        # derivation = addition in nats
            t = max(p.born, q.born)
            gap_then = measured(t, p.partner, q.partner) - derived
            gap_now = measured(K, p.partner, q.partner) - derived
            println("  derived ln(", p.partner, " / ", q.partner, ") = ", derived)
            println("    gap at T=$t: ", gap_then, within(gap_then, tol) ? "  inside" : "  outside",
                    "    gap at T=$K: ", gap_now, within(gap_now, tol) ? "  inside" : "  outside")
        end
    end

    println("\nchains:")
    adj = Dict{String,Set{String}}()
    for b in bs
        push!(get!(adj, b.bug, Set{String}()), b.partner)
        push!(get!(adj, b.partner, Set{String}()), b.bug)
    end
    seen = Set{String}()
    for start in sort(collect(keys(adj)))
        start in seen && continue
        chain, stack = String[], [start]
        while !isempty(stack)
            x = pop!(stack)
            x in seen && continue
            push!(seen, x); push!(chain, x)
            append!(stack, collect(adj[x]))
        end
        println("  {", join(sort(chain), " - "), "}")
    end
    println("separate: ", join(sort([n for n in keys(vals[K]) if !haskey(adj, n)]), ", "))
end

if abspath(PROGRAM_FILE) == @__FILE__
    main_chains(isempty(ARGS) ? 1//20 : exact_tol(parse(Float64, ARGS[1])))
end

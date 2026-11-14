# fit.jl -- the logics, fitted to the shares of information flowing through a context window.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# Input: snapshots/*.txt, one per moment, lines "name = value in k tokens".
#        Names ending in "(deferred)" are listed but not loaded into the window.
# Run:   julia fit.jl [tolerance]      (default 0.05 = 5%)

include("truth.jl")          # World, ask!, tick!, decide!  (+ radix.jl: project, fr)

const SNAPDIR = joinpath(@__DIR__, "snapshots")
const TARGETS = [1//6, 1//3, 2//3]          # [T] the ratios that force asymmetry

struct Component
    name::String
    units::Int              # in 0.1k tokens, exactly as displayed
    deferred::Bool
end

function read_snapshot(path::String)
    comps = Component[]
    for line in eachline(path)
        s = strip(line)
        (isempty(s) || startswith(s, "#")) && continue
        name, val = strip.(split(s, "="; limit=2))
        push!(comps, Component(String(name), round(Int, parse(Float64, val) * 10),
                               endswith(name, "(deferred)")))
    end
    return comps
end

# ---------------------------------------------------------------- memberships by ratio
struct Fit
    a::Component
    b::Component
    ratio::Rational{Int}
    target::Rational{Int}
    dev::Rational{Int}      # relative distance from the target -- exact, never rounded
    in_rounding::Bool       # the target is inside what the display rounding allows
end

function fits(comps::Vector{Component})
    out = Fit[]
    for a in comps, b in comps
        a.units >= b.units && continue                     # smaller over larger
        r = a.units // b.units
        t = argmin(t -> abs(r - t) / t, TARGETS)
        dev = abs(r - t) / t
        lo = (a.units - 1//2) / (b.units + 1//2)
        hi = (a.units + 1//2) / (b.units - 1//2)
        push!(out, Fit(a, b, r, t, dev, lo <= t <= hi))
    end
    return sort(out; by = f -> f.dev)
end

# [T] members that keep the logic form small islands.
function islands(members::Vector{Fit})
    parent = Dict{String,String}()
    function root(x)
        p = get!(parent, x, x)
        p == x && return x
        r = root(p)
        parent[x] = r
        return r
    end
    for f in members
        ra, rb = root(f.a.name), root(f.b.name)
        ra != rb && (parent[ra] = rb)
    end
    groups = Dict{String,Vector{String}}()
    for x in collect(keys(parent))
        push!(get!(groups, root(x), String[]), x)
    end
    return [sort(g) for g in values(groups) if length(g) > 1]
end

# [T] a membership evolves until it meets another one.
# [OPEN] the meeting is a bug: a component that belongs to two different ratios at once.
function collisions(members::Vector{Fit})
    seen = Dict{String,Set{Rational{Int}}}()
    for f in members, c in (f.a.name, f.b.name)
        push!(get!(seen, c, Set{Rational{Int}}()), f.target)
    end
    return sort([c => sort(collect(ts)) for (c, ts) in seen if length(ts) > 1]; by = first)
end

pct(x) = string(round(Float64(x) * 100; digits=1), "%")     # display only

# [T] decimals round and lose continuity, so tolerances are exact rationals (0.05 -> 1/20).
exact_tol(t::Real) = t isa Rational ? t : rationalize(Int, t)

# ---------------------------------------------------------------- bug memory
# [T] a bug is never closed: bugs are the memory. Once a meeting happened, its bug
#     stays forever. Meeting again does not create a new bug -- it adds to the same one.
mutable struct BugMem
    component::String
    targets::Vector{Rational{Int}}
    born::Int
    met::Vector{Int}            # every moment this meeting happened
end

function bug_memory(snaps, tol::Real)
    mem = BugMem[]
    for (k, snap) in enumerate(snaps)
        members = filter(f -> f.dev <= tol, fits(filter(c -> !c.deferred, snap)))
        for (c, ts) in collisions(members)
            i = findfirst(b -> b.component == c && b.targets == ts, mem)
            i === nothing ? push!(mem, BugMem(c, ts, k, [k])) : push!(mem[i].met, k)
        end
    end
    return mem
end

bugname(b::BugMem) = "$(join(fr.(b.targets), "+")) (born T=$(b.born))"

# ---------------------------------------------------------------- per-component log + console.log
# [T] every datum that has a log and a console.log is a blessing: information to collect
#     and derive from. Each component writes its own log, rebuilt from the snapshot history.
const LOGDIR = joinpath(@__DIR__, "out", "logs")

safe(name) = strip(replace(name, r"[^A-Za-z0-9]+" => "_"), '_')
kfmt(units) = string(units / 10, "k")
signedk(d) = d >= 0 ? "+$(d / 10)k" : "$(d / 10)k"

function analyze(comps::Vector{Component}, tol::Real)
    members = filter(f -> f.dev <= tol, fits(filter(c -> !c.deferred, comps)))
    return members, islands(members)
end

targets_of(name, members) =
    sort(unique([f.target for f in members if name in (f.a.name, f.b.name)]))
island_of(name, isl) = (i = findfirst(g -> name in g, isl); i === nothing ? String[] : isl[i])

function component_logs(snaps, files, tol, hist::Dict{String,Vector{Value}})
    mkpath(LOGDIR)
    names = [c.name for c in snaps[end] if !c.deferred]
    prev_units = Dict{String,Int}()
    prev_targets = Dict{String,Vector{Rational{Int}}}()
    held = Dict{String,Vector{String}}()            # bugs each component holds -- only ever grows
    for (k, snap) in enumerate(snaps)
        members, isl = analyze(snap, tol)
        total = sum(c.units for c in snap if !c.deferred)
        snapname = splitext(basename(files[k]))[1]
        for c in snap
            c.deferred && continue
            n, u = c.name, c.units
            sh = u // total
            ts = targets_of(n, members)
            events = String[]
            old = get(prev_targets, n, Rational{Int}[])
            foreach(t -> push!(events, "JOIN $(fr(t))"), setdiff(ts, old))
            foreach(t -> push!(events, "LEAVE $(fr(t))"), setdiff(old, ts))
            mine = get!(held, n, String[])
            if length(ts) > 1
                key = join(fr.(ts), "+")
                if any(startswith(b, key * " ") for b in mine)
                    push!(events, "BUG MET AGAIN ($key)")
                else
                    push!(mine, "$key (born T=$k)")
                    push!(events, "BUG BORN ($key)")
                end
            end
            h = hist[n]
            hindsight = k > 1 ? "T=$(k - 1) grows? = $(h[k - 1])" : "-"
            delta = haskey(prev_units, n) ? signedk(u - prev_units[n]) : "-"

            # log: one line per snapshot, key=value, appended in time order
            open(joinpath(LOGDIR, safe(n) * ".log"), k == 1 ? "w" : "a") do io
                println(io, join(["T=$k", "snapshot=$snapname", "units=$(kfmt(u))",
                                  "delta=$delta", "share=$(fr(sh))", "complement=$(fr(1 - sh))",
                                  # at the moment it is asked, the answer is always UNDEFINED;
                                  # it is written only on the next line, in hindsight
                                  "hindsight=[$hindsight]", "asked=[T=$k grows? = $(UNDEFINED)]",
                                  "targets=$(isempty(ts) ? "-" : join(fr.(ts), ","))",
                                  "island=$(join(island_of(n, isl), ","))",
                                  "bugs_held=$(isempty(mine) ? "-" : join(mine, ";"))",
                                  "events=$(isempty(events) ? "-" : join(events, ";"))"], "\t"))
            end
            # console.log: what changed, when there is something to say
            if k > 1 && (delta != "+0.0k" || !isempty(events))
                println("  console.log [$n] T=$k  $(kfmt(prev_units[n])) -> $(kfmt(u)) ($delta)  ",
                        "$hindsight", isempty(events) ? "" : "  " * join(events, "; "),
                        isempty(mine) ? "" : "  | bugs held: " * join(mine, "; "))
            end
            prev_units[n] = u
            prev_targets[n] = ts
        end
    end
    println("  logs: $(LOGDIR)  ($(length(names)) components)")
end

function main(tol::Real)
    tol = exact_tol(tol)
    files = sort(filter(f -> endswith(f, ".txt"), readdir(SNAPDIR; join=true)))
    isempty(files) && error("no snapshots in $SNAPDIR")
    snaps = [read_snapshot(f) for f in files]
    comps = snaps[end]
    loaded = filter(c -> !c.deferred, comps)
    deferred = filter(c -> c.deferred, comps)
    total = sum(c.units for c in loaded)
    println("snapshot $(basename(files[end]))  ($(length(files)) in total)")

    # [T] conservation of mass/energy in the system
    println("\n== conservation ==")
    shares = [c.units // total for c in loaded]
    println("  sum of the loaded shares = ", fr(sum(shares)), "   (window $(total / 10)k)")
    isempty(deferred) ||
        println("  listed, not loaded (outside the sum): ",
                join(["$(c.name) $(c.units / 10)k" for c in deferred], ", "))

    # [T] every component has an inverse complement, which fixes the reference
    println("\n== share | inverse complement | radixes (2-10) where its flow stops ==")
    for (c, sh) in zip(loaded, shares)
        stops = [r for r in 2:10 if project(sh, r).tail == 0]
        println("  ", rpad(c.name, 25), rpad(fr(sh), 13), rpad(fr(1 - sh), 13),
                isempty(stops) ? "none" : join(stops, ","))
    end

    all_fits = fits(loaded)
    println("\n== memberships as the tolerance opens ==")
    for t in (1//100, 1//50, 1//20, 1//10)
        m = filter(f -> f.dev <= t, all_fits)
        println("  ", rpad(pct(t), 6), rpad("$(length(m)) member pairs", 18),
                rpad("$(length(islands(m))) islands", 12),
                rpad("$(length(collisions(m))) meetings now", 18),
                "$(length(bug_memory(snaps, t))) bugs in memory")
    end

    members = filter(f -> f.dev <= tol, all_fits)
    println("\n== member pairs at $(pct(tol)) ==")
    isempty(members) && println("  none")
    for f in members
        println("  ", rpad("$(f.a.name) / $(f.b.name)", 46),
                rpad(string(round(Float64(f.ratio); digits=4)), 8), "~ ", rpad(fr(f.target), 5),
                "off ", rpad(pct(f.dev), 6), f.in_rounding ? "  inside display rounding" : "")
    end
    println("\n== islands ==")
    isl = islands(members)
    isempty(isl) && println("  none")
    foreach(g -> println("  {", join(g, ", "), "}"), isl)
    println("\n== bug memory: every meeting of two memberships, never closed ==")
    mem = bug_memory(snaps, tol)
    isempty(mem) && println("  none")
    for b in mem
        println("  ", rpad(b.component, 25), rpad(bugname(b), 22), "met at T=", join(b.met, ","))
    end

    # [T] truth is decided only in hindsight -- here, when the next snapshot arrives
    println("\n== truth in time: does each component grow by the next snapshot? ==")
    w = World()
    pending = Dict{String,Judgment}()
    for (k, snap) in enumerate(snaps)
        tick!(w)
        if k > 1
            before = Dict(c.name => c.units for c in snaps[k-1])
            after = Dict(c.name => c.units for c in snap)
            for (name, j) in pending
                haskey(after, name) && decide!(w, j, after[name] > before[name])
            end
        end
        pending = Dict(c.name => ask!(w, "$(c.name) grows?") for c in snap if !c.deferred)
    end
    for c in loaded
        hist = [j.value for j in w.judgments if j.question == "$(c.name) grows?"]
        println("  ", rpad(c.name, 25), join(string.(hist), " -> "))
    end
    println("  paths: $(length(w.paths)) spawned, $(count(p -> p.realized, w.paths)) realized")

    println("\n== component logs ==")
    hist = Dict(c.name => [j.value for j in w.judgments if j.question == "$(c.name) grows?"]
                for c in loaded)
    component_logs(snaps, files, tol, hist)
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(isempty(ARGS) ? 0.05 : parse(Float64, ARGS[1]))
end

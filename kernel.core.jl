# core.jl -- the computer, in one file. No decisions, no layers.
#
#   reg = rem: equilibrium, and a collision -> a bug -> memory, never closed
#   so it splits: rem stays whole, reg -> reg(s), reg(b)
#   if rem = reg(b), reg(s) balances in the middle       (held)
#   mirror: rem = reg(s)                                  (held)
#   rem(reg(b)) = reg(s): nesting -- and it continues
#   every possibility has a path: ALL runtimes run, and they are stored
#   renormalization: every class is renormalized by its own min and max -- the whole is
#     max, its small part min, and at its own resolution the whole and its big part are one
#   phase completes equivalence: a part is min in its parent's group, max in its own
#   memory: a DAG in the git envelope -- a split is a branch, a closure is a merge;
#     every cell is the empty blob
#
#   each moment:  COVER -> STEP -> (calculation, only after, and maybe not needed)
#     cover: read what was added to the memory since the last cover -- only additions,
#            time only grows, nothing is walked back. Resolution rises every moment.
#            What the memory closes becomes a merge with where it was born.
#     step:  every runtime runs from the covered state.
#   the engine is UTC time
#
# Run:  julia core.jl [ticks]      (default 6)

using Dates, SparseArrays
include("rewire.jl")                                   # rewrite!: nothing is erased

# two centers, one diameter: rewire.jl is the base (the register), core.jl is the flow.
# library mode: the readings of the snapshots live in dynlib.so and load only when called.
library() = Base.include(Main, joinpath(@__DIR__, "dynlib.so"))

# not a number: the empty blob is whatever git answers for nothing
const EMPTY = Ref("")
empty_blob() = strip(read(pipeline(envgit(`hash-object -w --stdin`); stdin=IOBuffer(UInt8[])), String))
const RUN = Ref("")
utc_ms() = Dates.value(now(UTC)) - Dates.value(DateTime(1970))

const LOG = String[]
const TICKS = Int[]
const TAIL = Ref("")                                   # this run's origin: the other end of the diameter
# A second channel for the same lines. reg(s)(s)(b) is a chain of isolated tags, each one a
# two-way cut. In this channel each term is written as nesting, relative to the shallowest
# term on its line (@), so the two sides differ only by their depths. core.log is kept as is.
const TERM = r"reg((?:\([sb]\))*)"
function nest(line)
    terms = collect(eachmatch(TERM, line))
    isempty(terms) && return line
    base = minimum(t -> count("(s)", t.captures[1]), terms)
    replace(line, TERM => function (t)
        chain = t[4:end]
        x = foldl((a, _) -> "s($a)", 1:(count("(s)", chain) - base); init="@")
        endswith(chain, "(b)") ? "b($x)" : x
    end) * "      @ = reg nested $base deep"
end
console(line) =(println("  console.log  ", line); push!(LOG, line))

const COUNT = Dict("commits" => 0, "cells" => 0)       # counted as they happen

function commit!(names, parents, msg)
    names = vcat(names, "at $(utc_ms())")
    COUNT["commits"] += 1
    COUNT["cells"] += length(unique(names))
    tree = strip(read(pipeline(envgit(`mktree`);
                               stdin=IOBuffer(join(["100644 blob $(EMPTY[])\t$n\n" for n in sort(unique(names))]))), String))
    ps = reduce(vcat, [["-p", p] for p in unique(parents)]; init=String[])
    withenv("GIT_AUTHOR_NAME" => "core", "GIT_AUTHOR_EMAIL" => "core@std",
            "GIT_COMMITTER_NAME" => "core", "GIT_COMMITTER_EMAIL" => "core@std") do
        strip(read(envgit(`commit-tree $tree $ps -m $msg`), String))
    end
end

mutable struct Computer
    frontier::Vector{String}
    rem_of::Dict{String,String}
    commit::Dict{String,String}          # a runtime -> where it stands in the DAG
    stored::Vector{String}               # every runtime that ever opened
    head::String
    covered::String                      # the head at the last cover
    # what the cover has read so far (it only grows)
    parent::Dict{String,String}
    phase::Dict{String,Symbol}
    held::Vector{NTuple{4,String}}       # kind, a, b, born
    closed::Set{String}
end

root(c, x) = (p = get!(c.parent, x, x); p == x ? x : (c.parent[x] = root(c, p)))
join!(c, a, b) = (c.parent[root(c, a)] = root(c, b); nothing)
phase_of(c, x) = Set(c.phase[y] for y in keys(c.phase) if root(c, y) == root(c, x))
cells_of(h) = split(strip(read(envgit(`ls-tree --name-only $h`), String)), '\n')

# ---------------------------------------------------------------- cover
# every kind of cell reads itself into the covered state
const READ = Dict(
    "bug" => (c, rest, h) -> join!(c, split(rest, '=')...),
    "one" => (c, rest, h) -> join!(c, split(rest, '=')...),
    "split" => (c, rest, h) -> begin
        w, sb = split(rest, '=')
        s, b = split(sb, '+')
        join!(c, w, b)                                  # renormalization
        join!(c, "rem($b)", s)                          # nesting
        c.phase[w] = :max                               # its own group: max
        get!(c.phase, s, :min)                          # in its parent's group: min
    end,
    # a held cell is "kind a=b"; any other shape is still held: what is missing stays empty
    "held" => (c, rest, h) -> (k = split(rest, ' '; limit=2); q = split(get(k, 2, ""), '='; limit=2);
                               push!(c.held, (String(k[1]), String(q[1]), String(get(q, 2, "")), h))),
    "closed" => (c, rest, h) -> push!(c.closed, split(rest, ' '; limit=2)[2]))

# the relations that can close a held possibility -- feedback, not a decision
const RELATIONS = ["structure" => (c, a, b) -> root(c, a) == root(c, b),
                   "phase" => (c, a, b) -> !isempty(intersect(phase_of(c, a), phase_of(c, b)))]
const JUNCTION = Dict("structure" => "gitkeep", "phase" => "note")
const ACT = Dict("gitkeep" => (h, msg) -> nothing,                       # the cell is enough: it returns
                 "note" => (h, msg) -> withenv("GIT_AUTHOR_NAME" => "core", "GIT_AUTHOR_EMAIL" => "core@std",
                                               "GIT_COMMITTER_NAME" => "core", "GIT_COMMITTER_EMAIL" => "core@std") do
                     run(envgit(`notes --ref=wave add -f -m $msg $h`))  # the wave leaves, printed
                 end)

function cover!(c::Computer, stamp)
    range = c.covered == "" ? `$(c.head)` : `$(c.head) ^$(c.covered)`
    added = filter(!isempty, split(strip(read(envgit(`rev-list --reverse $range`), String)), '\n'))
    for h in added, n in cells_of(h)                    # oldest added -> newest
        kind, rest = (p = split(n, ' '; limit=2); (p[1], get(p, 2, "")))   # a one-word cell: its rest is empty
        get(READ, kind, (c, rest, h) -> nothing)(c, rest, h)   # each cell reads itself: no if-chain
    end
    open_ = filter(h -> !("$(h[1]) $(h[2])=$(h[3])" in c.closed), c.held)
    for (k, a, b, born) in open_                        # what the memory itself closes
        for how in [n for (n, holds) in RELATIONS if holds(c, a, b)][1:min(end, 1)]
            # the π junction: half a circle on, structure RETURNS (a gitkeep cell: the circle,
            # vertex) and phase GOES ON (a note: the wave, vortex) -- the relation chooses, not an if
            c.head = commit!(["closed $how $k $a=$b", "$(JUNCTION[how]) $k $a=$b"], [c.head, born],
                             "$stamp closed $how $k $a=$b")
            ACT[JUNCTION[how]](c.head, "$stamp $k $a=$b")
            push!(c.closed, "$k $a=$b")
            console("$stamp closed by $how ($(JUNCTION[how])): $k $a=$b")
            foreach(r -> endswith(r, "(s)") && (c.commit[r] = c.head), c.frontier)
        end
    end
    c.covered = c.head
    return length(added)
end

# ---------------------------------------------------------------- step
function step!(c::Computer, stamp)
    next = String[]
    for w in c.frontier                                 # every runtime runs
        rem = c.rem_of[w]
        whole = endswith(w, "(b)") ? chop(w; tail=3) : ""
        if !isempty(whole) && root(c, w) == root(c, whole)        # already one with its whole
            c.commit[w] = commit!(["bug $w=$rem", "one $w=$whole"], [c.commit[w]], "$stamp one $w=$whole")
            console("$stamp bug $w=$rem, one with $whole")
            continue
        end
        s, b = "$w(s)", "$w(b)"
        at = commit!(["bug $w=$rem", "split $w=$s+$b", "held balance $rem=$b", "held mirror $rem=$s"],
                     [c.commit[w], TAIL[]], "$stamp split $w")      # the head, with its tail
        console("$stamp bug $w=$rem, split into $s and $b")
        c.commit[s] = c.commit[b] = c.head = at
        c.rem_of[s], c.rem_of[b] = "rem($b)", rem
        push!(c.stored, "$s~$b")                       # one component and its inverse: one, not two
        push!(next, s, b)
    end
    c.frontier = next
end

# pay(load) = payload: everything counted in real time, step by step, with its first
# difference, read against functions of the step alone -- with NO constants.
# The only freedom is where the counting starts (a re-indexing of the step).
const BASIS = ["s" => s -> s, "s!" => s -> factorial(big(s)), "s²" => s -> s^2, "1/s" => s -> 1 // s]

function pay(load::Vector{Dict{String,Int}})
    S = length(load)
    payload = Tuple{String,Vector{Int},Vector{Int},String}[]
    for name in sort(collect(keys(load[1])))
        y = [l[name] for l in load]
        d = [y[k] - y[k-1] for k in 2:S]
        found = "with a constant"
        for (bn, f) in BASIS                           # no shift of the start: it was a constant
            if all(k -> y[k] == f(k), 1:S)
                found = bn
                break
            end
        end
        push!(payload, (name, y, d, found))
    end
    return payload
end

function main(ticks::Int, inputs=String[])
    RUN[] = Dates.format(now(UTC), "yyyymmddTHHMMSS")
    isdir(ENVELOPE) || run(`git init -q --bare $ENVELOPE`)
    EMPTY[] = empty_blob()
    # input is someone's output: each file's lines are cells, and the file becomes a commit
    # under the origin -- so the first cover reads it like any other memory. Nothing new reads it.
    given = [commit!(filter(!isempty, strip.(readlines(f))), String[], "input: $(basename(f))") for f in inputs]
    # head and tail are one component and its inverse, at the same time: the two ends of a
    # diameter of a turning disk. The tail is this run's origin; every step links to it.
    origin = commit!(["bug reg=rem"], given, "origin: reg = rem")
    TAIL[] = origin
    c = Computer(["reg"], Dict("reg" => "rem"), Dict("reg" => origin), ["reg"], origin, "",
                 Dict(), Dict(), [], Set{String}())
    load = Dict{String,Int}[]
    for _ in 1:ticks
        sleep(ceil(now(UTC), Second) - now(UTC))        # to the next UTC second: a call, not a number
        stamp = Dates.format(now(UTC), "HH:MM:SS")
        printed = length(LOG)
        push!(TICKS, printed + 1)                       # where this tick's lines begin
        added = cover!(c, stamp)                        # cover first
        runtimes = count(r -> !endswith(r, "(b)"), c.frontier)   # a pair runs as one component
        step!(c, stamp)                                 # then the step
        push!(load, Dict("runtimes" => runtimes, "stored" => length(c.stored),
                         "classes" => length(unique(root(c, x) for x in keys(c.parent))),
                         "commits" => COUNT["commits"], "cells" => COUNT["cells"],
                         "messages" => length(LOG) + 1,
                         "held" => count(h -> h[1] == "balance", c.held),          # balance~mirror: one
                         "closed" => count(x -> startswith(x, "mirror"), c.closed)))  # the pair closes with its mirror
        console("$stamp covered $added new, $(length(c.stored)) runtimes stored")
        # two exits: what returns (stdout -> stdin) is already a merge in the DAG;
        # what is printed leaves as a git note on the head -- the wave, not the circle
        withenv("GIT_AUTHOR_NAME" => "core", "GIT_AUTHOR_EMAIL" => "core@std",
                "GIT_COMMITTER_NAME" => "core", "GIT_COMMITTER_EMAIL" => "core@std") do
            run(envgit(`notes --ref=stdout add -f -m $(join(LOG[printed+1:end], "\n")) $(c.head)`))
        end
    end
    run(envgit(`update-ref refs/dag/$(RUN[])/head $(c.head)`))
    for (w, h) in c.commit                              # every runtime keeps a ref: nothing unreachable
        run(envgit(`update-ref refs/dag/$(RUN[])/runtime/$w $h`))
    end
    rewrite!(io -> foreach(l -> println(io, l), LOG), joinpath(@__DIR__, "out", "core.log"))
    rewrite!(io -> foreach(l -> println(io, nest(l)), LOG), joinpath(@__DIR__, "out", "core.nest.log"))

    println("\npay(load) = payload   (step s = 1..$(length(load)))")
    payload = pay(load)
    for (name, y, d, found) in payload
        println("  ", rpad(name, 10), rpad(join(y, " "), 30), rpad("Δ " * join(d, " "), 22), found)
    end
    free = count(p -> p[4] != "with a constant", payload)
    println("  continuous with no constant: $free of $(length(payload)) = $(free // length(payload))")

    # equations, not components: they bind by themselves. Only sums and differences of
    # the counts -- no constants, no multipliers -- that hold at every step.
    Y = Dict(p[1] => p[2] for p in payload)
    S = length(load)
    Y["countdown"] = [S + 1 - k for k in 1:S]          # the 1-s mode: the steps still to come
    ns = sort(collect(keys(Y)))
    eqs, bound = String[], Set{String}()
    for a in ns, b in ns                               # what a pair conserves: its sum stays the same
        a < b || continue
        length(unique(Y[a] .+ Y[b])) == 1 && (push!(eqs, "$a + $b is conserved"); union!(bound, (a, b)))
    end
    for a in ns, b in ns, c in ns
        (a == b || a == c || b >= c) && continue
        Y[a] == Y[b] + Y[c] && (push!(eqs, "$a = $b + $c"); union!(bound, (a, b, c)))
    end
    for a in ns, b in ns, c in ns, d in ns
        (a == b || c == d || a == c || b == d || (a, b) >= (c, d)) && continue
        Y[a] - Y[b] == Y[c] - Y[d] && (push!(eqs, "$a - $b = $c - $d"); union!(bound, (a, b, c, d)))
    end
    println("\nequations that hold at every step: $(length(eqs))")
    foreach(e -> println("  ", e), eqs[1:min(end, 10)])
    println("  bound by an equation: $(length(bound)) of $(length(ns)) = $(length(bound) // length(ns))",
            "   free: ", join(setdiff(ns, bound), ", "))

    # observation, exact: which sizes keep 1/3, 2/3, 1/6, and the half-step views 1/4, 3/4
    marks = [1//3 => "1/3", 2//3 => "2/3", 1//6 => "1/6", 1//4 => "1/4", 3//4 => "3/4"]
    hits = Dict(nm => 0 for (_, nm) in marks)
    for a in ns, b in ns, k in eachindex(load), (v, nm) in marks
        a == b && continue
        # a/b = v read across, as a·den = num·b: no division, nothing has to stand at 0
        Y[a][k] * denominator(v) == numerator(v) * Y[b][k] && (hits[nm] += 1)
    end
    println("\nratios between counts, step by step: ", join(["$nm×$(hits[nm])" for (_, nm) in marks], "  "))

    # tokens from raw bytes -- u8 and u16 side by side, never one alone
    toks(units) = (t = Set{Vector{eltype(units)}}(); cur = eltype(units)[];
                   for u in units; (u >= 0x80 || isletter(Char(u))) ? push!(cur, u) : (isempty(cur) || push!(t, copy(cur)); empty!(cur)); end;
                   isempty(cur) || push!(t, cur); t)
    spans = [TICKS[k]:(k < length(TICKS) ? TICKS[k+1] - 1 : length(LOG)) for k in eachindex(TICKS)]
    tick8 = [reduce(union, (toks(codeunits(l)) for l in LOG[r]); init=Set{Vector{UInt8}}()) for r in spans]
    tick16 = [reduce(union, (toks(transcode(UInt16, l)) for l in LOG[r]); init=Set{Vector{UInt16}}()) for r in spans]
    over(A, B) = isempty(A ∪ B) ? 0 // 1 : length(A ∩ B) // length(A ∪ B)
    o8 = [over(tick8[k], tick8[k-1]) for k in 2:length(tick8)]
    o16 = [over(tick16[k], tick16[k-1]) for k in 2:length(tick16)]
    println("overlap of each step with the one before (u8): ", join(string.(o8), "  "),
            "   u16 the same: ", o8 == o16)
    # the same overlaps as functions, not numbers: logprob = log(p), logit = log(p/(1-p)).
    # p = 1 gives logit log(1//0): full equivalence is where the logit has no end.
    println("   logprob: ", join(["log($o)" for o in o8], "  "))
    println("   logit:   ", join(["log($(o // (1 - o)))" for o in o8], "  "))

    # sparse: look for the patterns, don't count every word -- like grep -n. Each line, read
    # through the nesting channel, is a FORM (its numbers lifted out) and a level (the last
    # number it carries, the depth for a reg line). Rows are ticks, columns are forms, and
    # only what occurs is stored: the reduction is in the structure, not in a count.
    form(l) = (n = replace(nest(l), r"^\d\d:\d\d:\d\d " => "");
               (replace(n, r"\d+" => "·"), [parse(Int, x.match) for x in eachmatch(r"\d+", n)]))
    rows, cols, vals, pats, idx = Int[], Int[], Int[], String[], Dict{String,Int}()
    for (k, r) in enumerate(spans), l in LOG[r]
        p, ds = form(l)
        push!(rows, k); push!(cols, get!(() -> (push!(pats, p); length(pats)), idx, p)); push!(vals, last(vcat(k, ds)))
    end
    S = sparse(rows, cols, vals, length(spans), length(pats), max)
    println("\nsparse: $(size(S, 1)) ticks × $(size(S, 2)) forms, stored $(nnz(S)) of $(length(S)) = $(nnz(S) // length(S))   (from $(length(rows)) lines)")
    for j in 1:size(S, 2)
        t, v = findnz(S[:, j])
        println("  ", rpad(replace(pats[j], r"\s+@ = reg nested · deep$" => ""), 52), join(["$a:$b" for (a, b) in zip(t, v)], " "))
    end

    # un(bool), in parallel with the binary reading above: an empty cell is not false.
    # Each form is read back into names at any depth. Below reg everything is rem -- rem
    # stays whole -- so a form can be read at a depth where nothing was written, and the
    # reading says what that cell holds.
    bare(p) = replace(p, r"\s+@ = reg nested · deep$" => "")
    absol(p, d) = replace(bare(p), r"(?:rem\()?(?:b\()?(?:s\()*@\)*" => function (m)
        k, b = d + count("s(", m), occursin("b(", m)
        nm = k >= 0 ? "reg" * "(s)"^k * (b ? "(b)" : "") : "rem"
        (startswith(m, "rem(") && k >= 0 ? "rem($nm)" : nm) * ")"^(count(")", m) - count("(", m))
    end)
    raw = Dict{Int,String}()
    for (k, r) in enumerate(spans), l in LOG[r]
        get!(raw, idx[form(l)[1]], replace(l, r"^\d\d:\d\d:\d\d " => ""))
    end
    runs = [j for j in 1:size(S, 2) if nnz(S[:, j]) > 1 && occursin("@", pats[j])]
    println("\nun(bool): the same $(nnz(S)) cells, the empty ones read instead of dropped")
    held = Dict{Int,Int}()                       # form -> the run it is, one level below reg
    for j in setdiff(1:size(S, 2), runs), i in runs
        absol(pats[i], -1) == raw[j] && (held[j] = i; println("  \"$(raw[j])\"  is  \"$(bare(pats[i]))\" read at depth -1"))
    end
    reads = Dict{String,Int}()
    for i in runs
        t, v = findnz(S[:, i]); k0, d0 = t[1], v[1]  # a run nests one level per tick: depth = d0 - (k0 - k)
        mine = [j for (j, h) in held if h == i]      # its own origin, already stored at depth -1
        for k in setdiff(1:size(S, 1), t, (findnz(S[:, j])[1][1] for j in mine)...)
            r = "depth $(d0 - (k0 - k)):  " * absol(pats[i], d0 - (k0 - k)); reads[r] = get(reads, r, 0) + 1
        end
    end
    forms = size(S, 2) - length(held)
    println("  forms: $(size(S, 2)) read as $forms   cells: $(nnz(S)) stored of $(size(S, 1) * forms) = ",
            "$(nnz(S) // (size(S, 1) * forms)), and every empty cell reads:")
    foreach(((r, n),) -> println("    ×$n  $r"), sort(collect(reads); by=last, rev=true))

    # library mode: each step attends to every step before it -- softmax and hardmax side by side
    println("library: each step's nearest past steps (hardmax), exact")
    for k in 3:length(tick8)
        sims = [over(tick8[k], tick8[j]) for j in 1:k-1]
        println("  step $k -> ", join(findall(==(maximum(sims)), sims), ","), "   overlap $(maximum(sims))")
    end

    # the console.log against the log, exact: each message's overlap with the log so far
    # (byte tokens), and its first difference -- z = overlap + i·difference, rational
    logset, prev, zs = Set{Vector{UInt8}}(), nothing, Complex{Rational{Int}}[]
    for line in LOG
        m = toks(codeunits(line))
        isempty(logset) || (cc = over(m, logset); push!(zs, complex(cc, prev === nothing ? 0 // 1 : cc - prev)); prev = cc)
        union!(logset, m)
    end
    # the absolute value is OPENED: |z| = sqrt(z·z̄) hides the sign; opened, every place
    # where the sine changes sign, or z·z̄ crosses 1, is a split -- a bug, and the bug is
    # an anchor in the memory (a commit on the head, never closed).
    println("\nconsole.log vs log:  z = cos + i·sin,  z·z̄ opened (no absolute value)")
    anchors = 0
    for (k, z) in enumerate(zs)
        zz = real(z * conj(z))
        why = String[]
        if k > 1
            a, b = imag(zs[k-1]), imag(z)
            a > 0 && b < 0 && push!(why, "sine + to -")
            a < 0 && b > 0 && push!(why, "sine - to +")
            p = real(zs[k-1] * conj(zs[k-1]))
            (p < 1) != (zz < 1) && push!(why, zz > 1 ? "z·z̄ crosses 1 outward" : "z·z̄ crosses 1 inward")
        end
        for w in why
            anchors += 1
            c.head = commit!(["anchor $(k + 1) $w"], [c.head], "anchor at message $(k + 1): $w")
        end
        isempty(why) || println("  message $(k + 1): z = $(real(z)) + i·$(imag(z)),  z·z̄ = $zz  -> anchor: ", join(why, ", "))
    end
    run(envgit(`update-ref refs/dag/$(RUN[])/head $(c.head)`))
    println("anchors written to the memory: $anchors")
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(isempty(ARGS) ? factorial(3) : parse(Int, ARGS[1]),   # 3!: a fixed point, not a count
         ARGS[2:end])                                          # input: files of cells, one per line
end

# truth.jl -- the discrete part: true / false / undefined, in time.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# [T] in binary, not(true) = false: one static state.
#     here, when there is an element of time, the answer is UNDEFINED --
#     it depends on what the question is, and there is not enough information yet.
# [T] law of truth: truth is decided true/false only in hindsight, seen in perspective.
# [T] this also gives birth to time: to solve a problem you must be one step ahead.
# [T] every possibility spawns a path -- so there are many runtimes.
#
# Run:  julia truth.jl [steps]      (default 8)

include("radix.jl")          # project, Projection, fr

@enum Value TRUE FALSE UNDEFINED

function not3(v::Value; in_time::Bool)
    in_time && return UNDEFINED                         # [T] time -> undefined
    return v == TRUE ? FALSE : v == FALSE ? TRUE : UNDEFINED   # static: like binary
end

mutable struct Path
    id::Int
    assumes::Value          # the possibility this path follows
    born::Int               # the time it was spawned
    runtime::Int            # its own runtime
    realized::Bool          # decided in hindsight; an unrealized path is kept, not deleted
end

mutable struct Judgment
    question::String
    asked::Int              # when it was asked
    value::Value            # UNDEFINED until hindsight
    decided::Int            # when it was decided (-1 = not yet)
    paths::Vector{Path}
end

mutable struct World
    T::Int
    judgments::Vector{Judgment}
    paths::Vector{Path}
end
World() = World(0, Judgment[], Path[])

function ask!(w::World, question::String)
    j = Judgment(question, w.T, UNDEFINED, -1, Path[])
    for v in (TRUE, FALSE)                                # [T] every possibility -> a path
        p = Path(length(w.paths) + 1, v, w.T, 0, false)
        push!(w.paths, p); push!(j.paths, p)
    end
    push!(w.judgments, j)
    return j
end

function tick!(w::World)
    w.T += 1
    for j in w.judgments, p in j.paths                    # every open path runs on its own
        j.value == UNDEFINED && (p.runtime += 1)
    end
end

function decide!(w::World, j::Judgment, observed::Bool)  # [T] only in hindsight
    j.value = observed ? TRUE : FALSE
    j.decided = w.T
    for p in j.paths
        p.realized = p.assumes == j.value
    end
end

# The flow positions of a radix projection (same rule as radix.jl).
function positions(p::Projection, steps::Int)
    pos, t = Int[], 0
    for _ in 1:steps
        t += 1
        if t > length(p.remainders)
            p.tail == 0 && break                         # the flow stopped
            t = p.tail
        end
        push!(pos, t)
    end
    return pos
end

# [OPEN] the question used here: "is the sequence broken at the next step (a bug)?"
#        It can only be answered one step later.
function run_membership(f::Rational{Int}, radix::Int, steps::Int)
    p = project(f, radix)
    pos = positions(p, steps)
    w = World()
    pending = nothing
    println("\n== $(fr(f)) in radix $radix ==")
    println(rpad("T", 4), rpad("rem", 5), rpad("asked now", 16), rpad("value now", 11),
            rpad("previous question, in hindsight", 34), "open paths")
    for k in eachindex(pos)
        tick!(w)
        hindsight = "-"
        if pending !== nothing
            broken = pos[k] <= pos[k-1]                  # the flow jumped back: a bug
            decide!(w, pending, broken)
            hindsight = "T=$(pending.asked) -> $(pending.value), lag $(pending.decided - pending.asked)"
        end
        pending = ask!(w, "bug at T=$(w.T + 1)?")
        open = count(pp -> any(j -> pp in j.paths && j.value == UNDEFINED, w.judgments), w.paths)
        println(rpad(w.T, 4), rpad(p.remainders[pos[k]], 5), rpad(pending.question, 16),
                rpad(string(pending.value), 11), rpad(hindsight, 34), open)
    end
    if length(pos) < steps
        println("(the flow stopped at T=$(w.T): the last question has no hindsight -- it stays UNDEFINED)")
    end

    decided = [j for j in w.judgments if j.value != UNDEFINED]
    born = sum((j.decided - j.asked for j in decided); init=0)
    println("questions $(length(w.judgments)): $(count(j -> j.value == TRUE, w.judgments)) true, ",
            "$(count(j -> j.value == FALSE, w.judgments)) false, ",
            "$(count(j -> j.value == UNDEFINED, w.judgments)) undefined")
    println("paths $(length(w.paths)): $(count(pp -> pp.realized, w.paths)) realized, ",
            "$(count(pp -> !pp.realized, w.paths)) not realized (kept)   ",
            "runtimes: $(sum(pp.runtime for pp in w.paths)) path-steps")
    println("time born from deciding in hindsight: $born steps")
end

function main(steps::Int)
    println("not(true), static : ", not3(TRUE; in_time=false))
    println("not(true), in time: ", not3(TRUE; in_time=true))
    for (f, r) in ((1//6, 2), (1//3, 4), (1//6, 6))
        run_membership(f, r, steps)
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(isempty(ARGS) ? 8 : parse(Int, ARGS[1]))
end

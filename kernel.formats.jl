# formats.jl -- readings of the core's memory, in formats that share extensions.
#
# [T] all the formats are tied to each other in the end; only the reading changes.
# [T] .mmd is shared by Mermaid and MultiMarkdown; .ttl by Turtle and time-to-live;
#     TOML closes the circle through types and colors. #BEBBDE calibrates the colors.
#
# Nothing is computed here. It only READS the DAG core.jl spread in the git envelope
# (refs/dag/<run>/...) -- the latest run, or the one given -- and writes five readings.
#
# Run:  julia formats.jl [run]

include("rewire.jl")

const OUTD = joinpath(@__DIR__, "formats")
const CAL = "#BEBBDE"

rgb(c) = [parse(Int, c[i:i+1]; base=16) for i in (2, 4, 6)]
hexc(v) = "#" * join(uppercase(string(x; base=16, pad=2)) for x in v)
turn(c) = (v = rgb(c); hexc([v[3], v[1], v[2]]))          # phase: the channels turn
inverse(c) = hexc(mod.(-rgb(c), 256))                       # the STD complement
const COLOR = Dict("hard" => CAL, "soft" => turn(CAL), "rem" => turn(turn(CAL)), "bug" => inverse(CAL))

id(t) = strip(replace(t, r"[^A-Za-z0-9]+" => "_"), '_')
kind(t) = t == "reg" ? "hard" : startswith(t, "rem") ? "rem" : "soft"
eq(x) = Tuple(split(x, "="; limit=2))

# every commit of the run, oldest first; its cells say what happened, its "at" when (UTC ms)
function read_core(run::String)
    commits = split(strip(read(envgit(`rev-list --reverse "--glob=refs/dag/$run/*" "--glob=refs/dag/$run/runtime/*"`), String)), '\n')
    bugs, parts, held, closed = [], Dict{String,Tuple{String,String}}(), [], Dict{Tuple,Tuple}()
    for h in commits
        cells = split(strip(read(envgit(`ls-tree --name-only $h`), String)), '\n')
        at = [n[4:end] for n in cells if startswith(n, "at ")]
        stamp = isempty(at) ? "0" : at[1]
        for n in cells
            kind, rest = split(n, ' '; limit=2)
            if kind == "bug"
                push!(bugs, (eq(rest)..., stamp))
            elseif kind == "split"
                w, sb = eq(rest)
                parts[w] = Tuple(split(sb, '+'))
            elseif kind == "held"
                k, ab = split(rest, ' ')
                push!(held, (k, eq(ab)..., stamp))
            elseif kind == "closed"
                how, k, ab = split(rest, ' ')
                closed[(k, eq(ab)...)] = (stamp, how)
            end
        end
    end
    return unique(bugs), parts, held, closed
end
ttl(born, closed) = "$(round((parse(Int, closed) - parse(Int, born)) / 1000; digits=1))s"

function main_formats(run::String)
    bugs, parts, held, closed = read_core(run)
    terms = sort(unique(vcat([b[1] for b in bugs], [b[2] for b in bugs], collect(keys(parts)),
                             [x for v in values(parts) for x in v], [h[2] for h in held], [h[3] for h in held])))
    state(h) = get(closed, (h[1], h[2], h[3]), nothing)

    rewrite!(joinpath(OUTD, "flow.mmd")) do io                   # Mermaid: links
        println(io, "%% toggle the direction: TD <-> LR\nflowchart TD")
        foreach(k -> println(io, "  classDef $k fill:$(COLOR[k]),stroke:$(inverse(COLOR[k]))"), sort(collect(keys(COLOR))))
        foreach(t -> println(io, "  $(id(t))[\"$t\"]:::$(kind(t))"), terms)
        for (w, (s, b)) in parts
            println(io, "  $(id(w)) -.->|s| $(id(s))\n  $(id(w)) -.->|b| $(id(b))")
        end
        for h in held
            st = state(h)
            println(io, "  $(id(h[2])) -.-|$(st === nothing ? "held" : st[2])| $(id(h[3]))")
        end
        for (i, (a, b, _)) in enumerate(bugs)
            println(io, "  bug$i((\"bug\")):::bug\n  bug$i --- $(id(a))\n  bug$i --- $(id(b))")
        end
    end
    rewrite!(joinpath(OUTD, "meta.mmd")) do io                   # MultiMarkdown: metadata only
        println(io, "Title: std components\nRun: $run\nCalibration: $CAL")
        foreach(t -> println(io, "$(id(t)): $(kind(t))"), terms)
        println(io)
    end
    rewrite!(joinpath(OUTD, "relations.ttl")) do io              # Turtle: triples
        println(io, "@prefix std: <urn:std:> .\n")
        foreach(t -> println(io, "std:$(id(t)) a std:$(uppercasefirst(kind(t))) ."), terms)
        foreach(((w, (s, b)),) -> println(io, "std:$(id(w)) std:small std:$(id(s)) ; std:big std:$(id(b)) ."), parts)
        for h in held
            st = state(h)
            pred = st === nothing ? "mayEqual" : st[2] == "phase" ? "equalsByPhase" : "equalsByStructure"
            println(io, "std:$(id(h[2])) std:$pred std:$(id(h[3])) .")
        end
        foreach(((i, (a, b, _)),) -> println(io, "std:bug$i a std:Bug ; std:binds std:$(id(a)) , std:$(id(b)) ."), enumerate(bugs))
    end
    rewrite!(joinpath(OUTD, "pulse.ttl")) do io                  # time-to-live
        println(io, "; time-to-live of every relation. one tick = one UTC second")
        for h in held
            st = state(h)
            println(io, rpad("$(h[2]) = $(h[3])", 34), st === nothing ? "open" : ttl(h[4], st[1]))
        end
        foreach(b -> println(io, rpad("bug  $(b[1]) = $(b[2])", 34), "never"), bugs)
    end
    rewrite!(joinpath(OUTD, "types.toml")) do io                 # TOML: types and colors
        println(io, "[colors]\ncalibration = \"$CAL\"\ninverse = \"$(inverse(CAL))\"   # (-x) mod 256 per channel\n\n[types]")
        foreach(k -> println(io, "$k = \"$(COLOR[k])\""), ("hard", "soft", "rem", "bug"))
        println(io, "\n[terms]")
        foreach(t -> println(io, "\"$t\" = \"$(kind(t))\""), terms)
    end
    println("read run $run: $(length(bugs)) bugs, $(length(parts)) splits, $(length(held)) held, ",
            "$(length(closed)) closed -> $(join(readdir(OUTD), ", "))")
end

if abspath(PROGRAM_FILE) == @__FILE__
    runs = split(strip(read(`git --git-dir=$ENVELOPE for-each-ref --format=%\(refname:lstrip=2\) refs/dag`, String)), '\n')
    latest = maximum(first.(split.(runs, '/')))
    main_formats(String(isempty(ARGS) ? latest : ARGS[1]))
end

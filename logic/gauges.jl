# gauges.jl -- a CLI of gauges, to follow the load going down.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# [T] the more layers are added, the heavier it gets -- that hurts continuity and motion.
# [T] every component is a BAR holding the component, its inverse, and the error between
#     them. The error is their structural overlap; its motion reflects their behaviour.
#     If the computer converges, the error's motion comes out as a logistic wave.
#     It is not constant -- it is a bypass.
# [T] the base layer is marshal: basic enough.
#
# Two kinds of gauges:
#   load:       the project itself -- files, languages, lines, numbers inside the logic,
#               binary decisions (if / ? / && / || / cmp / jcc). Each gauge is drawn
#               renormalized by its own min and max over its history (the feedback).
#   components: the latest context snapshot, one bar each: component | error | inverse.
# The history is kept in marshal (out/gauges.marshal), one entry per UTC run.
#
# Run:  julia gauges.jl

using Dates

const ROOT = dirname(@__DIR__)
const HIST = joinpath(@__DIR__, "out", "gauges.marshal")
const SNAPDIR = joinpath(@__DIR__, "snapshots")
const WIDTH = 32

# ---------------------------------------------------------------- marshal (the base layer)
mput(io::IO, x::Integer) = (write(io, UInt8('i')); write(io, htol(Int32(x))))
mput(io::IO, x::Vector{UInt8}) = (write(io, UInt8('s'), htol(Int32(length(x)))); write(io, x))
function mput(io::IO, x::AbstractVector)
    write(io, UInt8('['), htol(Int32(length(x))))
    foreach(v -> mput(io, v), x)
end
function mget(io::IO)
    t = Char(read(io, UInt8))
    n = Int(ltoh(read(io, Int32)))
    t == 'i' && return n
    t == 's' && return read(io, n)
    t in ('[', '(') && return [mget(io) for _ in 1:n]
    error("marshal type $t is not used here")
end

# ---------------------------------------------------------------- load of the project
const SOURCES = r"\.(jl|py|zig|go|asm|ps1)$"
const DECISION = r"\bif\b|\belseif\b|\?|&&|\|\||\bcmp\b|\bj(e|ne|z|nz|l|le|g|ge|b|be|a|ae|s|ns)\b"
const NUMBER = r"(?<![\w.])\d+(\.\d+)?(?![\w.])"
strip_comment(line, ext) = split(line, ext in ("asm",) ? ';' : ext in ("go", "zig") ? "//" : '#'; limit=2)[1]

function load()
    files = String[]
    for (dir, _, fs) in walkdir(ROOT), f in fs
        p = joinpath(dir, f)
        occursin(SOURCES, f) && !occursin(joinpath("logic", "out"), p) && push!(files, p)
    end
    langs, lines, numbers, decisions = Set{String}(), 0, 0, 0
    for p in files
        ext = splitext(p)[2][2:end]
        push!(langs, ext)
        for line in eachline(p)
            code = strip_comment(line, ext)
            isempty(strip(code)) && continue
            lines += 1
            numbers += length(collect(eachmatch(NUMBER, code)))
            decisions += length(collect(eachmatch(DECISION, code)))
        end
    end
    return ["files" => length(files), "languages" => length(langs), "lines" => lines,
            "numbers" => numbers, "decisions" => decisions]
end

# ---------------------------------------------------------------- drawing
function gauge(name, history::Vector{Int})
    lo, hi, x = minimum(history), maximum(history), history[end]
    trend = length(history) < 2 ? " " : x < history[end-1] ? "↓" : x > history[end-1] ? "↑" : "="
    if hi == lo
        bar = "─"^WIDTH
        where_ = "one level"
    else
        k = round(Int, WIDTH * (x - lo) / (hi - lo))
        bar = "█"^k * "░"^(WIDTH - k)
        where_ = x == lo ? "min" : x == hi ? "max" : "between"
    end
    println("  ", rpad(name, 11), bar, "  ", trend, " ", where_)
end

# component | error | inverse  -- the error is the overlap the display rounding leaves
function component_bar(name, part, whole)
    e = max(1, round(Int, WIDTH * 1 / whole))           # one display unit, at least one cell
    c = clamp(round(Int, WIDTH * part / whole), 0, WIDTH - e)
    println("  ", rpad(name, 25), "█"^c, "▒"^e, "░"^(WIDTH - c - e))
end

function main()
    mkpath(dirname(HIST))
    hist = isfile(HIST) ? open(mget, HIST) : Any[]
    now_ = load()
    push!(hist, Any[Vector{UInt8}(codeunits(Dates.format(now(UTC), "yyyy-mm-ddTHH:MM:SS"))),
                    [v for (_, v) in now_]])
    open(io -> mput(io, hist), HIST, "w")

    stamp = String(copy(hist[end][1]))
    println("load  ($stamp UTC, moment $(length(hist)))   each gauge: its own min .. max over time")
    for (i, (name, _)) in enumerate(now_)
        gauge(name, [Int(h[2][i]) for h in hist])
    end

    files = sort(filter(f -> endswith(f, ".txt"), readdir(SNAPDIR; join=true)))
    isempty(files) && return
    rows = Tuple{String,Int}[]
    for line in eachline(files[end])
        s = strip(line)
        (isempty(s) || startswith(s, "#") || endswith(split(s, "=")[1] |> strip, "(deferred)")) && continue
        name, val = strip.(split(s, "="; limit=2))
        push!(rows, (String(name), round(Int, parse(Float64, val) * 10)))
    end
    whole = sum(last.(rows))
    println("\ncomponents  ($(basename(files[end])))   █ component  ▒ error (overlap)  ░ inverse")
    foreach(r -> component_bar(r[1], r[2], whole), rows)
end

main()

# bubbles.jl -- bugs become nodes: linked bubbles in virtual memory.
#
# [T]    = restates the original text
# [OPEN] = a point the text leaves undecided; the choice made here is minimal
#
# Layers:
#   Julia   this file: places, links, counts. It solves nothing.
#   Zig     zig/bugs.dll: every bug is raw u8[] bytes in its own arena
#   marshal out/snapshot.marshal: the whole memory, as marshal bytes
#   Go      collector/: reads out/events.log in the background and derives counts
#   Qiskit  carrier.py: the split ratios as a structural carrier
#   Rust    [OPEN] installed, no role assigned yet
#
# Run:  julia bubbles.jl [depth]      (default depth 3), or ./run.ps1 for every layer

# [T] hard = the register. soft = its division, although it is whole.
#     rem = neither, mathematical. bug = a collision that became a node.
@enum Kind HARD SOFT REM BUG

# [T] many possibilities, not all of them necessarily hold.
@enum Truth HOLDS OPEN

const OUT = joinpath(@__DIR__, "out")

mutable struct Node
    id::Int                 # its place in virtual memory
    kind::Kind
    name::String
    mass::Rational{Int}     # exact: 1//3 stays 1//3 (no binary rounding)
    links::Vector{Int}      # ids of the nodes it is linked to
    parts::Vector{Int}      # the parts it split into (empty = not split)
    addr::Int               # bug only: its address in the Zig arena (-1 otherwise)
    note::String
end

struct Equation
    lhs::Int
    rhs::Int
    truth::Truth
    meaning::String
    depth::Int
end

struct Memory
    nodes::Vector{Node}
    eqs::Vector{Equation}
    log::IO                 # every event is logged: information to collect and derive from
end
Memory(log::IO) = Memory(Node[], Equation[], log)

logev(m::Memory, fields...) = println(m.log, join(fields, '\t'))

# ---------------------------------------------------------------- Zig layer
const BUGLIB = joinpath(@__DIR__, "zig", "bugs.dll")
const USE_ZIG = isfile(BUGLIB)
const FALLBACK_ARENA = UInt8[]          # used only if bugs.dll was not built

function bug_place(bytes::Vector{UInt8})
    if USE_ZIG
        addr = ccall((:bug_place, BUGLIB), Int64, (Ptr{UInt8}, Csize_t), bytes, length(bytes))
        addr < 0 && error("the bug arena is full")
        return Int(addr)
    end
    addr = length(FALLBACK_ARENA)
    append!(FALLBACK_ARENA, bytes)
    return addr
end

function bug_arena()
    USE_ZIG || return copy(FALLBACK_ARENA)
    used = ccall((:bug_used, BUGLIB), Csize_t, ())
    buf = Vector{UInt8}(undef, used)
    ccall((:bug_read, BUGLIB), Csize_t, (Csize_t, Ptr{UInt8}, Csize_t), 0, buf, used)
    return buf
end

# A bug's bytes: 'B', depth, lhs, rhs (u32 little-endian), then its name as raw bytes.
function bug_bytes(depth::Int, lhs::Int, rhs::Int, name::String)
    io = IOBuffer()
    write(io, UInt8('B'), htol(UInt32(depth)), htol(UInt32(lhs)), htol(UInt32(rhs)))
    write(io, codeunits(name))
    return take!(io)
end

# ---------------------------------------------------------------- memory
function place!(m::Memory, kind::Kind, name::String, mass::Rational{Int}=0//1)
    id = length(m.nodes) + 1
    push!(m.nodes, Node(id, kind, name, mass, Int[], Int[], -1, ""))
    logev(m, "PLACE", id, kind, name, mass)
    return id
end

function link!(m::Memory, a::Int, b::Int)
    push!(m.nodes[a].links, b)
    push!(m.nodes[b].links, a)
    logev(m, "LINK", a, b)
    return nothing
end

function equation!(m::Memory, l::Int, r::Int, t::Truth, meaning::String, depth::Int)
    push!(m.eqs, Equation(l, r, t, meaning, depth))
    logev(m, "EQ", length(m.eqs), l, r, t, depth)
    return length(m.eqs)
end

# ---------------------------------------------------------------- the logic
# [OPEN] the split ratio. 1/3 : 2/3 is used here (small : big).
const SMALL_PART = 1//3

function unfold!(m::Memory, reg::Int, rem::Int, collision::Int, depth::Int, maxdepth::Int)
    depth >= maxdepth && return

    # [T] the collision is a bug -- and a bug first becomes a node:
    #     a bubble, a place in virtual memory, linked to what collided.
    e = m.eqs[collision]
    bug = place!(m, BUG, "bug[$(m.nodes[e.lhs].name) = $(m.nodes[e.rhs].name)]")
    bytes = bug_bytes(depth, e.lhs, e.rhs, m.nodes[bug].name)
    m.nodes[bug].addr = bug_place(bytes)
    logev(m, "BUG", bug, m.nodes[bug].addr, length(bytes))
    link!(m, bug, e.lhs)
    link!(m, bug, e.rhs)

    # [T] the bug is the split: rem stays whole, reg -> reg(s), reg(b).
    #     mass is conserved: mass(s) + mass(b) = mass(reg).
    r = m.nodes[reg]
    s = place!(m, SOFT, r.name * "(s)", r.mass * SMALL_PART)
    b = place!(m, SOFT, r.name * "(b)", r.mass * (1 - SMALL_PART))
    push!(r.parts, s, b)
    link!(m, reg, s); link!(m, reg, b)
    link!(m, bug, s); link!(m, bug, b)

    # [T] if rem = reg(b), then reg(s) balances in the middle.
    equation!(m, rem, b, OPEN, "if it holds, $(m.nodes[s].name) balances in the middle", depth)

    # [T] the rem of reg(b) is reg(s): nesting.
    remb = place!(m, REM, "rem($(m.nodes[b].name))")
    link!(m, remb, b)
    nest = equation!(m, remb, s, HOLDS, "nesting -- the next collision", depth)

    # [T] symmetry and asymmetry: the mirror is possible, not stated.
    equation!(m, rem, s, OPEN, "mirror of the balance", depth)

    # [T] and it continues like this.
    # [OPEN] only along the stated branch: rem(reg(b)) = reg(s) has the form reg = rem.
    unfold!(m, s, remb, nest, depth + 1, maxdepth)
end

# ---------------------------------------------------------------- marshal snapshot
# Minimal marshal writer: int 'i', bytes 's', tuple '(', list '['.
# Strings are written as raw bytes, never as utf-8 text.
mput(io::IO, x::Integer) = (write(io, UInt8('i')); write(io, htol(Int32(x))))
function mput(io::IO, x::Vector{UInt8})
    write(io, UInt8('s'), htol(Int32(length(x))))
    write(io, x)
end
function mput(io::IO, x::Tuple)
    write(io, UInt8('('), htol(Int32(length(x))))
    foreach(v -> mput(io, v), x)
end
function mput(io::IO, x::AbstractVector)
    write(io, UInt8('['), htol(Int32(length(x))))
    foreach(v -> mput(io, v), x)
end

rawbytes(s::String) = Vector{UInt8}(codeunits(s))

function write_snapshot(m::Memory, path::String)
    # node: (id, kind, name, mass num, mass den, links, parts, addr, note)
    nodes = [(n.id, Int(n.kind), rawbytes(n.name), numerator(n.mass), denominator(n.mass),
              n.links, n.parts, n.addr, rawbytes(n.note)) for n in m.nodes]
    eqs = [(e.lhs, e.rhs, Int(e.truth), e.depth) for e in m.eqs]
    open(path, "w") do io
        mput(io, (nodes, eqs, bug_arena()))
    end
end

# ---------------------------------------------------------------- report
function report(m::Memory)
    println("== virtual memory: every node has a place ==")
    for n in m.nodes
        extra = n.kind in (HARD, SOFT) ? "mass $(n.mass)" :
                n.kind == BUG ? "addr $(n.addr)" : ""
        println(lpad(n.id, 3), "  ", rpad(string(n.kind), 5), rpad(n.name, 26),
                rpad(extra, 12), "links -> ", join(n.links, ","))
    end

    println("\n== equations ==")
    for (i, e) in enumerate(m.eqs)
        println("  e$i [depth $(e.depth)]  $(m.nodes[e.lhs].name) = $(m.nodes[e.rhs].name)   ",
                e.truth == HOLDS ? "holds" : "open ", "  -- ", e.meaning)
    end

    println("\n== counts ==")
    for k in instances(Kind)
        println("  ", rpad(string(k), 6), count(n -> n.kind == k, m.nodes))
    end
    println("  links ", sum(length(n.links) for n in m.nodes) ÷ 2)
    println("  equations ", length(m.eqs), "  (", count(e -> e.truth == HOLDS, m.eqs), " hold, ",
            count(e -> e.truth == OPEN, m.eqs), " open)")

    # [T] conservation of mass/energy in the system.
    leaves = [n for n in m.nodes if n.kind in (HARD, SOFT) && isempty(n.parts)]
    total = sum(n.mass for n in leaves)
    println("\n== conservation ==")
    println("  mass of the unsplit parts: ", join(string.(getfield.(leaves, :mass)), " + "), " = ", total)
    println("  bugs kept as nodes: ", count(n -> n.kind == BUG, m.nodes), " (none deleted)")
    @assert total == 1//1 "mass is not conserved"
    println("  conserved: yes")

    println("\n== bug layer ==")
    arena = bug_arena()
    println("  ", USE_ZIG ? "Zig (bugs.dll)" : "fallback Julia arena -- bugs.dll not built",
            ": ", length(arena), " raw bytes")

    println("\n== notes ==")
    for n in m.nodes
        isempty(n.note) || println("  ", n.name, ": ", n.note)
    end
end

function main(maxdepth::Int)
    mkpath(OUT)
    open(joinpath(OUT, "events.log"), "w") do log
        m = Memory(log)
        reg = place!(m, HARD, "reg", 1//1)
        rem = place!(m, REM, "rem")
        # * reminder, kept in REM itself:
        m.nodes[rem].note = "* there is also boolean logic -- closer to boolean circuits than to binary. Not in the code yet."
        # [T] if reg = rem there is equilibrium -- but it is also a bug: a collision.
        collision = equation!(m, reg, rem, HOLDS, "equilibrium, and a collision (bug)", 0)
        unfold!(m, reg, rem, collision, 0, maxdepth)
        write_snapshot(m, joinpath(OUT, "snapshot.marshal"))
        logev(m, "END")
        report(m)
    end
end

main(isempty(ARGS) ? 3 : parse(Int, ARGS[1]))

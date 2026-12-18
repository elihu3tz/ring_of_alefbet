#!/usr/bin/env julia
# chnk_k3.jl — the K3 verifier, as the Julia side of reg_mask.zig.
#
#   zig run reg_mask.zig 2>&1 | julia --startup-file=no chnk_k3.jl
#
# Input : the CHNK|id|A|B|NOT_A|NOT_B|DELTA|NOT_DELTA lines the Zig program prints.
#         Every other line (FLAG, SYS, M0F ...) is ignored.
# Output: one WGT line per chunk with an exact rational factor for the next input,
#         then one SYS line. The factor depends on the chunk's K3 state:
#
#           T  verified     2//3
#           U  unresolved   1//3     (a CHNK line whose fields cannot be read)
#           F  rejected     1//6
#
#         weight of the next input = weight so far * factor
#
# The script is an assert on the Zig output: it ends with exit code 1 unless the
# whole system is T. Base Julia only, no packages.

# ============================================================
# K3
# ============================================================

@enum K3 U = 0 F = 1 T = 2

kNot(x::K3) = x == T ? F : x == F ? T : U

kAnd(a::K3, b::K3) =
    (a == F || b == F) ? F :
    (a == T && b == T) ? T : U

kNand(a::K3, b::K3) = kNot(kAnd(a, b))

verified(x::Bool) = x ? T : F

# ============================================================
# UINT8
# ============================================================

inv(x::UInt8) = 0xff - x

delta(a::UInt8, b::UInt8) = Int(b) - Int(a)

# ============================================================
# CHNK
# ============================================================

struct Chunk
    id::Int
    a::UInt8
    b::UInt8
    notA::UInt8
    notB::UInt8
    d::Int
    notD::Int
end

# nothing = not a CHNK line;  missing = a CHNK line that cannot be read (K3: U)
function parse_chunk(line::AbstractString)
    f = split(strip(line), '|')
    (length(f) == 8 && f[1] == "CHNK") || return nothing
    n = [tryparse(Int, s) for s in f[2:8]]
    any(isnothing, n) && return missing
    all(x -> 0 <= x <= 255, n[2:5]) || return missing
    return Chunk(n[1], UInt8(n[2]), UInt8(n[3]), UInt8(n[4]), UInt8(n[5]), n[6], n[7])
end

truth_array(c::Chunk) = K3[
    verified(c.notA == inv(c.a)),
    verified(c.notB == inv(c.b)),
    verified(c.d == delta(c.a, c.b)),
    verified(c.notD == delta(c.notA, c.notB)),
    verified(c.notD == -c.d),
]

chunk_state(c::Chunk) = foldl(kAnd, truth_array(c); init = T)

# ============================================================
# WEIGHTS
# ============================================================

const FACTOR = Dict(T => 2 // 3, U => 1 // 3, F => 1 // 6)

frac(r::Rational) = string(numerator(r), "/", denominator(r))

# ============================================================
# MAIN
# ============================================================

function main()
    weight = 1 // 1
    system = T
    count = 0

    for line in eachline(stdin)
        c = parse_chunk(line)
        c === nothing && continue
        count += 1

        state = c === missing ? U : chunk_state(c)
        id = c === missing ? count : c.id
        factor = FACTOR[state]

        @assert factor in (2 // 3, 1 // 3, 1 // 6)

        weight *= factor
        system = kAnd(system, state)

        println("WGT|", id, "|", state, "|", frac(factor), "|", frac(weight))
    end

    println("SYS|", system, "|chunks=", count, "|next_weight=", frac(weight))

    @assert count > 0 "no CHNK lines on standard input"
    @assert 0 < weight <= 1
    @assert system == T "CHNK system is $(system): not every chunk is verified"
end

main()

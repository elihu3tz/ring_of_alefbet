# delta.jl
# GO ↔ RUST
# Δ = RUST - GO
# Preserve SRC, ORDER, RAW, RESIDUAL.
# Static differences; no semantic equivalence assumed.
# No Git operations.
# Julia runtime execution: not performed.

using SHA

const SRC = (
    GO   = "Pasted text (2)(2).txt",
    RUST = "Pasted text(20261125-231527).txt"
)

const T = :T
const F = :F
const U = :U

const DELTA = [

    (
        ID = 0x00,
        DOMAIN = :ORDER,
        GO = :BEGIN_TO_END,
        RUST = :END_TO_BEGIN,
        RELATION = :REVERSE
    ),

    (
        ID = 0x01,
        DOMAIN = :IMPORT,
        GO = :FIRST,
        RUST = :LAST,
        RELATION = :POSITION
    ),

    (
        ID = 0x02,
        DOMAIN = :MAIN,
        GO = :LAST,
        RUST = :FIRST,
        RELATION = :POSITION
    ),

    (
        ID = 0x03,
        DOMAIN = :INDENT,
        GO = :TAB,
        RUST = :SPACE,
        RELATION = :RAW_GEOMETRY
    ),

    (
        ID = 0x04,
        DOMAIN = :BIT,
        GO = :UINT8,
        RUST = :ENUM,
        RELATION = :TYPE_DOMAIN
    ),

    (
        ID = 0x05,
        DOMAIN = :TRUTH2,
        GO = :STRING_MAP,
        RUST = :ENUM_U8,
        RELATION = :REPRESENTATION
    ),

    (
        ID = 0x06,
        DOMAIN = :TFU,
        GO = :STRING,
        RUST = :ENUM,
        RELATION = :REPRESENTATION
    ),

    (
        ID = 0x07,
        DOMAIN = :STATE,
        GO = :STRING,
        RUST = :ENUM,
        RELATION = :REPRESENTATION
    ),

    (
        ID = 0x08,
        DOMAIN = :RETURN,
        GO = :VALUE,
        RUST = :OPTION_VALUE,
        RELATION = :OPTIONALITY
    ),

    (
        ID = 0x09,
        DOMAIN = :BLOCKER,
        GO = :RESIDUAL,
        RUST = :SEPARATE_FIELD,
        RELATION = :SEPARATION
    ),

    (
        ID = 0x0A,
        DOMAIN = :BASE15,
        GO = :BIG_INT,
        RUST = :UINT128,
        RELATION = :CAPACITY
    ),

    (
        ID = 0x0B,
        DOMAIN = :BASE85,
        GO = :BIG_INT,
        RUST = :UINT128,
        RELATION = :CAPACITY
    ),

    (
        ID = 0x0C,
        DOMAIN = :EXIT_CODE,
        GO = :MASK_FF,
        RUST = :REM_EUCLID_256,
        RELATION = :SAME_DOMAIN
    ),

    (
        ID = 0x0D,
        DOMAIN = :STATUS_BIT_15,
        GO = :RESIDUAL_K,
        RUST = :RESIDUAL_K,
        RELATION = :SAME_EXPRESSION
    ),

    (
        ID = 0x0E,
        DOMAIN = :METADATA,
        GO = :JSON,
        RUST = :KEY_VALUE,
        RELATION = :WIRE_FORMAT
    ),

    (
        ID = 0x0F,
        DOMAIN = :RECEIVE_REF,
        GO = :METADATA_REF,
        RUST = :SIGNAL_REF_AND_INDENT,
        RELATION = :INTERFACE
    ),

    (
        ID = 0x10,
        DOMAIN = :DECODE_TRANSMISSION,
        GO = :CODE_CHECK,
        RUST = :CODE_AND_LENGTH_CHECK,
        RELATION = :ADDITIONAL_CONDITION
    ),

    (
        ID = 0x11,
        DOMAIN = :HISTORY,
        GO = :RW_MUTEX,
        RUST = :MUTABLE_BORROW,
        RELATION = :CONCURRENCY
    ),

    (
        ID = 0x12,
        DOMAIN = :EVENT_REGISTER,
        GO = :MUTEX_MAP,
        RUST = :HASHMAP_MUT,
        RELATION = :CONCURRENCY
    ),

    (
        ID = 0x13,
        DOMAIN = :FAN_OUT,
        GO = :EXTERNAL_CLONE_FUNCTION,
        RUST = :CLONE_TRAIT,
        RELATION = :COPY
    ),

    (
        ID = 0x14,
        DOMAIN = :FAN_IN,
        GO = :VALUE_APPEND,
        RUST = :CLONED,
        RELATION = :COPY
    ),

    (
        ID = 0x15,
        DOMAIN = :TTL,
        GO = :INT64,
        RUST = :UINT64,
        RELATION = :SIGNED_UNSIGNED
    ),

    (
        ID = 0x16,
        DOMAIN = :AUTHORIZATION,
        GO = :BOOLEAN_ARGUMENT,
        RUST = :BOOLEAN_AND_AUTH_STRUCT,
        RELATION = :ADDITIONAL_STRUCTURE
    ),

    (
        ID = 0x17,
        DOMAIN = :TORN_LINE,
        GO = :BODY_LINE_TAB_SPACE,
        RUST = :FIRST_BYTE_FF,
        RELATION = :TEST_INPUT
    ),

    (
        ID = 0x18,
        DOMAIN = :BYTE_ITERATION,
        GO = :ASCENDING,
        RUST = :DESCENDING,
        RELATION = :REVERSE
    ),

    (
        ID = 0x19,
        DOMAIN = :INDENT_ITERATION,
        GO = (2, 4, 8),
        RUST = (8, 4, 2),
        RELATION = :REVERSE
    ),

    (
        ID = 0x1A,
        DOMAIN = :MATRIX_ITERATION,
        GO = 0x00:0x0B,
        RUST = 0x0B:-1:0x00,
        RELATION = :REVERSE
    ),

    (
        ID = 0x1B,
        DOMAIN = :FRAME,
        GO = :HEAD_LEN_BODY_CHK,
        RUST = :HEAD_LEN_BODY_CHK,
        RELATION = :SAME_STRUCTURE
    ),

    (
        ID = 0x1C,
        DOMAIN = :MSB,
        GO = :MSB_FIRST,
        RUST = :MSB_FIRST,
        RELATION = :SAME_ORDER
    ),

    (
        ID = 0x1D,
        DOMAIN = :WRAP,
        GO = :METADATA,
        RUST = :METADATA,
        RELATION = :SAME_STRUCTURE
    ),

    (
        ID = 0x1E,
        DOMAIN = :GIT_TRANSPORT,
        GO = :EXEC_COMMAND,
        RUST = :COMMAND_STDIO_THREAD,
        RELATION = :IMPLEMENTATION
    ),

    (
        ID = 0x1F,
        DOMAIN = :RAW_JSON,
        GO = :BYTE_ARRAY_OR_DEFAULT_BASE64,
        RUST = :NO_JSON_SERIALIZER,
        RELATION = :SERIALIZATION
    ),

    (
        ID = 0x20,
        DOMAIN = :SIGNAL_POSITION,
        GO = :SEPARATE_POSITION,
        RUST = :EMBEDDED_POSITION,
        RELATION = :STRUCTURE
    ),

    (
        ID = 0x21,
        DOMAIN = :HISTORY_RETURN_ALL,
        GO = :NOT_DEFINED,
        RUST = :DEFINED,
        RELATION = :ADDITIONAL_OPERATION
    ),

    (
        ID = 0x22,
        DOMAIN = :READ_REF,
        GO = :TRIM_OUTPUT,
        RUST = :TRIM_AND_VALIDATE_OID,
        RELATION = :ADDITIONAL_CONDITION
    ),

    (
        ID = 0x23,
        DOMAIN = :POLL,
        GO = :PARSE_FIELDS,
        RUST = :PARSE_AND_VALIDATE_OID,
        RELATION = :ADDITIONAL_CONDITION
    ),

    (
        ID = 0x24,
        DOMAIN = :TRANSMISSION_TOGGLES_TEST,
        GO = :DEFINED,
        RUST = :NOT_IN_SELF_TEST,
        RELATION = :TEST_COVERAGE
    ),

    (
        ID = 0x25,
        DOMAIN = :GIT_EXECUTION,
        GO = :NOT_EXECUTED,
        RUST = :NOT_EXECUTED,
        RELATION = :U
    )
]

# ============================================================
# RAW — NO NORMALIZATION
# ============================================================

function RAW(path::AbstractString)
    read(path)
end

function SHA256(src::Vector{UInt8})
    bytes2hex(sha256(src))
end

function MEASURE(src::Vector{UInt8})

    return (
        BYTES = length(src),
        TAB = count(==(0x09), src),
        SPACE = count(==(0x20), src),
        LF = count(==(0x0A), src),
        CR = count(==(0x0D), src),
        SHA256 = SHA256(src)
    )

end

# ============================================================
# Δ — SIGNED DIFFERENCE
# ============================================================

function Δ(go::Integer, rust::Integer)
    Int128(rust) - Int128(go)
end

function Δ(go::NamedTuple, rust::NamedTuple)

    return (
        BYTES = Δ(go.BYTES, rust.BYTES),
        TAB = Δ(go.TAB, rust.TAB),
        SPACE = Δ(go.SPACE, rust.SPACE),
        LF = Δ(go.LF, rust.LF),
        CR = Δ(go.CR, rust.CR)
    )

end

# ============================================================
# POSITIONAL DIFFERENCE
# Missing byte = U, never zero.
# ============================================================

function BYTE_DELTA(
    go::Vector{UInt8},
    rust::Vector{UInt8}
)

    n = max(length(go), length(rust))

    return [

        let
            a = i <= length(go) ? go[i] : U
            b = i <= length(rust) ? rust[i] : U

            (
                OFFSET = i - 1,

                GO = a,

                RUST = b,

                DELTA = a === U || b === U ?
                    U : Int16(b) - Int16(a),

                XOR = a === U || b === U ?
                    U : xor(a, b),

                STATUS = a === U || b === U ?
                    U : a == b ? T : F
            )
        end

        for i in 1:n
    ]

end

# ============================================================
# HISTOGRAM — ALL 256 BYTE VALUES
# ============================================================

function HISTOGRAM(src::Vector{UInt8})

    out = zeros(Int64, 256)

    for byte in src
        out[Int(byte) + 1] += 1
    end

    return out

end

function HISTOGRAM_DELTA(
    go::Vector{UInt8},
    rust::Vector{UInt8}
)

    a = HISTOGRAM(go)
    b = HISTOGRAM(rust)

    return [

        (
            BYTE = UInt8(i),
            GO = a[i + 1],
            RUST = b[i + 1],
            DELTA = b[i + 1] - a[i + 1]
        )

        for i in 0:255

    ]

end

# ============================================================
# 80 COLUMN GEOMETRY
# Byte coordinates, zero-based.
# No visual wrapping.
# ============================================================

const WIDTH = 80

function POSITION(offset::Integer)

    return (
        OFFSET = offset,
        X = mod(offset, WIDTH),
        Y = fld(offset, WIDTH)
    )

end

function GEOMETRY(src::Vector{UInt8})

    return [

        (
            POSITION(i - 1)...,
            BYTE = byte
        )

        for (i, byte) in enumerate(src)

    ]

end

# ============================================================
# REVERSE GEOMETRY
# Reversed byte traversal is not reversed source semantics.
# ============================================================

function REVERSE_GEOMETRY(src::Vector{UInt8})

    n = length(src)

    return [

        (
            OFFSET = i - 1,
            REVERSE_OFFSET = n - i,

            X = mod(i - 1, WIDTH),
            Y = fld(i - 1, WIDTH),

            RX = mod(n - i, WIDTH),
            RY = fld(n - i, WIDTH),

            BYTE = src[i]
        )

        for i in n:-1:1

    ]

end

# ============================================================
# INDENT / MODE / WRAP
# ============================================================

const INDENT = (2, 4, 8)
const MODE = (:SPACE, :TAB)
const WRAP = (:NO_WRAP, :SOFT_WRAP)

function ENCODE(indent, mode, wrap)

    i = findfirst(==(indent), INDENT)
    m = findfirst(==(mode), MODE)
    w = findfirst(==(wrap), WRAP)

    if any(isnothing, (i, m, w))
        return U
    end

    return UInt8(
        ((i - 1) << 2) |
        ((m - 1) << 1) |
        (w - 1)
    )

end

const MATRIX = [

    (
        CODE = ENCODE(i, m, w),
        INDENT = i,
        MODE = m,
        WRAP = w
    )

    for i in INDENT
    for m in MODE
    for w in WRAP

]

const GO_ORDER = collect(0x00:0x0B)

const RUST_ORDER = reverse(GO_ORDER)

const ORDER_DELTA = [

    (
        INDEX = i - 1,
        GO = GO_ORDER[i],
        RUST = RUST_ORDER[i],

        DELTA =
            Int(RUST_ORDER[i]) -
            Int(GO_ORDER[i]),

        XOR = xor(
            GO_ORDER[i],
            RUST_ORDER[i]
        )
    )

    for i in eachindex(GO_ORDER)

]

# ============================================================
# EXIT / STATUS[15]
# ============================================================

function EXIT(k::UInt8, status::UInt16, code::Integer)

    k in (0x00, 0x01) || return U

    return (
        EXIT_CODE = UInt8(mod(code, 256)),
        EXIT_BEFORE = k,
        EXIT_AFTER = UInt8(1 - k),
        STATUS = (status & 0x7FFF) | (UInt16(k) << 15),
        STATUS_BIT_15 = k,
        RESIDUAL = k
    )

end

# ============================================================
# BASE15 / BASE85
# ============================================================

const BASE15 = "0123456789ABCDE"

const BASE85 =
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ" *
    "abcdefghijklmnopqrstuvwxyz" *
    "!#\$%&()*+-;<=>?@^_`{|}~"

function RADIX(value::Integer, alphabet::String)

    value >= 0 || return U

    n = BigInt(value)
    base = length(alphabet)
    digits = collect(alphabet)

    out = Char[]

    while true

        n, r = divrem(n, base)

        push!(out, digits[Int(r) + 1])

        n == 0 && break

    end

    return join(reverse(out))

end

# ============================================================
# RESIDUAL
# ============================================================

const RESIDUAL = filter(

    x -> !(x.RELATION in (
        :SAME_STRUCTURE,
        :SAME_EXPRESSION,
        :SAME_DOMAIN,
        :SAME_ORDER
    )),

    DELTA

)

# ============================================================
# RETURN
# ============================================================

function RETURN(go_path::String, rust_path::String)

    if !isfile(go_path) || !isfile(rust_path)

        return (
            STATUS = U,
            SRC = (
                GO = go_path,
                RUST = rust_path
            ),
            DELTA = DELTA,
            RESIDUAL = RESIDUAL,
            BLOCKER = :SRC_UNAVAILABLE
        )

    end

    go = RAW(go_path)
    rust = RAW(rust_path)

    a = MEASURE(go)
    b = MEASURE(rust)

    difference = Δ(a, b)

    return (

        STATUS = T,

        SRC = (
            GO = go,
            RUST = rust
        ),

        MEASURE = (
            GO = a,
            RUST = b
        ),

        DELTA = difference,

        STRUCTURAL_DELTA = DELTA,

        BYTE_DELTA = BYTE_DELTA(go, rust),

        HISTOGRAM_DELTA = HISTOGRAM_DELTA(go, rust),

        GEOMETRY = (
            GO = GEOMETRY(go),
            RUST = GEOMETRY(rust)
        ),

        REVERSE_GEOMETRY = (
            GO = REVERSE_GEOMETRY(go),
            RUST = REVERSE_GEOMETRY(rust)
        ),

        MATRIX = MATRIX,

        ORDER_DELTA = ORDER_DELTA,

        RESIDUAL = RESIDUAL,

        BASE15 = (
            GO = RADIX(length(go), BASE15),
            RUST = RADIX(length(rust), BASE15)
        ),

        BASE85 = (
            GO = RADIX(length(go), BASE85),
            RUST = RADIX(length(rust), BASE85)
        ),

        EXIT = (
            EXIT(0x00, 0x0000, 0),
            EXIT(0x01, 0x0000, 255),
            EXIT(0x00, 0x0000, 256)
        ),

        SOURCE_MODIFIED = false,

        GIT_PUSH = :NOT_EXECUTED,

        SEMANTIC_EQUIVALENCE = U

    )

end

# ============================================================
# EXECUTION
#
# STATUS=T means comparison completed.
# It does not mean GO and RUST are equivalent.
#
# BYTE_DELTA compares equal offsets, not aligned syntax.
# STRUCTURAL_DELTA is a manually extracted source register.
# RESIDUAL preserves differences and unresolved relations.
# ============================================================

RESULT = RETURN(
    length(ARGS) >= 1 ? ARGS[1] : SRC.GO,
    length(ARGS) >= 2 ? ARGS[2] : SRC.RUST
)

println("STATUS=", RESULT.STATUS)

if RESULT.STATUS == T

    println("GO=", RESULT.MEASURE.GO)
    println("RUST=", RESULT.MEASURE.RUST)
    println("DELTA=", RESULT.DELTA)

    println("BASE15=", RESULT.BASE15)
    println("BASE85=", RESULT.BASE85)

    println("ORDER_DELTA=", RESULT.ORDER_DELTA)

    println(
        "SEMANTIC_EQUIVALENCE=",
        RESULT.SEMANTIC_EQUIVALENCE
    )

end

for residual in RESULT.RESIDUAL
    println(residual)
end

# END -> BEGIN

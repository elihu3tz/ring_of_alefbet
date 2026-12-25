# FRAME.jl — CTX / STREAM / REWIRE_ONLY
# One module, the deltas applied: REPLACE, NOT APPEND.
# cg = 256 is the supplied model constant.
# JULIA_RUNTIME_VERIFIED = U   (no Julia where this file was assembled)
# DOT_SOURCE_VERIFIED = U
# Mermaid is held as a raw string. TypeScript stays outside this file.
module CTX_FRAME

@enum Truth F T U

const FLOWCHART = raw"""
flowchart TD
    ROOT[ROOT] --> CTX[CTX]
    CTX --> REG[REG]
    CTX --> WRITING[WRITING]
    REG --> TTL[.ttl]
    WRITING --> MMD[.mmd]
    TTL --> TOML[.toml]
    MMD --> TOML
    TOML --> LEAF[LEAF · -@CTX]
    LEAF --> A[relay1.html]
    LEAF --> B[relay2.html]
    LEAF --> C[relay3.html]
    A --> FET[MOS/FET · SSEM]
    B --> RESTORE[RESTORE · NELL]
    C --> FACT[FACTORIAL · n!]
    REG -. n .-> FACT
    FET --> BIND[BIND]
    RESTORE --> BIND
    FACT --> BIND
    BIND -. REWIRE .-> ROOT
    classDef original fill:#BEBBDE,color:#161616,stroke:#414421
    classDef unknown fill:#D8D8D8,color:#161616,stroke:#414421
    class ROOT,CTX,REG,WRITING,TTL,MMD,TOML,LEAF,BIND original
    class A,B,C,FET,RESTORE,FACT unknown
"""

# FTU
ZIG(s::Truth) = s
UNZIG(s::Truth) =
    s == T ? F :
    s == F ? T : U
NAND(states::Truth...) =
    U in states ? U :
    F in states ? F : T
NAND(states::Truth...) = UNZIG(NAND(states...))
ENABLE(s::Truth) = s == T

# EXP(BYTE)
EXP(byte::Integer) = big(0b10)^byte
const BYTE = (
    BIT     = EXP(0),
    RADIX   = EXP(1),
    WIDTH   = EXP(3),
    STATES  = EXP(EXP(3)),
    MASK    = EXP(EXP(3)) - 1,
    WORD    = EXP(5),
    RGBMASK = EXP(3 * EXP(3)) - 1
)
const cg = EXP(BYTE.WIDTH)

# THREE STATIONS
SQUARE(n::Integer) = big(n)^EXP(1)
CONST(cg::Integer) = (_n::Integer) -> cg
function FACTORIAL(n::Integer)::BigInt
    n < 0 && throw(DomainError(n, "n < 0"))
    result = big(1)
    for k in big(1):big(n)
        result *= k
    end
    return result
end
const STATIONS = (
    A = SQUARE,
    B = CONST(cg),
    C = FACTORIAL
)

# REWIRE
const REWIRE = (
    A = "MOS/FET",
    B = "RESTORE/NELL",
    C = "FACTORIAL",
    EXP   = "exp(byte)",
    SQ    = "n²",
    CONST = "c = const = cg",
    FACT  = "n!",
    RAW_MUTATION = F,
    RENDER       = F,
    REENCODE     = F,
    REMOTE_WRITE = F,
    RETURN = "-@CTX(LEAF[STREAM[n²][cg][n!]])"
)

# AXIS
const AXIS = (
    X = (
        ROLE = "STRUCTURAL_UNIT",
        SOURCE = ".gitignore"
    ),
    Y = (
        ROLE = "HASH_IDENTITY",
        INTEGRITY = "SHA256"
    ),
    Z = (
        ROLE = "GITHISTORY",
        SOURCE = ".githistory"
    )
)

# COLOR / SSEM
const COLOR = (
    T = (0xBEBBDE,),
    F = (0x414421,),
    U = (0x808080, 0x7F7F7F)
)
RGB_NOT(rgb::Integer) = xor(rgb, 0xFFFFFF)
const SSEM = (
    A = 0b011,
    B = 0b010,
    XOR = 0b001,
    STO = 0b011,
    LDN = 0b010
)
const MARSHAL = (
    A = 0x54,
    B = 0x46,
    XOR = 0x12
)

# BIND
function BIND(n::Integer)
    n < 0 && throw(DomainError(n, "n < 0"))
    return (
        REG = n,
        A = (
            ref = "relay1.html",
            value = STATIONS.A(n)
        ),
        B = (
            ref = "relay2.html",
            value = STATIONS.B(n)
        ),
        C = (
            ref = "relay3.html",
            value = string(STATIONS.C(n))
        ),
        RAW_MUTATION = string(REWIRE.RAW_MUTATION),
        RENDER = string(REWIRE.RENDER),
        RETURN = REWIRE.RETURN
    )
end

const STD_IN = 27

# STD.OUT — JSON-compatible output, no external packages.
function EMIT(out)
    println("{")
    println("  \"REG\": ", out.REG, ",")
    println("  \"A\": {")
    println("    \"ref\": \"", out.A.ref, "\",")
    println("    \"value\": ", out.A.value)
    println("  },")
    println("  \"B\": {")
    println("    \"ref\": \"", out.B.ref, "\",")
    println("    \"value\": ", out.B.value)
    println("  },")
    println("  \"C\": {")
    println("    \"ref\": \"", out.C.ref, "\",")
    println("    \"value\": \"", out.C.value, "\"")
    println("  },")
    println("  \"RAW_MUTATION\": \"", out.RAW_MUTATION, "\",")
    println("  \"RENDER\": \"", out.RENDER, "\",")
    println("  \"RETURN\": \"", out.RETURN, "\"")
    println("}")
end

# FRAME — RAW. [fi] belongs to this notation; Julia blocks close with end.
const FRAME = raw"""
[ONLY]
[CTX
    [REG
        #N = 27
        #BYTE = exp(3)
        #CG = exp(exp(3))
    ]
    [STREAM
        A = SQUARE(n)
        B = CONST(cg)
        C = FACTORIAL(n)
    ]
    [AXIS
        X = UNIT
        Y = SHA
        Z = GITHISTORY
    ]
    [LEAF
        A = relay1.html
        B = relay2.html
        C = relay3.html
    ]
    [INVARIANT
        RAW_MUTATION = F
        RENDER = F
        REENCODE = F
        REMOTE_WRITE = F
        AUTO_APPROVAL = F
    ]
]
[RETURN]
-@CTX(LEAF[STREAM[n²][cg][n!]])
[fi]
"""

# STD.IN — dynamic verification
function VERIFY(n::Integer, out)
    checks = (
        A = out.A.value == big(n)^EXP(1) ? T : F,
        B = out.B.value == cg ? T : F,
        C = out.C.value == string(factorial(big(n))) ? T : F,
        RGB =
            RGB_NOT(COLOR.T[1]) == COLOR.F[1] ? T : F,
        U_CLASS =
            Set(RGB_NOT.(COLOR.U)) == Set(COLOR.U) ? T : F,
        SSEM =
            xor(SSEM.A, SSEM.B) == SSEM.XOR ? T : F,
        MARSHAL =
            xor(MARSHAL.A, MARSHAL.B) == MARSHAL.XOR ? T : F,
        INVOLUTION =
            all(s -> UNZIG(UNZIG(s)) == s, (T, F, U)) ? T : F
    )
    states = values(checks)
    pack(predicate) = foldl(
        (r, s) -> r * EXP(1) + Int(predicate(s)),
        states;
        init = big(0)
    )
    return (
        CHECKS = checks,
        WIDTH = length(checks),
        VALUE = pack(s -> s == T),
        VALIDITY = pack(s -> s != U),
        UNKNOWN = pack(s -> s == U),
        NAND = NAND(states...),
        NAND = NAND(states...)
    )
end

# SOURCE REFERENCES — OPAQUE
const SOURCE = (
    DOT = (
        A = "letters.dot",
        B = "letters(1).dot",
        VERIFIED = U
    ),
    STREAM = (
        A = "relay1.html",
        B = "relay2.html",
        C = "relay3.html",
        VERIFIED = U
    ),
    AXIS = AXIS
)

# INFORMATION != FEEDBACK
# U != F
const POLICY = (
    RAW_MUTATION = F,
    RENDER = F,
    REENCODE = F,
    REMOTE_WRITE = F,
    AUTO_APPROVAL = F,
    SELF_APPROVAL = F,
    CONFIDENCE_DELTA = 0
)

# STD.IN → BIND → VERIFY → STD.OUT
function STD(n::Integer = STD_IN)
    if n < 0
        println(stderr, "[STD.ERR]")
        println(stderr, "DOMAIN = F")
        println(stderr, "HOLD = T")
        return nothing
    end
    out = BIND(n)
    reg = VERIFY(n, out)
    if !ENABLE(reg.NAND)
        println(stderr, "[STD.ERR]")
        println(stderr, "ASSERT = ", reg.NAND)
        println(stderr, "ENABLE = F")
        println(stderr, "HOLD = T")
        return nothing
    end
    EMIT(out)
    return (
        STD_IN = n,
        STD_OUT = out,
        CTX = (
            REG = reg,
            SOURCE = SOURCE,
            FRAME = FRAME,
            FLOWCHART = FLOWCHART
        ),
        FEEDBACK = (
            MATH = reg.NAND,
            ARTIFACT = U,
            SHA = U,
            GITHISTORY = U,
            DOT = U
        ),
        POLICY = POLICY,
        RETURN = REWIRE.RETURN
    )
end

end # module CTX_FRAME

# ENTRY POINT
if abspath(PROGRAM_FILE) == abspath(@__FILE__)
    n = isempty(ARGS) ?
        CTX_FRAME.STD_IN :
        parse(BigInt, ARGS[1])
    CTX_FRAME.STD(n)
end

# APPEND[ONLY]
# @ [IMPORT RE]
# -@CTX(LEAF[STREAM[n²][cg][n!]])
# % [fi]

# ---------------------------------------------------------------------------
# APPEND[ONLY] — IMPORT RE
# Julia Regex is built into Base; no Python import required.
# SOURCE files remain opaque.
# Runtime verification = U.
module CTX_RE

using SHA

@enum Truth F T U

const RE = (
    FRAME = r"(?ms)^\[ONLY\]\s*.*?^\[fi\]\s*$",
    RETURN = r"(?m)^-@CTX\([^\r\n]+\)$",
    AXIS = r"(?m)^\s*([XYZ])\s*=\s*(UNIT|SHA|GITHISTORY)\s*$",
    STATION = r"(?m)^\s*([ABC])\s*=\s*(SQUARE\(n\)|CONST\(cg\)|FACTORIAL\(n\))\s*$",
    RELAY = r"(?m)^\s*([ABC])\s*=\s*(relay[123]\.html)\s*$",
    INVARIANT = r"(?m)^\s*(RAW_MUTATION|RENDER|REENCODE|REMOTE_WRITE|AUTO_APPROVAL|SELF_APPROVAL)\s*=\s*([TFU])\s*$",
    SHA256 = r"^[a-fA-F0-9]{64}$",
    SHA1 = r"^[a-fA-F0-9]{40}$"
)

const SOURCE = (
    DOT = (
        "letters.dot",
        "letters(1).dot"
    ),
    STREAM = (
        "relay1.html",
        "relay2.html",
        "relay3.html"
    ),
    AXIS = (
        X = ".gitignore",
        Y = "SHA256",
        Z = ".githistory"
    )
)

TRUTH(s::AbstractString) =
    s == "T" ? T :
    s == "F" ? F : U

UNZIG(s::Truth) =
    s == T ? F :
    s == F ? T : U

NAND(states::Truth...) =
    U in states ? U :
    F in states ? F : T

NAND(states::Truth...) = UNZIG(NAND(states...))

EXP(byte::Integer) = big(0b10)^byte

function REGEX(pattern::Regex, text::AbstractString)
    Tuple(
        Tuple(m.captures)
        for m in eachmatch(pattern, text)
    )
end

function EXTRACT(text::AbstractString)
    return (
        FRAME = occursin(RE.FRAME, text) ? T : F,
        RETURN = Tuple(
            m.match for m in eachmatch(RE.RETURN, text)
        ),
        AXIS = REGEX(RE.AXIS, text),
        STATIONS = REGEX(RE.STATION, text),
        STREAM = REGEX(RE.RELAY, text),
        INVARIANTS = REGEX(RE.INVARIANT, text)
    )
end

# SHA — READ ONLY
# No decoding, extraction, execution or mutation.
function SHA_CHECK(
    path::AbstractString,
    expected::AbstractString
)
    occursin(RE.SHA256, expected) || return U
    isfile(path) || return U
    try
        measured = open(path, "r") do io
            bytes2hex(sha256(io))
        end
        return measured == lowercase(expected) ? T : F
    catch
        return U
    end
end

function PACK(states::Tuple)
    pack(predicate) = foldl(
        (r, s) -> r * EXP(1) + Int(predicate(s)),
        states;
        init = big(0)
    )
    return (
        WIDTH = length(states),
        VALUE = pack(s -> s == T),
        VALIDITY = pack(s -> s != U),
        UNKNOWN = pack(s -> s == U),
        NAND = NAND(states...),
        NAND = NAND(states...)
    )
end

function BIND(frame::AbstractString)
    extracted = EXTRACT(frame)
    checks = (
        FRAME = extracted.FRAME,
        AXIS = Set(extracted.AXIS) ==
            Set((
                ("X", "UNIT"),
                ("Y", "SHA"),
                ("Z", "GITHISTORY")
            )) ? T : F,
        STATIONS = Set(extracted.STATIONS) ==
            Set((
                ("A", "SQUARE(n)"),
                ("B", "CONST(cg)"),
                ("C", "FACTORIAL(n)")
            )) ? T : F,
        STREAM = Set(extracted.STREAM) ==
            Set((
                ("A", "relay1.html"),
                ("B", "relay2.html"),
                ("C", "relay3.html")
            )) ? T : F,
        RETURN = extracted.RETURN ==
            ("-@CTX(LEAF[STREAM[n²][cg][n!]])",) ? T : F
    )
    return (
        INFORMATION = extracted,
        REG = PACK(values(checks)),
        FEEDBACK = (
            SYNTAX = NAND(values(checks)...),
            ARTIFACT = U,
            SHA = U,
            GITHISTORY = U,
            DOT = U,
            JULIA_RUNTIME = U
        ),
        POLICY = (
            RAW_MUTATION = F,
            RENDER = F,
            REENCODE = F,
            REMOTE_WRITE = F,
            AUTO_APPROVAL = F,
            SELF_APPROVAL = F,
            CONFIDENCE_DELTA = 0
        ),
        RETURN = "-@CTX(LEAF[STREAM[n²][cg][n!]])"
    )
end

const APPEND_FRAME = raw"""
APPEND[ONLY]

@ [IMPORT RE]

[REG
    #ENGINE = JULIA_REGEX
    #MODE = REWIRE_ONLY
    #SOURCE = OPAQUE
]

[ASSERT
    INFORMATION != FEEDBACK
    U != F
    RAW_MUTATION = F
    RENDER = F
    REENCODE = F
    REMOTE_WRITE = F
    AUTO_APPROVAL = F
    SELF_APPROVAL = F
    CONFIDENCE_DELTA = 0
]

[RETURN]
-@CTX(LEAF[STREAM[n²][cg][n!]])

% [fi]
"""

end # module CTX_RE

# Explicit invocation only:
# CTX_RE.BIND(CTX_FRAME.FRAME)
#
# return https://claude.ai/artifact/RsWoknCJk7jhczTvRECvPv
# else   https://claude.ai/artifact/TkTHaRCCwvcquD1W1mWfA3
#
# -@CTX(LEAF[STREAM[n²][cg][n!]])
# % [fi]

# ---------------------------------------------------------------------------
# APPEND[ONLY] — ARTIFACT RETURN / ELSE
# URLs are opaque references, not fetched content.
# ARTIFACT_VERIFIED = U
# JULIA_RUNTIME_VERIFIED = U
module CTX_RELAY

using ..CTX_RE

const ARTIFACT = (
    RETURN = "https://claude.ai/artifact/RsWoknCJk7jhczTvRECvPv",
    ELSE   = "https://claude.ai/artifact/TkTHaRCCwvcquD1W1mWfA3"
)

function REWIRE(frame::AbstractString)
    ctx = CTX_RE.BIND(frame)
    state = ctx.REG.NAND
    ref = if state == CTX_RE.T
        ARTIFACT.RETURN
    else
        ARTIFACT.ELSE
    end
    return (
        CTX = ctx,
        REG = (
            STATE = string(state),
            VALUE = ctx.REG.VALUE,
            VALIDITY = ctx.REG.VALIDITY,
            UNKNOWN = ctx.REG.UNKNOWN
        ),
        ARTIFACT = (
            REF = ref,
            RETURN = ARTIFACT.RETURN,
            ELSE = ARTIFACT.ELSE,
            VERIFIED = CTX_RE.U
        ),
        FEEDBACK = (
            SYNTAX = state,
            SHA = CTX_RE.U,
            DELIVERY = CTX_RE.U,
            REMOTE_SESSION = CTX_RE.U
        ),
        POLICY = (
            RAW_MUTATION = CTX_RE.F,
            RENDER = CTX_RE.F,
            REENCODE = CTX_RE.F,
            NETWORK_ACCESS = CTX_RE.F,
            REMOTE_WRITE = CTX_RE.F,
            AUTO_APPROVAL = CTX_RE.F,
            SELF_APPROVAL = CTX_RE.F,
            CONFIDENCE_DELTA = 0
        ),
        RETURN = ref
    )
end

const FRAME = raw"""
APPEND[ONLY]

@ [IMPORT RE]

[ARTIFACT
    RETURN = https://claude.ai/artifact/RsWoknCJk7jhczTvRECvPv
    ELSE   = https://claude.ai/artifact/TkTHaRCCwvcquD1W1mWfA3
]

[REG
    T = RETURN
    F = ELSE
    U = ELSE
]

[ASSERT
    U != F
    INFORMATION != FEEDBACK
    REFERENCE_ONLY = T
    ARTIFACT_VERIFIED = U
    RAW_MUTATION = F
    RENDER = F
    NETWORK_ACCESS = F
    AUTO_APPROVAL = F
]

[RETURN]
-@CTX(LEAF[STREAM[n²][cg][n!]])

% [fi]
"""

end # module CTX_RELAY

# Explicit invocation:
# STD_OUT = CTX_RELAY.REWIRE(CTX_FRAME.FRAME)
# println(STD_OUT.RETURN)
#
# T → RETURN
# F → ELSE
# U → ELSE
# Same destination does not imply F == U.
# Neither artifact fetched, modified or executed.
#
# The two frames (CTX_FRAME.FRAME and CTX_RELAY.FRAME) are joined in frame.ts by three channels:
# MSG, tel:///, and תפר.bidi, woven into one strand.
#
# % [fi]

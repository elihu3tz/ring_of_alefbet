# Node.jl
# SCH-K3 / R-RUNTIME / REVERSE TAIL RECURSION
# Linux xattr / V8 / Asia/Jerusalem

const N = 1
const IDENT = UInt8(1) << N

const PATH = "appsscript.json"

const ATTR_ID = "user.library-file-id"
const ATTR_VERSION = "user.library-file-version"

const FILE_ID =
    "libfile_fde3_f-f94330a8c7e081919281437a21e2283f_f3fd0279ebb88191b30ae5ac1a5353d2"

const VERSION = "0"

# ── XATTR / READ ──────────────────────────────────────

function get_xattr(path, key)
    size = ccall(
        :getxattr,
        Cssize_t,
        (Cstring, Cstring, Ptr{Cvoid}, Csize_t),
        path, key, C_NULL, 0
    )

    size >= 0 || error("getxattr failed: $key")

    buffer = Vector{UInt8}(undef, size)

    result = ccall(
        :getxattr,
        Cssize_t,
        (Cstring, Cstring, Ptr{UInt8}, Csize_t),
        path, key, buffer, length(buffer)
    )

    @assert result == size

    return String(buffer)
end

# ── XATTR / WRITE ─────────────────────────────────────

function set_xattr(path, key, value)
    buffer = collect(codeunits(value))

    result = ccall(
        :setxattr,
        Cint,
        (Cstring, Cstring, Ptr{UInt8}, Csize_t, Cint),
        path, key, buffer, length(buffer), 0
    )

    @assert result == 0

    return true
end

# ── R-RUNTIME / REVERSE ───────────────────────────────

function R(frames::Tuple, i::Int = length(frames))

    i == 0 && return (
        ident = IDENT,
        result = true,
        exit = 0
    )

    frame = frames[i]

    @assert frame()

    println("CHNK|R|$IDENT|frame|$i|T")

    return R(frames, i - 1)
end

# ── FRAME STACK ───────────────────────────────────────

function runtime(manifest::AbstractString)

    frames = (

        # FRAME 1 / VERIFY / RETURN

        () -> begin
            @assert get_xattr(PATH, ATTR_ID) == FILE_ID
            @assert get_xattr(PATH, ATTR_VERSION) == VERSION
            true
        end,

        # FRAME 2 / IDENT

        () -> set_xattr(
            PATH,
            ATTR_ID,
            FILE_ID
        ),

        # FRAME 3 / VERSION

        () -> set_xattr(
            PATH,
            ATTR_VERSION,
            VERSION
        ),

        # FRAME 4 / MANIFEST / TAIL

        () -> begin
            @assert isfile(PATH)
            @assert strip(read(PATH, String)) == strip(manifest)
            @assert get_xattr(PATH, ATTR_ID) == FILE_ID
            true
        end
    )

    return R(frames)
end

# ── TAIL / INPUT ──────────────────────────────────────
# FRAME 4 -> FRAME 3 -> FRAME 2 -> FRAME 1 -> RETURN

runtime(raw"""
{
  "timeZone": "Asia/Jerusalem",
  "dependencies": {},
  "exceptionLogging": "STACKDRIVER",
  "runtimeVersion": "V8",
  "oauthScopes": [
    "https://www.googleapis.com/auth/script.scriptapp"
  ]
}
""")

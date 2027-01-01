# server.jl — MCP server els-elihu3tz: stdio, JSON-RPC 2.0, read-only.
# Built from the owner's JSON (els-elihu3tz.json) and the owner's commit list (commits.txt),
# both kept verbatim beside this file. Base Julia only (Downloads is a stdlib, no packages).
# stdout carries MCP messages only; CHNK lines go to stderr.
# usage: julia --startup-file=no server.jl      (GITHUB_TOKEN in the env for a private repo)

using Downloads
using Base64

module MiniJSON
export parse_json, json, Obj, obj

struct Obj
    kv::Vector{Pair{String,Any}}
end
obj(p::Pair...) = Obj(Pair{String,Any}[String(first(x)) => last(x) for x in p])

const NUMCH = Set(codeunits("+-0123456789.eE"))

function parse_json(str::AbstractString)
    s = String(str)
    i = Ref(1)
    v = _val(s, i)
    _skip(s, i)
    i[] <= ncodeunits(s) && error("trailing data at byte $(i[])")
    return v
end

function _skip(s, i)
    while i[] <= ncodeunits(s) && codeunit(s, i[]) in (0x20, 0x09, 0x0a, 0x0d)
        i[] += 1
    end
end

function _val(s, i)
    _skip(s, i)
    i[] > ncodeunits(s) && error("unexpected end of input")
    c = codeunit(s, i[])
    c == UInt8('{') && return _obj(s, i)
    c == UInt8('[') && return _arr(s, i)
    c == UInt8('"') && return _str(s, i)
    c == UInt8('t') && (_lit(s, i, "true"); return true)
    c == UInt8('f') && (_lit(s, i, "false"); return false)
    c == UInt8('n') && (_lit(s, i, "null"); return nothing)
    return _num(s, i)
end

function _lit(s, i, w)
    n = ncodeunits(w)
    ok = i[] + n - 1 <= ncodeunits(s) && all(codeunit(s, i[] + k - 1) == codeunit(w, k) for k in 1:n)
    ok || error("bad literal at byte $(i[])")
    i[] += n
end

function _num(s, i)
    st = i[]
    while i[] <= ncodeunits(s) && codeunit(s, i[]) in NUMCH
        i[] += 1
    end
    t = s[st:i[]-1]
    isempty(t) && error("bad value at byte $st")
    x = tryparse(Int64, t)
    return x === nothing ? Base.parse(Float64, t) : x
end

_validcp(cp::UInt32) = cp < 0xd800 || (0xdfff < cp <= 0x10ffff)

function _str(s, i)
    i[] += 1
    io = IOBuffer()
    while true
        i[] > ncodeunits(s) && error("unterminated string")
        c = codeunit(s, i[])
        if c == UInt8('"')
            i[] += 1
            return String(take!(io))
        elseif c == UInt8('\\')
            e = codeunit(s, i[] + 1)
            i[] += 2
            if e == UInt8('u')
                u = Base.parse(UInt32, s[i[]:i[]+3]; base = 16)
                i[] += 4
                cp = u
                if 0xd800 <= u <= 0xdbff && i[] + 5 <= ncodeunits(s) &&
                   codeunit(s, i[]) == UInt8('\\') && codeunit(s, i[] + 1) == UInt8('u')
                    lo = Base.parse(UInt32, s[i[]+2:i[]+5]; base = 16)
                    if 0xdc00 <= lo <= 0xdfff
                        cp = 0x00010000 + ((u - 0xd800) << 10) + (lo - 0xdc00)
                        i[] += 6
                    end
                end
                print(io, _validcp(cp) ? Char(cp) : '\ufffd')
            else
                b = e == UInt8('n') ? 0x0a : e == UInt8('t') ? 0x09 : e == UInt8('r') ? 0x0d :
                    e == UInt8('b') ? 0x08 : e == UInt8('f') ? 0x0c : e
                write(io, b)
            end
        else
            write(io, c)
            i[] += 1
        end
    end
end

function _obj(s, i)
    i[] += 1
    d = Dict{String,Any}()
    _skip(s, i)
    if codeunit(s, i[]) == UInt8('}')
        i[] += 1
        return d
    end
    while true
        _skip(s, i)
        codeunit(s, i[]) == UInt8('"') || error("expected a key at byte $(i[])")
        k = _str(s, i)
        _skip(s, i)
        codeunit(s, i[]) == UInt8(':') || error("expected : at byte $(i[])")
        i[] += 1
        d[k] = _val(s, i)
        _skip(s, i)
        c = codeunit(s, i[])
        i[] += 1
        c == UInt8('}') && return d
        c == UInt8(',') || error("expected , or } at byte $(i[]-1)")
    end
end

function _arr(s, i)
    i[] += 1
    a = Any[]
    _skip(s, i)
    if codeunit(s, i[]) == UInt8(']')
        i[] += 1
        return a
    end
    while true
        push!(a, _val(s, i))
        _skip(s, i)
        c = codeunit(s, i[])
        i[] += 1
        c == UInt8(']') && return a
        c == UInt8(',') || error("expected , or ] at byte $(i[]-1)")
    end
end

json(x) = (io = IOBuffer(); _w(io, x); String(take!(io)))

_w(io, ::Nothing) = print(io, "null")
_w(io, x::Bool) = print(io, x ? "true" : "false")
_w(io, x::Integer) = print(io, x)
_w(io, x::AbstractFloat) = isfinite(x) ? print(io, x) : print(io, "null")
_w(io, x::AbstractString) = _wstr(io, x)
function _w(io, x::Obj)
    print(io, '{')
    for (n, (k, v)) in enumerate(x.kv)
        n > 1 && print(io, ',')
        _wstr(io, k); print(io, ':'); _w(io, v)
    end
    print(io, '}')
end
function _w(io, x::AbstractDict)
    print(io, '{')
    for (n, k) in enumerate(sort!(collect(keys(x))))
        n > 1 && print(io, ',')
        _wstr(io, string(k)); print(io, ':'); _w(io, x[k])
    end
    print(io, '}')
end
function _w(io, x::Union{AbstractVector,Tuple})
    print(io, '[')
    for (n, v) in enumerate(x)
        n > 1 && print(io, ',')
        _w(io, v)
    end
    print(io, ']')
end

function _wstr(io, s)
    print(io, '"')
    for c in s
        if c == '"'
            print(io, "\\\"")
        elseif c == '\\'
            print(io, "\\\\")
        elseif c == '\n'
            print(io, "\\n")
        elseif c == '\r'
            print(io, "\\r")
        elseif c == '\t'
            print(io, "\\t")
        elseif c < ' '
            print(io, "\\u", string(UInt32(c); base = 16, pad = 4))
        else
            print(io, c)
        end
    end
    print(io, '"')
end

end # module MiniJSON

using .MiniJSON

const HERE = @__DIR__
const CFG = parse_json(read(joinpath(HERE, "els-elihu3tz.json"), String))
const NAME = CFG["name"]                    # owner: "els-elihu3tz"
const RUN_URI = CFG["resource_uri"]         # owner: the run 51154911015
const RUNTIME = get(CFG, "runtime", nothing) # owner: ".els" (no MCP field of that name: kept as given, in _meta)
const ROOT = get(CFG, "root", nothing)       # owner: "@elihu3tz" (no MCP field of that name: kept as given, in _meta)
const PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")

const API = let m = match(r"^(https://api\.github\.com/repos/[^/]+/[^/]+)/", RUN_URI)
    m === nothing ? "" : m[1]
end

# The owner's commit list: "<sha> <author> | <message>", one per line, verbatim.
const COMMITS = let v = Tuple{String,String,String}[]
    p = joinpath(HERE, "commits.txt")
    if isfile(p)
        for l in eachline(p)
            m = match(r"^([0-9a-f]{7,40}) (.*?) \| (.*)$", l)
            m === nothing || push!(v, (String(m[1]), String(m[2]), String(m[3])))
        end
    end
    v
end

# .mos.fet link, in the same form as the names in mos/els.mos.fet
moslink(sha) = ".els/ymlc.pack@github.com/elihu3tz.ymlc/" * sha
commit_uri(sha) = API * "/commits/" * sha

# The owner's mount lines (mount.chnk, verbatim): "CHNK|mount|source|artifact:<id>", "CHNK|mount|target|<path>".
const MOUNT = let d = Dict{String,String}()
    p = joinpath(HERE, "mount.chnk")
    if isfile(p)
        for l in eachline(p)
            f = split(l, '|')
            length(f) >= 4 && f[1] == "CHNK" && f[2] == "mount" && f[3] in ("source", "target") &&
                (d[String(f[3])] = String(join(f[4:end], '|')))
        end
    end
    d
end
const ARTIFACT_ID = let m = match(r"^artifact:([0-9]+)$", get(MOUNT, "source", ""))
    m === nothing ? "" : String(m[1])
end
const ARTIFACT_URI = isempty(ARTIFACT_ID) ? "" : API * "/actions/artifacts/" * ARTIFACT_ID
# The target is taken relative to the server's cwd (the workflow runs it in elihu3tz.ymlc).
const MOUNT_TARGET = get(MOUNT, "target", "")
mount_dir() = isempty(MOUNT_TARGET) ? "" : abspath(MOUNT_TARGET)

function mounted_files()
    d = mount_dir()
    (isempty(d) || !isdir(d)) && return String[]
    v = String[]
    for (root, _, files) in walkdir(d), f in files
        push!(v, joinpath(root, f))
    end
    sort!(v)
end
file_uri(p) = "file://" * p

const URIS = Set{String}([RUN_URI; [commit_uri(c[1]) for c in COMMITS];
                          isempty(ARTIFACT_URI) ? String[] : [ARTIFACT_URI]])

chnk(parts...) = (println(stderr, join(("CHNK", NAME, "server", parts...), '|')); flush(stderr))

function gh_get(url)
    h = Pair{String,String}["Accept" => "application/vnd.github+json",
                            "User-Agent" => String(NAME),
                            "X-GitHub-Api-Version" => "2022-11-28"]
    t = get(ENV, "GITHUB_TOKEN", get(ENV, "GH_TOKEN", ""))
    isempty(t) || push!(h, "Authorization" => "Bearer " * t)
    io = IOBuffer()
    r = Downloads.request(url; method = "GET", headers = h, output = io, throw = false)
    body = String(take!(io))
    if r isa Downloads.Response
        chnk("GET", url, "http=$(r.status)", "bytes=$(ncodeunits(body))")
        return (r.status, body, "")
    else
        err = sprint(showerror, r)
        chnk("GET", url, "http=0", "error")
        return (0, body, err)
    end
end

function resource_list()
    r = Any[obj("uri" => RUN_URI, "name" => NAME, "title" => "run " * basename(RUN_URI),
                "mimeType" => "application/json",
                "_meta" => obj("runtime" => RUNTIME, "root" => ROOT))]
    for (sha, author, msg) in COMMITS
        push!(r, obj("uri" => commit_uri(sha), "name" => moslink(sha),
                     "title" => "$sha $author | $msg", "mimeType" => "application/json"))
    end
    if !isempty(ARTIFACT_URI)
        push!(r, obj("uri" => ARTIFACT_URI, "name" => "artifact:" * ARTIFACT_ID,
                     "title" => "mount source artifact:" * ARTIFACT_ID, "mimeType" => "application/json",
                     "_meta" => obj("mount_target" => MOUNT_TARGET)))
    end
    for f in mounted_files()
        push!(r, obj("uri" => file_uri(f), "name" => joinpath(MOUNT_TARGET, relpath(f, mount_dir())),
                     "mimeType" => "application/octet-stream", "size" => filesize(f)))
    end
    return r
end

function read_file_resource(uri)
    p = uri[ncodeunits("file://")+1:end]
    p in mounted_files() || return nothing
    data = read(p)
    s = String(copy(data))
    return isvalid(s) ?
        obj("uri" => uri, "mimeType" => "text/plain", "text" => s) :
        obj("uri" => uri, "mimeType" => "application/octet-stream", "blob" => base64encode(data))
end

function mount_status()
    d = mount_dir()
    fs = mounted_files()
    lines = String[
        "CHNK|$NAME|mount|source|" * get(MOUNT, "source", "none"),
        "CHNK|$NAME|mount|target|" * (isempty(MOUNT_TARGET) ? "none" : MOUNT_TARGET),
        "CHNK|$NAME|mount|dir|" * (isempty(d) ? "none" : d) * "|exists=" * string(!isempty(d) && isdir(d)),
        "CHNK|$NAME|mount|files=" * string(length(fs)) * "|bytes=" * string(sum(filesize, fs; init = 0)),
    ]
    # The owner's expected contents (mount.expected, verbatim): "<bytes>\t<path>" per line.
    ep = joinpath(HERE, "mount.expected")
    seen = Set{String}()
    if isfile(ep)
        for l in eachline(ep)
            m = match(r"^([0-9]+)\t(.+)$", l)
            m === nothing && continue
            want = Base.parse(Int, m[1]); rel = String(m[2]); push!(seen, rel)
            f = isempty(d) ? "" : joinpath(d, rel)
            got = (!isempty(f) && isfile(f)) ? filesize(f) : -1
            push!(lines, "CHNK|$NAME|mount|expected|" * rel * "|want=" * string(want) * "|got=" *
                         (got < 0 ? "missing" : string(got)) * "|" * (got < 0 ? "missing" : got == want ? "match" : "differs"))
        end
    end
    for f in fs
        rel = relpath(f, d)
        rel in seen || push!(lines, "CHNK|$NAME|mount|extra|" * rel * "|" * string(filesize(f)))
    end
    return join(lines, '\n')
end

const TOOLS = Any[
    obj("name" => "read_run",
        "title" => "Read run " * basename(RUN_URI),
        "description" => "GET " * RUN_URI * " (read-only).",
        "inputSchema" => obj("type" => "object", "properties" => obj(), "additionalProperties" => false),
        "annotations" => obj("readOnlyHint" => true, "openWorldHint" => true)),
    obj("name" => "read_commit",
        "title" => "Read one of the owner's listed commits",
        "description" => "GET " * API * "/commits/<sha> for a sha from commits.txt (read-only).",
        "inputSchema" => obj("type" => "object",
                             "properties" => obj("sha" => obj("type" => "string", "enum" => Any[c[1] for c in COMMITS])),
                             "required" => Any["sha"], "additionalProperties" => false),
        "annotations" => obj("readOnlyHint" => true, "openWorldHint" => true)),
    obj("name" => "mount_status",
        "title" => "Mount of the owner's mount.chnk source into its target",
        "description" => "Lists what is at the mount target (relative to the server's cwd) as CHNK lines (read-only).",
        "inputSchema" => obj("type" => "object", "properties" => obj(), "additionalProperties" => false),
        "annotations" => obj("readOnlyHint" => true, "openWorldHint" => false)),
]

send(x) = (println(stdout, json(x)); flush(stdout))
reply(id, result) = send(obj("jsonrpc" => "2.0", "id" => id, "result" => result))
fail(id, code, msg) = send(obj("jsonrpc" => "2.0", "id" => id, "error" => obj("code" => code, "message" => msg)))

function tool_result(st, body, err)
    text = st == 0 ? err : body
    return obj("content" => Any[obj("type" => "text", "text" => text)],
               "isError" => st != 200,
               "_meta" => obj("http_status" => st))
end

function handle(m)
    if !(m isa AbstractDict)
        fail(nothing, -32600, "Invalid Request")
        return
    end
    hasid = haskey(m, "id")
    id = get(m, "id", nothing)
    meth = get(m, "method", nothing)
    p = get(m, "params", nothing)
    p isa AbstractDict || (p = Dict{String,Any}())
    if !(meth isa AbstractString)
        hasid && fail(id, -32600, "Invalid Request")
        return
    end
    if !hasid                       # a notification (notifications/initialized and others): no answer
        chnk("notification", meth)
        return
    end
    if meth == "initialize"
        v = get(p, "protocolVersion", "")
        v = v in PROTOCOLS ? v : PROTOCOLS[1]
        reply(id, obj("protocolVersion" => v,
                      "capabilities" => obj("resources" => obj(), "tools" => obj()),
                      "serverInfo" => obj("name" => NAME, "version" => "0.1.0"),
                      "instructions" => "Read-only. Serves the owner's resource_uri and the owner's listed commits; " *
                                        "runtime " * string(RUNTIME) * ", root " * string(ROOT) * " as given."))
    elseif meth == "ping"
        reply(id, obj())
    elseif meth == "resources/list"
        reply(id, obj("resources" => resource_list()))
    elseif meth == "resources/templates/list"
        reply(id, obj("resourceTemplates" => Any[]))
    elseif meth == "resources/read"
        uri = get(p, "uri", "")
        if uri isa AbstractString && startswith(uri, "file://")
            c = read_file_resource(uri)
            c === nothing ? fail(id, -32002, "Resource not found: " * uri) : reply(id, obj("contents" => Any[c]))
            return
        end
        if !(uri isa AbstractString) || !(uri in URIS)
            fail(id, -32002, "Resource not found: " * string(uri))
            return
        end
        st, body, err = gh_get(uri)
        if st == 0
            fail(id, -32603, err)
        else
            reply(id, obj("contents" => Any[obj("uri" => uri, "mimeType" => "application/json", "text" => body,
                                                "_meta" => obj("http_status" => st))]))
        end
    elseif meth == "tools/list"
        reply(id, obj("tools" => TOOLS))
    elseif meth == "tools/call"
        name = get(p, "name", "")
        args = get(p, "arguments", nothing)
        args isa AbstractDict || (args = Dict{String,Any}())
        if name == "read_run"
            reply(id, tool_result(gh_get(RUN_URI)...))
        elseif name == "read_commit"
            sha = get(args, "sha", "")
            if sha isa AbstractString && any(c -> c[1] == sha, COMMITS)
                reply(id, tool_result(gh_get(commit_uri(sha))...))
            else
                fail(id, -32602, "sha is not in commits.txt: " * string(sha))
            end
        elseif name == "mount_status"
            reply(id, obj("content" => Any[obj("type" => "text", "text" => mount_status())], "isError" => false))
        else
            fail(id, -32602, "Unknown tool: " * string(name))
        end
    else
        fail(id, -32601, "Method not found: " * meth)
    end
end

function main()
    chnk("name", string(NAME))
    chnk("runtime", string(RUNTIME))
    chnk("root", string(ROOT))
    chnk("resource_uri", RUN_URI)
    chnk("commits", string(length(COMMITS)))
    chnk("mount", "source", get(MOUNT, "source", "none"), "target", isempty(MOUNT_TARGET) ? "none" : MOUNT_TARGET,
         "files=" * string(length(mounted_files())))
    chnk("julia", string(VERSION))
    for line in eachline(stdin)
        isempty(strip(line)) && continue
        m = try
            parse_json(line)
        catch e
            fail(nothing, -32700, "Parse error: " * sprint(showerror, e))
            continue
        end
        try
            handle(m)
        catch e
            id = m isa AbstractDict ? get(m, "id", nothing) : nothing
            fail(id, -32603, "Internal error: " * sprint(showerror, e))
        end
    end
    chnk("stdin", "eof", "exit=0")
end

main()

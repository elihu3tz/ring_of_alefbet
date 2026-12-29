# host.jl: the forward way of Node.jl-Node.js.mos.fet, from the side of Node.jl. Base Julia and its stdlibs only.
# It asks Node.js (node_adapter.mjs) over HTTP and looks for the root's lines, verbatim, in the answers.
using Downloads
const URI = get(ENV, "ADAPTER_URI", "http://127.0.0.1:8762")
ask(path) = String(take!(Downloads.download(URI * path, IOBuffer())))
const status, root = ask("/els_status"), split(ask("/root"), '\n'; keepempty=false)
bad = 0
for key in ("uri", "uuid", "namespace.uuid")
    line = root[findfirst(startswith(key * " = "), root)]
    ok = occursin("\"" * key * "\": \"" * split(line, " = "; limit=2)[2] * "\"", status)
    global bad += !ok
    println("CHNK|Node.jl -> Node.js|GET /els_status|verbatim ", ok ? "==" : "!=", "|", line)
end
exit(bad == 0 ? 0 : 125)

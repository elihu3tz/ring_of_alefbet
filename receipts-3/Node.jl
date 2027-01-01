# Node.jl <github-receipts.json> <gitnote> <out>: Node.jl side, ident=8, in Julia. The same normal form as node.js. exit 0 read, 125 a side is short.
using SHA
a, b, out = ARGS
const C = ["sha", "date", "msg"]; const R = ["databaseId", "status", "conclusion", "createdAt", "displayTitle"]
function side(f)
    o = [m.match for m in eachmatch(r"\{[^{}]*\}", read(f, String))]
    val(x, k) = String(strip(match(Regex("\"$k\"\\s*:\\s*(\"[^\"]*\"|null|[0-9]+)"), x).captures[1], '"'))
    pick(K) = [[val(x, k) for k in K] for x in o if occursin(Regex("\"$(K[1])\"\\s*:"), x)]
    pick(C), pick(R)
end
(ca, ra), (cb, rb) = side(a), side(b); L = String[]
for (s, c, r) in (("file", ca, ra), ("gitnote", cb, rb))
    append!(L, [join([s; "commit"; x], "|") for x in c]); append!(L, [join([s; "run"; x], "|") for x in r])
end
push!(L, "commits|$(count(((x, y),) -> x == y, zip(ca, cb)))/$(length(ca))", "run ids|$(count(((x, y),) -> x[1] == y[1], zip(ra, rb)))/$(length(ra))")
for (x, y) in zip(ra, rb), j in eachindex(R)
    x[j] == y[j] || push!(L, "run $(x[1])|$(R[j])|file=$(x[j])|gitnote=$(y[j])")
end
write(out, join(L, "\n") * "\n")
println("CHNK|Node.jl|ident=8|v", VERSION, "|lines=", length(L), "|sha256=", bytes2hex(sha256(read(out))))
exit(all(x -> length(x) == 10, (ca, cb, ra, rb)) ? 0 : 125)

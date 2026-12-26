# target .jl: same jsonl in -> jsonl out as contact.js, std only
const D = @__DIR__
addr = Dict{String,NTuple{3,String}}()
for l in eachline(joinpath(D, "addr.cells"))
    m = match(r"^(tel:///\S+) addr=([01]{8})\|hex=([0-9A-F]{2})\|dec=(\d+)", l)
    m === nothing || (addr[m[1]] = (m[2], m[3], m[4]))
end
contacts = match(r"\"contacts\":(\d+)", read(joinpath(D, "inkbox.jsonl"), String))[1]
for l in eachline(joinpath(D, "requests.jsonl"))
    isempty(l) && continue
    uri = match(r"\"uri\":\"([^\"]+)\"", l)[1]
    op = match(r"\"operation\":\"([^\"]+)\"", l)[1]
    a = addr[uri]
    print("{\"uri\":\"$uri\",\"operation\":\"$op\",\"addr\":\"$(a[1])\",\"hex\":\"$(a[2])\",\"dec\":$(a[3]),\"contacts\":$contacts,\"contact_id\":null}\n")
end

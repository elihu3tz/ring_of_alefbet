# host.jl: the owner's Node.jl (scripts/Node.jl of ma/main, unchanged), checked by its git blob sha1 and run as r-smoke.
using SHA
const NODEJL = joinpath(ENV["NODEJL"], "scripts", "Node.jl")
const PIN = "d48bea86ace122ca970a78bfe46b0f751c459d6b"
b = read(NODEJL)
id = bytes2hex(sha1(vcat(codeunits("blob $(length(b))\0"), b)))
println("CHNK|Node.jl|sha1|", id, id == PIN ? "==" : "!=", PIN); flush(stdout)
id == PIN || exit(125)
exit(run(ignorestatus(`$(Base.julia_cmd()) --project=$(Base.active_project()) --startup-file=no $NODEJL r-smoke`)).exitcode)

#!/usr/bin/env julia

# main.x: executable entry point, bound to the existing Node.jl (scripts/Node.jl of ma/main, unchanged).
# As plumbing/host.jl does: check Node.jl by its git blob sha1, run it as r-smoke, then open main.jl.
# NODEJL is the folder that holds scripts/Node.jl. The lines of Node.jl go to stderr, the result to stdout.
using SHA

const NODEJL = joinpath(get(ENV, "NODEJL", @__DIR__), "scripts", "Node.jl")
const PIN = "d48bea86ace122ca970a78bfe46b0f751c459d6b"

function node()
    isfile(NODEJL) || (println(stderr, "CHNK|Node.jl|path|", NODEJL, "|exit=125"); return 125)
    b = read(NODEJL)
    id = bytes2hex(sha1(vcat(codeunits("blob $(length(b))\0"), b)))
    println(stderr, "CHNK|Node.jl|sha1|", id, id == PIN ? "==" : "!=", PIN)
    id == PIN || return 125
    project = joinpath(dirname(NODEJL), "NodeRuntime")
    cmd = `$(Base.julia_cmd()) --project=$project --startup-file=no $NODEJL r-smoke`
    code = run(pipeline(ignorestatus(cmd), stdout = stderr)).exitcode
    println(stderr, "CHNK|Node.jl|r-smoke|exit=", code)
    return code
end

let code = node()
    code == 0 || exit(code)
end

include(joinpath(@__DIR__, "main.jl"))
main()

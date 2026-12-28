# main.jl: opened by main.x. Holds the --route part of the patch; the other modules join here when their sources arrive.
include(joinpath(@__DIR__, "tel_routes.jl"))
using .TelRoutes

# Same text as JSON.stringify(value, null, 2).
quoted(s) = string('"', replace(s, "\\" => "\\\\", "\"" => "\\\"", "\n" => "\\n", "\r" => "\\r", "\t" => "\\t"), '"')
json(io, value::AbstractString, _) = print(io, quoted(value))
json(io, value::Bool, _) = print(io, value)
function json(io, value::AbstractVector, pad)
    isempty(value) && return print(io, "[]")
    println(io, "[")
    for (i, item) in enumerate(value)
        print(io, pad, "  ")
        json(io, item, pad * "  ")
        println(io, i < length(value) ? "," : "")
    end
    print(io, pad, "]")
end
function json(io, value::NamedTuple, pad)
    println(io, "{")
    for (i, (key, item)) in enumerate(pairs(value))
        print(io, pad, "  ", quoted(string(key)), ": ")
        json(io, item, pad * "  ")
        println(io, i < length(value) ? "," : "")
    end
    print(io, pad, "}")
end

function main(args = ARGS)
    try
        (length(args) == 2 && args[1] == "--route") || error("usage: main.x --route tel:///<letter>")
        json(stdout, resolve_tel_route(args[2]), "")
        println()
    catch err
        println(stderr, "💥 Application failed: ", err isa ErrorException ? err.msg : sprint(showerror, err))
        exit(1)
    end
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()

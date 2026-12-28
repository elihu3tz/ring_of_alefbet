# Structural tel:/// routing (port of tel_routes.js). No dialing, waking, fetching or traversal.
module TelRoutes

export load_tel_graph, resolve_tel_route, tel_metadata, check_cell_input

const LETTERS = collect("אבגדהוזחטיכלמנסעפצקרשת")
const EXPECTED_ROUTES = ["tel:///$letter" for letter in LETTERS]
const SOURCE_PATH = joinpath(@__DIR__, "messages.tel")
const PIPELINE = [
    "main.x",
    "main.jl",
    "biological_computer.jl:execute",
    "biological_computer.jl:nuclearLevel",
    "biological_computer.jl:projectToBlochSphere",
    "biological_computer.jl:chromatinLevel",
    "biological_computer.jl:projectToTorus",
    "biological_computer.jl:dnaLevel",
    "biological_computer.jl:proteinLevel",
    "memory_database.jl:saveComputation",
]

# Objects are vectors of pairs, so keys keep the order the JavaScript output has.
function load_tel_graph(source_path = SOURCE_PATH)
    routes = map(filter(startswith("CHNK|msg|tel:///"), split(read(source_path, String), r"\r?\n"))) do record
        fields = split(record, '|')
        i = findfirst(startswith("payload="), fields)
        i === nothing && error("Missing opaque payload for $(fields[3])")
        (path = String(fields[3]), record = String(record),
         payload = String(chopprefix(fields[i], "payload=")), entry = "main.x")
    end
    [route.path for route in routes] == EXPECTED_ROUTES ||
        error("messages.tel must preserve the 22 original routes in order")

    # Complete undirected graph: one edge for each unordered pair, no self-loops.
    n = length(routes)
    edges = [(from = routes[i].path, to = routes[j].path, directed = false) for i in 1:n for j in i+1:n]
    return (; routes, edges)
end

function resolve_tel_route(uri, source_path = SOURCE_PATH)
    graph = load_tel_graph(source_path)
    i = findfirst(route -> route.path == uri, graph.routes)
    i === nothing && error("Unknown tel route: $uri")
    edges = filter(edge -> edge.from == uri || edge.to == uri, graph.edges)
    return merge(graph.routes[i], (; edges, pipeline = PIPELINE, schema = "database_schema.sql"))
end

# `input` is the already parsed JSON value; parsing itself belongs to the caller.
function check_cell_input(input)
    input isa AbstractDict || error("--cell-input must be a JSON object")
    for key in ("stress_level", "energy_level", "growth_signal")
        value = get(input, key, nothing)
        (value isa Real && !(value isa Bool) && isfinite(value) && 0 <= value <= 1) ||
            error("Explicit $key in [0,1] is required")
    end
    haskey(input, "tel_route") && error("tel_route is reserved for the original route metadata")
    return input
end

tel_metadata(binding) = (path = binding.path, record = binding.record, payload = binding.payload)

end # module

set -e
d=/workspace/LOCAL/foldo1-inventory
mkdir -p "$d"
cat > "$d/inventory.jl" <<'EOF'
using RData

path = isempty(ARGS) ? "/mnt/elihu3tz/mos/workspace/x.RData" : ARGS[1]
if !isfile(path)
    println("INVENTORY | U | file unavailable: ", path)
    exit(2)
end
objs = load(path)
for name in sort!(collect(keys(objs)))
    println(name, " :: ", typeof(objs[name]))
end
println("INVENTORY | T | objects=", length(objs))
EOF
julia=/workspace/LOCAL/foldo1-name-test/julia-1.10.10/bin/julia
"$julia" --startup-file=no --project="$d" -e 'using Pkg; Pkg.add("RData")' > "$d/setup.log" 2>&1

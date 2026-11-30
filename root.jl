# root.jl — binds one root to the Julia engine: root = mnt/elihu3tz = owner.
#
#   include("root.jl")
#   ROOT_STATE            # :T the root is there, :U it is not mounted (nothing is read, nothing is guessed)
#   objs = load_rdata("mos/workspace/x.RData")
#
# Read only. Nothing is created, moved or deleted under the root.
# A path that leaves the root is refused. The root is never replaced by another directory.

const ROOT  = "/mnt/elihu3tz"      # root = mnt/elihu3tz
const OWNER = "elihu3tz"           # = owner: the root belongs to the owner, the engine only reads it

# T: the root is a directory here. U: it is not mounted. There is no F: an absent mount is unknown, not false.
const ROOT_STATE = isdir(ROOT) ? :T : :U

"""
    under_root(rel) -> String

The absolute path of `rel` under the root. Throws if `rel` is absolute or climbs out of the root.
"""
function under_root(rel::AbstractString)
    isabspath(rel) && throw(ArgumentError("give a path under the root, not an absolute one: $rel"))
    full = normpath(joinpath(ROOT, rel))
    (full == ROOT || startswith(full, ROOT * "/")) ||
        throw(ArgumentError("the path leaves the root: $rel"))
    return full
end

"""
    load_rdata(rel) -> Union{Dict, Nothing}

Reads one .RData / .rda / .rds file under the root with RData.jl.
Returns `nothing` when the root is not mounted or the file is not there (U), and says which.
"""
function load_rdata(rel::AbstractString)
    if ROOT_STATE == :U
        @info "root not mounted" ROOT OWNER state = :U
        return nothing
    end
    path = under_root(rel)
    if !isfile(path)
        @info "no such file under the root" path state = :U
        return nothing
    end
    RData = Base.require(Main, :RData)          # loaded only when a file is actually read
    return Base.invokelatest(RData.load, path)
end

# one line of status when the file is included
println("CHNK|foldo1|owner|root|", ROOT, "|owner=", OWNER, "|state=", ROOT_STATE)

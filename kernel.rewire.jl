# rewire.jl -- nothing is erased, and the memory lives in a git envelope.
#
# Erasing information is the one irreversible step (Landauer), so before a file is
# written over, its content goes into the envelope: a bare git repository
# (logic/.envelope). Every version is a blob there, kept reachable by a ref
#   refs/versions/<path>/<UTC stamp>
# [T] the git envelopes are like orbitals: a natural, soft shell that files do not
#     have, and they do most of the work of memory. Identical content is ONE blob no
#     matter how many versions point at it -- the envelope is sparse by itself.
#
# (The earlier .versions/ folders are left as they are: nothing is erased.)

using Dates

const ENVELOPE = joinpath(@__DIR__, ".envelope")

envgit(args::Cmd) = `git --git-dir=$ENVELOPE $args`

function envelope!(bytes::Vector{UInt8}, path::AbstractString)
    isdir(ENVELOPE) || run(`git init -q --bare $ENVELOPE`)
    h = strip(read(pipeline(envgit(`hash-object -w --stdin`); stdin=IOBuffer(bytes)), String))
    rel = replace(relpath(abspath(path), @__DIR__), "\\" => "/")
    stamp = Dates.format(now(UTC), "yyyymmddTHHMMSSsss")
    ref, k = "refs/versions/$rel/$stamp", 0
    while success(pipeline(envgit(`rev-parse -q --verify $ref`); stdout=devnull))
        k += 1
        ref = "refs/versions/$rel/$stamp.$k"
    end
    run(envgit(`update-ref $ref $h`))
    return h
end

function in_envelope(bytes)
    isdir(ENVELOPE) || return false
    h = strip(read(pipeline(envgit(`hash-object --stdin`); stdin=IOBuffer(bytes)), String))
    return success(pipeline(envgit(`cat-file -e $h`); stderr=devnull))
end

function rewrite!(f::Function, path::AbstractString)
    if isfile(path)
        old = read(path)
        in_envelope(old) || envelope!(old, path)      # what is there now is kept first
    end
    io = IOBuffer()
    f(io)
    bytes = take!(io)
    envelope!(bytes, path)
    isfile(path) && rm(path)                           # only a name: its content is enveloped
    write(path, bytes)
    return path
end

# idles_ring.jl: closes the ring of the idles through one shared center, the owner's Node.jl.
# Owner, 2026-12-26 18:40Z: "סגור מעגל idles דרך מרכז משותף Node.jl עם הפעלת $rest = http://localhost:8787"
# Node.jl (blob d48bea8 of ma/main, unchanged, r-smoke) is loaded into this process and stays up; every request goes out from here.
# No idle speaks to another one. Each idle reads the last line of $rest/x, writes its own line with the sha2 of the line it read,
# and posts it. The first idle comes once more at the end and binds the last one: there the ring is closed.
# Runs inside the ymlc.pack shell (code/, blobs/). Exit: 0 every compared pair is equal, 125 otherwise.
using SHA, Downloads

const NODEJL = joinpath(ENV["NODEJL"], "scripts", "Node.jl")
const PIN = "d48bea86ace122ca970a78bfe46b0f751c459d6b"
const REST = get(ENV, "REST", "http://localhost:8787")
const STATUS = "http://localhost:8762/els_status"
const TYPE = "application/x-ndjson"
const SHELL = pwd()
const DIFFER = Ref(0)

say(a...) = (println("CHNK|hub|", join(a, "|")); flush(stdout))
function eq(what, got, want)
    got == want || (DIFFER[] += 1)
    say(what, string(got, got == want ? "==" : "!=", want))
end
sha2(b) = bytes2hex(sha256(b))
md5(b) = String(read(pipeline(`md5sum`; stdin=IOBuffer(b)))[1:32])
gitblob(b) = bytes2hex(sha1(vcat(codeunits("blob $(length(b))\0"), b)))

function ask(method, url, body=nothing)
    out = IOBuffer()
    r = body === nothing ? Downloads.request(url; method=method, output=out) :
        Downloads.request(url; method=method, input=IOBuffer(body), output=out, headers=["Content-Type" => TYPE])
    r.status, take!(out)
end
lines(b) = split(String(copy(b)), '\n'; keepempty=false)

eq("Node.jl|sha1", gitblob(read(NODEJL)), PIN)
DIFFER[] == 0 || exit(125)
empty!(ARGS); push!(ARGS, "r-smoke")
include(NODEJL)          # the center: its own mode r-smoke runs, then its names (PY, invoke) stay loaded
cd(SHELL)
say("center", "Node.jl", "loaded")

const DUMP = """
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "code")
from rows import ROWS, STATIONS
for s in STATIONS:
    print(s, *[r["blob"] + " " + r["path"] for r in ROWS if r["station"] == s], sep="\\t")
"""

# the two fields of the ring's blobs, path => blob: gitblob.gitignore and githistory.gitblob, checked whole by fields.py
const IGNORE = Dict{String,String}()
const HISTORY = Dict{String,String}()
const HELD = Dict{String,String}()       # path => the commit that holds it
function read_fields()
    for l in eachline(joinpath(@__DIR__, "gitblob.gitignore"))
        q = match(r"^# not\(ignore\) (.+?) -- idle \S+, blob ([0-9a-f]{40}) ", l)
        q === nothing || (IGNORE[String(q[1])] = String(q[2]))
    end
    for l in eachline(joinpath(@__DIR__, "githistory.gitblob"))
        q = match(r"^# commute gitignore=(.+?)\|idle \S+\|blob ([0-9a-f]{40}) ⟵ ([0-9a-f]{40}):", l)
        q === nothing || (HISTORY[String(q[1])] = String(q[2]); HELD[String(q[1])] = String(q[3]))
    end
end

function close_ring()
    read_fields()
    try
        invoke(`$PY $(joinpath(@__DIR__, "fields.py")) check $(ENV["REPO"])`)      # Node.jl's own invoke
    catch
        DIFFER[] += 1
    end
    idles = [split(l, '\t') for l in readlines(`$PY -c $DUMP`)]
    n = length(idles)
    code, _ = ask("GET", STATUS); eq("GET $STATUS", code, 200)
    code, held = ask("GET", "$REST/x"); eq("GET $REST/x", code, 200)
    base = length(held)
    say("x", "bytes=$base", "before the ring")
    sent = String[]
    for k in 1:n+1
        row = idles[mod1(k, n)]; name = row[1]
        prev, next = idles[mod1(k - 1, n)][1], idles[mod1(k + 1, n)][1]
        code, x = ask("GET", "$REST/x")
        code == 200 || eq("GET $REST/x", code, 200)
        last = k == 1 ? "" : string(lines(x[base+1:end])[end], "\n")
        k == 1 || eq("read|$name|$prev", sha2(last), sha2(sent[end]))
        mos = String[]
        for cell in row[2:end]
            id, path = split(cell, ' '; limit=2)
            b = read(joinpath("blobs", id))
            k > n || eq("mos|$name|sha1", gitblob(b), id)
            if k <= n
                eq("gitblob.gitignore|$name|$path", get(IGNORE, path, ""), id)
                eq("githistory.gitblob|$name|$path", get(HISTORY, path, ""), id)
            end
            push!(mos, """{"blob":"$id","path":"$path","githistory":"$(get(HELD, path, ""))","md5":"$(md5(b))","sha2":"$(sha2(b))"}""")
        end
        bind = k == 1 ? "null" : "\"$(sha2(last))\""
        line = """{"index":$k,"idle":"$name","prev":"$prev","next":"$next","prev_sha2":$bind,"mos":[$(join(mos, ","))]}\n"""
        code, _ = ask("POST", "$REST/x", line)
        eq("POST|$name", code, 200)
        push!(sent, line)
    end
    write("x.channel.jsonl", join(sent))
    code, x = ask("GET", "$REST/x"); eq("GET $REST/x", code, 200)
    ring = x[base+1:end]; got = lines(ring)
    say("x", "lines=$(length(got))", "idles=$n")
    eq("x|md5", md5(ring), md5(read("x.channel.jsonl")))
    eq("x|sha2", sha2(ring), sha2(read("x.channel.jsonl")))
    field(l, k) = (m = match(Regex("\"$k\":\"([^\"]*)\""), l); m === nothing ? "" : String(m[1]))
    for k in length(got):-1:2            # assert, end to start
        eq("assert|$k|$(field(got[k], "idle"))", field(got[k], "prev_sha2"), sha2(string(got[k-1], "\n")))
    end
    eq("closed", field(got[end], "idle"), field(got[1], "idle"))
    eq("closed|prev", field(got[end], "prev"), field(got[1], "prev"))
end

close_ring()
const RC = DIFFER[] == 0 ? 0 : 125
say("differ", DIFFER[], "exit=$RC")
exit(RC)

# Node.jl: host of the fet.mos link, channel b85. Args: <dir with fet.mos>
# Gate as in Node.jl of elihu3tz.mos.fet (blob 88d6138). els.env and the marshal channel stay out: they lead to a private repository.
using TOML
dir = ARGS[1]
c = TOML.parsefile(joinpath(dir, "fet.mos"))
active = get(ENV, "ACTIVE_ENV", "")
source = active == c["source"]["name"] ? 1 : 0          # is ubuntu the active side?
drain = 1 - source                                       # NOT(ubuntu)
open_ = drain == c["drain"]["level"] && active == c["drain"]["name"] && c["root"] == "@" * c["namespace"]
println("CHNK|fet|", c["id"], "|active=", active, "|not(ubuntu)=", drain, "|namespace=", c["namespace"], "|", open_ ? "OPEN" : "CLOSED"); flush(stdout)
open_ || exit(2)
b = run(ignorestatus(`python3 $(c["channel"]["b85"])`))
println("CHNK|Node.jl|b85|exit=", b.exitcode)
exit(b.exitcode)

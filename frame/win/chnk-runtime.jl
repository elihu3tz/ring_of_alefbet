# chnk-runtime.jl: the owner's launcher, with two fixes (marked FIX).
# let opens a local scope, like local() in R, so nothing leaks into the REPL.
let
    downloads = joinpath(ENV["USERPROFILE"], "Downloads")
    script  = joinpath(downloads, "chnk-runtime.ps1")
    project = joinpath(downloads, "x86-mini-emulator", "logic")
    pwsh = Sys.which("pwsh.exe")

    @assert isfile(script) "הסקריפט לא נמצא בנתיב: $script"
    @assert isdir(project) "תיקיית הפרויקט לא נמצאה בנתיב: $project"
    @assert pwsh !== nothing "לא ניתן למצוא את קובץ ההרצה pwsh.exe"

    # FIX 1: the .ps1 looks for its .R next to itself ($PSScriptRoot = Downloads),
    # not in the cd() folder. Check that the .R is where the .ps1 will look.
    frame = joinpath(dirname(script), "elihu3tz-frame.R")
    isfile(frame) || println("CHNK|julia|frame|F|missing $frame (put elihu3tz-frame.R next to chnk-runtime.ps1)")

    cd(project) do
        # FIX 2: run() throws on a non-zero exit, but the exit code is the message.
        # ignorestatus keeps the run and hands back the code as a CHNK line.
        p = run(ignorestatus(`$pwsh -NoProfile -File $script`))
        println("CHNK|julia|pwsh|exit=$(p.exitcode)|cwd=$(pwd())")
    end
end

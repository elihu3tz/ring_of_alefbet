// rust.go — Go launcher for the Julia FTU/CTX relay.
// Filename is historical: this is Go, not Rust.
// Run: go run rust.go -ctx corrected_ctx_re.jl -relay ftu_ctx_relay_append.jl -frame ctx_frame.jl
// The -frame argument is optional only if another included module defines CTX_FRAME.FRAME.
// No artifact URL is fetched by this launcher.
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"time"
)

const juliaProgram = `
include(ARGS[1])
include(ARGS[2])
if !isempty(ARGS[3])
    include(ARGS[3])
end

if !isdefined(Main, :CTX_FRAME) || !isdefined(Main.CTX_FRAME, :FRAME)
    println("FTU=U | CTX_FRAME.FRAME not defined")
    exit(2)
end
if !isdefined(Main, :CTX_RELAY)
    println("FTU=U | CTX_RELAY not defined")
    exit(2)
end

frame = String(CTX_FRAME.FRAME)
function rehas(pattern, s)
    occursin(pattern, s)
end
function one_return(s)
    marker = "-@CTX(LEAF[STREAM[n²][cg][n!]])"
    count(line -> strip(line) == marker, split(s, '\n')) == 1
end
checks = [
    ("FRAME", occursin("[ONLY]", frame) && occursin("[fi]", frame) && first(findfirst("[ONLY]", frame)) < first(findfirst("[fi]", frame))),
    ("AXIS", all(p -> rehas(p, frame), (r"\bX\s*=\s*UNIT\b", r"\bY\s*=\s*SHA\b", r"\bZ\s*=\s*GITHISTORY\b"))),
    ("STATIONS", all(p -> rehas(p, frame), (r"SQUARE\s*\(\s*n\s*\)", r"CONST\s*\(\s*cg\s*\)", r"FACTORIAL\s*\(\s*n\s*\)"))),
    ("STREAM", all(x -> occursin(x, frame), ("relay1.html", "relay2.html", "relay3.html"))),
    ("RETURN", one_return(frame))
]
for (name, ok) in checks
    println(name, "=", ok ? "T" : "F")
end
if !all(last, checks)
    println("FTU=U | 5 structural preconditions not established")
    exit(3)
end
result = CTX_RELAY.REWIRE(frame)
println("REG_STATE=", result.REG.STATE)
println("ARTIFACT_VERIFIED=U")
println("FEEDBACK_DELIVERY=U")
println("RETURN=", result.RETURN)
`

func main() {
	ctxPath := flag.String("ctx", "corrected_ctx_re.jl", "Julia CTX_RE module")
	relayPath := flag.String("relay", "ftu_ctx_relay_append.jl", "Julia CTX_RELAY module")
	framePath := flag.String("frame", "", "Julia file defining CTX_FRAME.FRAME, if necessary")
	juliaCmd := flag.String("julia", "julia", "Julia executable")
	timeout := flag.Duration("timeout", 30*time.Second, "Maximum Julia runtime")
	flag.Parse()

	for _, path := range []string{*ctxPath, *relayPath, *framePath} {
		if path == "" {
			continue
		}
		stat, err := os.Stat(path)
		if err != nil || stat.IsDir() {
			fmt.Fprintf(os.Stderr, "FTU=U | source unavailable: %s\n", path)
			os.Exit(2)
		}
	}

	binary, err := exec.LookPath(*juliaCmd)
	if err != nil {
		fmt.Fprintln(os.Stderr, "FTU=U | Julia runtime unavailable")
		os.Exit(2)
	}
	abs := func(path string) string {
		if path == "" {
			return ""
		}
		p, err := filepath.Abs(path)
		if err != nil {
			return path
		}
		return p
	}

	ctx, cancel := context.WithTimeout(context.Background(), *timeout)
	defer cancel()
	cmd := exec.CommandContext(ctx, binary, "--startup-file=no", "--history-file=no", "--color=no", "-e", juliaProgram, abs(*ctxPath), abs(*relayPath), abs(*framePath))
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	err = cmd.Run()
	if ctx.Err() != nil {
		fmt.Fprintln(os.Stderr, "FTU=U | Julia run timed out")
		os.Exit(124)
	}
	if err == nil {
		return
	}
	var e *exec.ExitError
	if errors.As(err, &e) {
		os.Exit(e.ExitCode())
	}
	fmt.Fprintln(os.Stderr, "FTU=U | Julia invocation failed:", err)
	os.Exit(2)
}

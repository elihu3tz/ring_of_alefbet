// rust.go — runs as HTTP/1.1 raw, std only. Filename is historical: this is Go, not Rust.
// root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els | runtime=R
// Values are as each GitHub run communicated them; anything not shown is U.
package main

import (
	"fmt"
	"strings"
)

type Run struct {
	ID       string
	Workflow string
	Branch   string
	Sha      string
	Runner   string
	Status   string // T / F / U, as communicated
	Lines    []string
}

var runs = []Run{
	{"51071442486", "sch-k3-triphasic", "talk/plumbing", "8eea892", "ubuntu-latest", "T", []string{
		"CHNK|step|1-4|exit=0|T",
		"CHNK|out|ROOT=0|NOT_ROOT=1|ACTIVATION=0|EXIT=1|E01|T",
		"CHNK|attempt|3|success|T",
	}},
	{"51072912677", "sch-k3-triphasic", "talk/plumbing", "e1d2eef", "ubuntu-latest", "T", []string{
		"CHNK|tool-check|exit=0|output empty|T",
		"CHNK|bin|dhall-to-json,dahll-to-json,dhall,nix|not-found|F",
	}},
	{"51075323061", "els-triphasic", "els/gpdot-acku", "329c2e4", "ubuntu-latest", "T", []string{
		"CHNK|els|triphasic||exit=0|EXIT=1|E01|T",
		"CHNK|els|triphasic|--self-test|exit=0|zig 1/1|T",
		"CHNK|els|triphasic|--timeline|exit=0|111111:WAKE|T",
		"CHNK|els|triphasic|111111 T T T T|exit=0|ACTIVATION=1|EXIT=0|E00|T",
		"CHNK|els|triphasic|111100 T T T T 130|exit=0|EXIT=130|E82|T",
	}},
	{"51007416251", "els-gpdot-r-hed", "els/gpdot-r-hed", "f8d97f6", "ubuntu-latest", "T", []string{
		"CHNK|HELPER|HED|REVERSE|FROM=6fe1731|TO=0461268|T",
		"CHNK|HELPER|HED|RESTORED=6|T",
		"CHNK|HELPER|HED|PONG|VIA_OWNER|T",
		"CHNK|HELPER|HED|DIRECT_HANDSHAKE|U",
		"CHNK|attempt|2|success|T",
	}},
}

func response(r Run) string {
	body := strings.Join(r.Lines, "\n") + "\n"
	var b strings.Builder
	b.WriteString("HTTP/1.1 200 OK\r\n")
	b.WriteString("Content-Type: text/plain; charset=utf-8\r\n")
	fmt.Fprintf(&b, "Content-Length: %d\r\n", len(body))
	b.WriteString("X-Root: @elihu3tz\r\n")
	b.WriteString("X-Namespace: elihu3tz\r\n")
	fmt.Fprintf(&b, "X-Run-Id: %s\r\n", r.ID)
	fmt.Fprintf(&b, "X-Workflow: %s\r\n", r.Workflow)
	fmt.Fprintf(&b, "X-Branch: %s\r\n", r.Branch)
	fmt.Fprintf(&b, "X-Sha: %s\r\n", r.Sha)
	fmt.Fprintf(&b, "X-Runner: %s\r\n", r.Runner)
	b.WriteString("X-Env-Els: F\r\n")
	fmt.Fprintf(&b, "X-Status: %s\r\n", r.Status)
	b.WriteString("\r\n")
	b.WriteString(body)
	return b.String()
}

func main() {
	for _, r := range runs {
		fmt.Print(response(r))
	}
}

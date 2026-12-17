// verify: reads CHNK records on stdin and checks them against K3 computed here, in Go.
// Exit 0 = every record valid and every K3 result matches; 1 otherwise.
package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

type K3 int

const (
	U K3 = iota
	F
	T
)

var name = map[K3]string{T: "T", F: "F", U: "U"}

func not(k K3) K3 { return [3]K3{U, T, F}[k] }
func and(a, b K3) K3 {
	switch {
	case a == F || b == F:
		return F
	case a == T:
		return b
	case b == T:
		return a
	}
	return U
}
func or(a, b K3) K3 {
	switch {
	case a == T || b == T:
		return T
	case a == F:
		return b
	case b == F:
		return a
	}
	return U
}

func main() {
	expect := map[string]string{
		"K3|not":   fmt.Sprintf("[%s,%s,%s]", name[not(T)], name[not(F)], name[not(U)]),
		"K3|logic": fmt.Sprintf("(%s,%s)", name[and(T, U)], name[or(F, U)]),
	}
	sc, n, bad := bufio.NewScanner(os.Stdin), 0, 0
	for sc.Scan() {
		line := sc.Text()
		if !strings.HasPrefix(line, "CHNK|") {
			continue
		}
		n++
		f := strings.SplitN(line, "|", 7)
		ok := len(f) == 7 && f[1] != "" && f[2] != "" && f[3] != "" && f[4] != "" &&
			(f[5] == "T" || f[5] == "F" || f[5] == "U")
		if ok {
			if want, has := expect[f[2]+"|"+f[3]]; has && f[6] != want {
				fmt.Printf("CHNK|go|VERIFY|k3|%s|F|got %s want %s\n", f[3], f[6], want)
				ok = false
			}
		}
		if !ok {
			bad++
			fmt.Printf("CHNK|go|VERIFY|record|%d|F|%s\n", n, line)
		}
	}
	state := "T"
	if bad > 0 || n == 0 {
		state = "F"
	}
	fmt.Printf("CHNK|go|VERIFY|records|%d|%s|bad=%d · not=%s · and/or=%s\n", n, state, bad, expect["K3|not"], expect["K3|logic"])
	if state != "T" {
		os.Exit(1)
	}
}

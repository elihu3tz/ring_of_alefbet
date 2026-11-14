// collector -- the background layer.
// Reads out/events.log, written by bubbles.jl, and derives counts from it.
// With -follow it keeps reading while the log is being written, until END.
//
// Run:  go run . -log ../out/events.log [-follow]
package main

import (
	"bufio"
	"flag"
	"fmt"
	"os"
	"sort"
	"strings"
	"time"
)

func main() {
	path := flag.String("log", "../out/events.log", "event log written by bubbles.jl")
	follow := flag.Bool("follow", false, "keep reading until END")
	flag.Parse()

	f, err := os.Open(*path)
	for err != nil && *follow {
		time.Sleep(200 * time.Millisecond)
		f, err = os.Open(*path)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer f.Close()

	events := map[string]int{}
	kinds := map[string]int{}
	holds := map[string]int{}
	open := map[string]int{}
	bugBytes := 0

	r := bufio.NewReader(f)
	partial := ""
	for {
		chunk, err := r.ReadString('\n')
		if err != nil {
			partial += chunk
			if !*follow {
				break
			}
			time.Sleep(100 * time.Millisecond)
			continue
		}
		line := strings.TrimRight(partial+chunk, "\r\n")
		partial = ""
		fields := strings.Split(line, "\t")
		if fields[0] == "END" {
			break
		}
		events[fields[0]]++
		switch fields[0] {
		case "PLACE":
			if len(fields) > 2 {
				kinds[fields[2]]++
			}
		case "EQ":
			if len(fields) > 5 {
				if fields[4] == "HOLDS" {
					holds[fields[5]]++
				} else {
					open[fields[5]]++
				}
			}
		case "BUG":
			if len(fields) > 3 {
				var n int
				fmt.Sscan(fields[3], &n)
				bugBytes += n
			}
		}
	}

	fmt.Println("events:")
	for _, k := range sortedKeys(events) {
		fmt.Printf("  %-6s %d\n", k, events[k])
	}
	fmt.Println("placed, by kind:")
	for _, k := range sortedKeys(kinds) {
		fmt.Printf("  %-6s %d\n", k, kinds[k])
	}
	fmt.Println("equations, by depth (holds / open):")
	depths := map[string]int{}
	for k := range holds {
		depths[k] = 1
	}
	for k := range open {
		depths[k] = 1
	}
	for _, d := range sortedKeys(depths) {
		fmt.Printf("  depth %s: %d / %d\n", d, holds[d], open[d])
	}
	fmt.Printf("raw bug bytes placed: %d\n", bugBytes)
}

func sortedKeys(m map[string]int) []string {
	keys := make([]string, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	return keys
}

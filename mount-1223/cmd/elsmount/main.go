// elsmount: reads Stations, Entry and Execution from package mount (his Zig
// shape, mount.zig) and prints CHNK lines for what the runner sees on disk.
// stdin: one repo name per line (the namespace listing), matched against Entry.Regex.
// Args: <els dir>. Status fields of his structs are printed as he wrote them.
package main

import (
	"bufio"
	"fmt"
	"os"
	"path/filepath"
	"regexp"

	mount "elihu3tz.ymlc/mount"
)

func exists(p string) int {
	if st, err := os.Stat(p); err == nil && st.IsDir() {
		return 0
	}
	return 125
}

func main() {
	els := ".els"
	if len(os.Args) > 1 {
		els = os.Args[1]
	}
	fmt.Printf("CHNK|owner|all|mount|NS|%s\n", mount.Execution.Namespace)
	for i, mp := range mount.MountingPoints {
		dir := filepath.Join(els, "stations", string(mp.Repo.Name))
		fmt.Printf("CHNK|owner|all|mount|STATION|%d|%s/%s|target=%s|status=%s|dir_exit=%d\n",
			i, mp.Repo.Namespace, mp.Repo.Name, mp.Target, mp.Status, exists(filepath.Join(dir, ".git")))
	}
	re := regexp.MustCompile(string(mount.Entry.Regex))
	sc := bufio.NewScanner(os.Stdin)
	n := 0
	for sc.Scan() {
		name := sc.Text()
		if name == "" || !re.MatchString(name) {
			continue
		}
		n++
		dir := filepath.Join(els, "entry", name)
		fmt.Printf("CHNK|owner|all|mount|ENTRY|%s/%s|regex=%s|dir_exit=%d\n",
			mount.Execution.Namespace, name, mount.Entry.Regex, exists(filepath.Join(dir, ".git")))
	}
	for _, m := range mount.Entry.Missing {
		e := 125
		if re.MatchString(string(m)) {
			e = 0
		}
		fmt.Printf("CHNK|owner|all|mount|MISSING|%s|regex_exit=%d\n", m, e)
	}
	fmt.Printf("CHNK|owner|all|mount|ENTRY_MATCHED|%d\n", n)
	fmt.Printf("CHNK|owner|all|mount|EXEC|repo=%s|runner=%s|push=%t|status=%s\n",
		mount.Execution.Repo, mount.Execution.RunnerLabel, mount.Execution.Push, mount.Execution.Status)
}

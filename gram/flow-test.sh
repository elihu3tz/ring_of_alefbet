#!/bin/bash
# flow-test.sh: run gram-flow.csh (tcsh) on a fresh test repo, print CHNK lines
# expect: a.py T (bundle, pyc, tsc), b.py F, c.py T (rc 3 -> zlib), d.txt U, rerun of a.py -> exit 5
# indent = 8
set -u
F=$(cd "$(dirname "$0")" && pwd)/gram-flow.csh
W=$(mktemp -d); cd "$W"
git init -q . && git config user.name gram-test && git config user.email gram-test@example.invalid
printf 'def f():\n  return 1\nprint(f())\n'            > a.py
printf 'def f():\n    return 1\nprint(f())\n'          > b.py
printf 'import sys\ndef f():\n  sys.exit(3)\nf()\n'    > c.py
printf 'plain text\n'                                  > d.txt
git add . && git commit -q -m test
git update-ref refs/keep/grant-01 "$(printf 'grant: all but delete/overwrite\n' | git hash-object -w --stdin)"
git notes --ref=requests add -m 'request: run' HEAD
ok=T
want() {        # want <path> <exit> <k>
        out=$(tcsh -f "$F" HEAD "$1"); rc=$?
        k=$(printf '%s\n' "$out" | tail -1 | awk -F'|' '{print $NF}')
        [ "$rc" = "$2" ] && { [ -z "$3" ] || [ "$k" = "$3" ]; } && r=T || { r=F; ok=F; }
        printf 'CHNK|gram|flow|%s|exit=%s|k=%s|%s\n' "$1" "$rc" "$k" "$r"
}
want a.py  0 T
want b.py  0 F
want c.py  0 T
want d.txt 0 U
want a.py  5 ""
grep -q '"id":"TSC"'  steps.jsonl && t=T || { t=F; ok=F; }; printf 'CHNK|gram|flow|tsc|%s\n' $t
grep -q '"id":"ZLIB"' steps.jsonl && z=T || { z=F; ok=F; }; printf 'CHNK|gram|flow|zlib|%s\n' $z
for b in task-*.bundle; do git bundle verify -q "$b" >/dev/null 2>&1 && r=T || { r=F; ok=F; }; printf 'CHNK|gram|flow|bundle|%s\n' $r; done
printf 'CHNK|gram|flow|gitignore_lines|%s\n' "$(grep -c 'not(ignore)' .gitignore)"
printf 'CHNK|gram|flow|all|%s\n' $ok
[ $ok = T ]

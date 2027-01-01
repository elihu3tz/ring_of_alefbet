#!/bin/csh -f
# gram-flow.csh: one request through the GRAM flow
# usage:  gram-flow.csh <commit> <path>      (run inside the repo)
# law:    append only. No delete, no overwrite: every ref is created with
#         update-ref <ref> <new> <zero>, which fails if the ref exists.
# out:    every step is one JSON line in steps.jsonl (printf only)
# indent = 8

if ( $#argv != 2 ) then
        printf 'usage: gram-flow.csh <commit> <path>\n'
        exit 2
endif

set c    = `git rev-parse --verify "$1^{commit}"`
if ( $status != 0 ) then
        printf 'CHNK|gram|ל|bad-commit|%s|U\n' "$1"
        exit 2
endif
set p    = "$2"
set zero = 0000000000000000000000000000000000000000
set log  = steps.jsonl
set utc  = `date -u +%Y-%m-%dT%H:%M:%SZ`

# ---- step 0: the owner's standing grant (written once, by him) ----
git rev-parse -q --verify refs/keep/grant-01 >& /dev/null
if ( $status != 0 ) then
        printf '{"step":0,"id":"GRANT","commit":"%s","k3":"U","why":"refs/keep/grant-01 absent: nothing is approved"}\n' $c >> $log
        printf 'CHNK|gram|ל|grant|GRANT-01|U\n'
        exit 3
endif
set g = `git rev-parse refs/keep/grant-01`
printf '{"step":0,"id":"GRANT","commit":"%s","grant":"%s","k3":"T"}\n' $c $g >> $log

# ---- step 1: the request = a git note on the commit ----
set n = `git notes --ref=requests list $c`
if ( "$n" == "" ) then
        printf '{"step":1,"id":"REQ","commit":"%s","k3":"U","why":"no note in refs/notes/requests"}\n' $c >> $log
        printf 'CHNK|gram|ל|req|none|U\n'
        exit 4
endif
printf '{"step":1,"id":"REQ","commit":"%s","note":"%s","k3":"T"}\n' $c $n >> $log

# ---- step 2: keep = the grant cited + the time (not a new approval) ----
set kt = `printf 'keep request=%s path=%s note=%s grant=GRANT-01@%s utc=%s\n' $c "$p" $n $g $utc | git hash-object -w --stdin`
# a keep is a blob ref, one per (commit, path); refs may point at blobs
set key = `printf '%s:%s' $c "$p" | git hash-object --stdin`
git update-ref refs/keep/$key $kt $zero >& /dev/null
if ( $status != 0 ) then
        printf '{"step":2,"id":"KEEP","commit":"%s","path":"%s","k3":"F","why":"refs/keep/%s exists: not overwritten"}\n' $c "$p" $key >> $log
        printf 'CHNK|gram|ל|keep|exists|F\n'
        exit 5
endif
printf '{"step":2,"id":"KEEP","commit":"%s","keep":"%s","utc":"%s","k3":"T"}\n' $c $kt $utc >> $log

# ---- step 3: note + keep complete one blob = an open task ----
set b = `(git cat-file blob $n; git cat-file blob $kt) | git hash-object -w --stdin`
git update-ref refs/tasks/open/$b $b $zero
printf '{"step":3,"id":"BLOB","commit":"%s","task":"%s","state":"open","k3":"T"}\n' $c $b >> $log

# ---- step 6: ident = the indent unit of <path> at the commit ----
set unit = `git show $c":$p" | awk 'function g(a,b){while(b){t=b;b=a%b;a=t};return a} /^ +[^ ]/{match($0,/^ +/);u=g(u,RLENGTH)} END{print u+0}'`
if ( "$unit" == "0" ) then
        set k = U
else if ( "$unit" == "2" ) then
        set k = T
else
        set k = F
endif
printf '{"step":6,"id":"IDENT2","task":"%s","path":"%s","unit":%s,"k3":"%s"}\n' $b "$p" $unit $k >> $log

# ---- step 7: close = split in 3 by the ident-2 check (the open ref stays) ----
git update-ref refs/tasks/closed/$k/$b $b $zero
printf '{"step":7,"id":"SPLIT3","task":"%s","closed":"%s","k3":"T","note":"open ref kept: closing deletes nothing"}\n' $b $k >> $log

# ---- step 8: ident=2: the bare goes to .gitignore (and to .githistory if it exists) ----
if ( $k == T ) then
        set bundle = "task-$b.bundle"
        # a bundle needs a ref: refs/tasks/bare/<task> -> the commit (created, never moved)
        git update-ref refs/tasks/bare/$b $c $zero >& /dev/null
        git bundle create "$bundle" refs/tasks/bare/$b >& /dev/null
        if ( $status != 0 ) then
                printf '{"step":8,"id":"IGNORE","task":"%s","k3":"F","why":"bundle not created"}\n' $b >> $log
                exit 6
        endif
        set line = `printf '# not(ignore) %s -- gram task %s, commit %s, for ש, %s' "$bundle" $b $c $utc`
        # the core: a line already in either file is not written again
        grep -qxF "$line" .gitignore .githistory >& /dev/null
        if ( $status != 0 ) then
                printf '%s\n' "$line" >> .gitignore
                if ( -e .githistory ) printf '%s\n' "$line" >> .githistory
        endif
        printf '{"step":8,"id":"IGNORE","task":"%s","bare":"%s","to":"ש","githistory":"%s","k3":"T"}\n' $b "$bundle" `test -e .githistory && printf T || printf F` >> $log
endif

# ---- step 9-11: a .py ----
if ( "$p:e" == "py" ) then
        set tmp = `mktemp -d`
        git show $c":$p" > $tmp/$p:t
        # step 9: on the way to ש it goes as .pyc (checked hash)
        if ( $k == T ) then
                python3 -I -c "import py_compile,sys;py_compile.compile(sys.argv[1],cfile=sys.argv[2],invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH,doraise=True)" $tmp/$p:t $tmp/$p:t:r.pyc
                set pyc = `git hash-object -w $tmp/$p:t:r.pyc`
                printf '{"step":9,"id":"PYC","task":"%s","pyc":"%s","to":"ש","k3":"T"}\n' $b $pyc >> $log
        endif
        # step 10: it ran and passed: the tsc envelope = the runner's record, as yml
        (cd $tmp && timeout 60 python3 -I $p:t >& run.out)
        set rc = $status
        if ( $rc == 0 ) then
                set out = `git hash-object -w $tmp/run.out`
                printf 'runner:\n  cmd: "python3 -I %s"\n  exit: %d\n  commit: %s\n  path: %s\n  task: %s\n  output: %s\n  utc: %s\n' $p:t $rc $c "$p" $b $out $utc > $tmp/tsc.yml
                set y = `git hash-object -w $tmp/tsc.yml`
                git update-ref refs/tsc/$b $y $zero
                printf '{"step":10,"id":"TSC","task":"%s","yml":"%s","exit":0,"k3":"T"}\n' $b $y >> $log
        else
                # step 11: not run: the blob stays where it is, as git keeps it: zlib
                set blob = `git rev-parse $c":$p"`
                set two  = `printf '%s' $blob | cut -c1-2`
                set rest = `printf '%s' $blob | cut -c3-`
                set loose = `git rev-parse --git-path objects/$two/$rest`
                if ( -e $loose ) then
                        set z = T
                else
                        set z = U
                endif
                printf '{"step":11,"id":"ZLIB","task":"%s","blob":"%s","exit":%d,"loose":"%s","k3":"%s"}\n' $b $blob $rc "$loose" $z >> $log
        endif
        rm -rf $tmp
endif

printf 'CHNK|gram|ל|done|%s|%s\n' $b $k
exit 0

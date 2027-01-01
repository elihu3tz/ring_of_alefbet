#!/bin/bash
# run.sh: the owner's program of 2026-12-30T22:24:19Z, "תקן את השורש והסביבה והרץ". Run twice, out/ and out2/; his closing lines are kept as sent.
# changed: author, committer and message in gha256.py, ROOT and environment in shell.ymlc. exit: 0 both runs ==, 125 !=.
set -uo pipefail; export ROOT='$elihu3tz' ENV='$els'; rc=0
mkdir out out2; cp shell.ymlc out/; cp shell.ymlc out2/
{ sed 's/"out2"/"out"/' gha256.py | python3 -I -B -
  echo "--- sha256 of the files themselves"; sha256sum out/shell.ymlc out/sample.sha1.pack out/sample.sha256.pack
  echo "--- sha256 of the commit id you sent"; printf '5a99b18facc6a0bd8cd517838a6fdeed0c489d22' | sha256sum; } > pasted.txt
python3 -I -B gha256.py > rerun.txt
echo "--- sha256 of the files themselves" >> rerun.txt
(cd . && sha256sum out2/shell.ymlc out2/sample.sha1.pack out2/sample.sha256.pack | sed 's/out2/out/') >> rerun.txt
echo "--- sha256 of the commit id you sent" >> rerun.txt
printf '5a99b18facc6a0bd8cd517838a6fdeed0c489d22' | sha256sum >> rerun.txt
cat rerun.txt
diff pasted.txt rerun.txt && echo "RERUN IDENTICAL, line for line" || rc=125
cmp out/sample.sha1.pack out2/sample.sha1.pack && cmp out/sample.sha256.pack out2/sample.sha256.pack && echo "both packs byte-identical across runs" || rc=125
echo "CHNK|gha256|root=$ROOT|env=$ENV|exit=$rc"; exit $rc

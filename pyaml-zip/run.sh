# owner 2026-12-28 22:03 PYAML block (made runnable) + gates.sh from its zip, in the namespace; feedback md5 + sha2, assert from the end
set -u
ROOT_NS="$GITHUB_WORKSPACE"; cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
cd pyaml-zip; echo "CHNK|switch|dive|1|/pyaml-zip"
cat fixes.chnk
p=0; python3 -I run.py || p=$?; echo "CHNK|pyaml|run.py|exit=$p"
g=0; bash out/gates.sh solve > gates.namespace.txt || g=$?; echo "CHNK|gates|gates.sh solve|exit=$g|lines=$(wc -l <gates.namespace.txt)"
grep '^CHNK' gates.namespace.txt
m1=$(md5sum <out/solution.txt|cut -c1-32); s1=$(sha256sum <out/solution.txt|cut -c1-64)
m2=$(md5sum <gates.namespace.txt|cut -c1-32); s2=$(sha256sum <gates.namespace.txt|cut -c1-64)
cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
{ echo "CHNK|input|isolated|solution.txt|md5=$m1|sha2=$s1"; echo "CHNK|output|namespace|gates.sh|md5=$m2|sha2=$s2"
  echo "CHNK|feedback|md5|$m1==$m2"; echo "CHNK|feedback|sha2|$s1==$s2"; } > pyaml-zip/results.chnk
cat pyaml-zip/results.chnk; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ k w rest; do case "$k" in feedback) [ "${rest%%==*}" = "${rest##*==}" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$w|exit=$e";; *) echo "CHNK|assert|$k|$w|read";; esac; done < <(tac pyaml-zip/results.chnk)
echo "CHNK|pyaml-zip|exit=$rc"; exit $rc

# owner 2026-12-28 22:04 "הפעל במקביל": the three-phase card as numbers, in the namespace; feedback md5 + sha2 against the isolated run
set -u
ROOT_NS="$GITHUB_WORKSPACE"; cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
cd pyaml-zip; echo "CHNK|switch|dive|1|/pyaml-zip"
t=0; python3 -I three_phase.py > three_phase.namespace.txt || t=$?; cat three_phase.namespace.txt; echo "CHNK|phase|three_phase.py|exit=$t"
m1=$(md5sum <three_phase.isolated.txt|cut -c1-32); s1=$(sha256sum <three_phase.isolated.txt|cut -c1-64)
m2=$(md5sum <three_phase.namespace.txt|cut -c1-32); s2=$(sha256sum <three_phase.namespace.txt|cut -c1-64)
cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
{ echo "CHNK|input|isolated|three_phase|md5=$m1|sha2=$s1"; echo "CHNK|output|namespace|three_phase|md5=$m2|sha2=$s2"
  echo "CHNK|feedback|md5|$m1==$m2"; echo "CHNK|feedback|sha2|$s1==$s2"; } > pyaml-zip/phase.results.chnk
cat pyaml-zip/phase.results.chnk; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ k w rest; do case "$k" in feedback) [ "${rest%%==*}" = "${rest##*==}" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$w|exit=$e";; *) echo "CHNK|assert|$k|$w|read";; esac; done < <(tac pyaml-zip/phase.results.chnk)
echo "CHNK|three-phase|exit=$rc"; exit $rc

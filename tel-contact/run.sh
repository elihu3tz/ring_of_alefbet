# .js -> .jl over jsonl in the namespace; feedback = .jl output against .js output, md5 + sha2, assert from the end
set -u
. mos-wrap/switch.sh
dive tel-contact
node contact.js > out.js.jsonl; ej=$?
julia --startup-file=no contact.jl > out.jl.jsonl; el=$?
echo "CHNK|run|.js|exit=$ej|lines=$(wc -l <out.js.jsonl)"
echo "CHNK|run|.jl|exit=$el|lines=$(wc -l <out.jl.jsonl)"
head -1 out.jl.jsonl | sed 's/^/CHNK|jsonl|first|/'
m1=$(md5sum <out.js.jsonl|cut -c1-32); m2=$(md5sum <out.jl.jsonl|cut -c1-32)
s1=$(sha256sum <out.js.jsonl|cut -c1-64); s2=$(sha256sum <out.jl.jsonl|cut -c1-64)
surface
{ echo "CHNK|input|.js|md5=$m1|sha2=$s1"; echo "CHNK|output|.jl|md5=$m2|sha2=$s2"
  echo "CHNK|feedback|md5|$m1==$m2"; echo "CHNK|feedback|sha2|$s1==$s2"; } > tel-contact/results.chnk
cat tel-contact/results.chnk; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ k w r; do
  case "$k" in feedback) [ "${r%%==*}" = "${r##*==}" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$w|exit=$e";; *) echo "CHNK|assert|$k|$w|read";; esac
done < <(tac tel-contact/results.chnk)
echo "CHNK|tel-contact|exit=$rc"; exit $rc

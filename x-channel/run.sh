# rust.go of the .els store, run through channel.x as the gate, in the namespace; feedback = isolated output vs namespace output
set -u
. mos-wrap/switch.sh
dive x-channel
export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
g=0; bash channel.x > gate.out 2>&1 || g=$?
grep '^CHNK' gate.out; echo "CHNK|gate|channel.x|exit=$g"
( go mod init x >/dev/null 2>&1; go run rust.go > out.namespace.txt ); r=$?
echo "CHNK|run|rust.go|exit=$r|bytes=$(wc -c <out.namespace.txt)"
grep -a '^X-Run-Id' out.namespace.txt | sed 's/^/CHNK|http|/;s/\r$//'
m1=$(md5sum <out.isolated.txt|cut -c1-32); m2=$(md5sum <out.namespace.txt|cut -c1-32)
s1=$(sha256sum <out.isolated.txt|cut -c1-64); s2=$(sha256sum <out.namespace.txt|cut -c1-64)
surface
dive launcher
l=0; ( go mod init y >/dev/null 2>&1; go run rust.go ) > ../x-channel/launcher.out 2>&1 || l=$?
sed 's/^/CHNK|launcher|/' ../x-channel/launcher.out | head -5; echo "CHNK|launcher|rust.go|exit=$l"
surface
{ echo "CHNK|input|isolated|md5=$m1|sha2=$s1"; echo "CHNK|output|namespace|md5=$m2|sha2=$s2"
  echo "CHNK|feedback|md5|$m1==$m2"; echo "CHNK|feedback|sha2|$s1==$s2"; } > x-channel/results.chnk
cat x-channel/results.chnk; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ k w rest; do
  case "$k" in feedback) [ "${rest%%==*}" = "${rest##*==}" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$w|exit=$e";; *) echo "CHNK|assert|$k|$w|read";; esac
done < <(tac x-channel/results.chnk)
echo "CHNK|rust-xchannel|exit=$rc"; exit $rc

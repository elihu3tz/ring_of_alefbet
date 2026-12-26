# owner 2026-12-26 20:35: mount GET /repos/elihu3tz/ring_of_alefbet/git/matching-refs/notes, only through .els
set -u
. mos-wrap/switch.sh
dive notes-mount
url=https://api.github.com/repos/elihu3tz/ring_of_alefbet/git/matching-refs/notes
code=$(curl -sS -o matching-refs.json -w '%{http_code}' -H 'Accept: application/vnd.github+json' -H "Authorization: Bearer $GH_TOKEN" "$url"); c=$?
echo "CHNK|mount|api|http=$code|curl_exit=$c|bytes=$(wc -c <matching-refs.json)"
jq -r '.[] | "\(.object.sha)\t\(.ref)"' matching-refs.json | LC_ALL=C sort -k2 > namespace.refs; j=$?
echo "CHNK|mount|refs|count=$(wc -l <namespace.refs)|jq_exit=$j"
sed 's/\t/|/;s/^/CHNK|ref|/' namespace.refs
m1=$(md5sum <isolated.refs|cut -c1-32); m2=$(md5sum <namespace.refs|cut -c1-32)
s1=$(sha256sum <isolated.refs|cut -c1-64); s2=$(sha256sum <namespace.refs|cut -c1-64)
surface
{ echo "CHNK|input|isolated|ls-remote|md5=$m1|sha2=$s1"; echo "CHNK|output|namespace|api|md5=$m2|sha2=$s2"
  echo "CHNK|feedback|md5|$m1==$m2"; echo "CHNK|feedback|sha2|$s1==$s2"; } > notes-mount/results.chnk
cat notes-mount/results.chnk; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ k w rest; do
  case "$k" in feedback) [ "${rest%%==*}" = "${rest##*==}" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$w|exit=$e";; *) echo "CHNK|assert|$k|$w|read";; esac
done < <(tac notes-mount/results.chnk)
echo "CHNK|notes-mount|exit=$rc"; exit $rc

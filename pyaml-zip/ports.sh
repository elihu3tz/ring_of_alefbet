# owner 2026-12-28 23:18 "חבר לport443 וport403": the mount of els/pyaml-mount, then x-channel/ports.x, feedback md5 + sha2, read from the end as assert
set -u
ROOT_NS="$GITHUB_WORKSPACE"; cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
export SSL_CERT_FILE=${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}
O=.els/ymlc/ports; g=0; bash x-channel/ports.x "$O" || g=$?; echo "CHNK|gate|ports.x|exit=$g"
R=/tmp/ports.feedback.chnk; : > $R
for h in md5 sha256; do n=${h/sha256/sha2}; i=$(${h}sum < x-channel/isolated/ports.wrap | cut -d' ' -f1); o=$(${h}sum < $O/ports.wrap | cut -d' ' -f1); echo "CHNK|feedback|ports.wrap|$n|$i==$o" >> $R; done
cat $R; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ _ f n pr; do [ -n "${pr%%==*}" ] && [ "${pr%%==*}" = "${pr##*==}" ]; e=$?; [ $e = 0 ] || rc=1; echo "CHNK|assert|$f|$n|exit=$e"; done < <(tac $R)
echo "CHNK|pyaml-ports|exit=$rc"; exit $rc

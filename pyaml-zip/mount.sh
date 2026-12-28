# owner 2026-12-28 22:08 "Mount Pyaml on ymlc though channel.x and sch-k3", in the namespace on .els
# 1 gate channel.x  2 mount the PYAML zip on ymlc  3 its gates.sh against its solution.txt
# 4 ymlc/sch_k3.R (SCH-K3, runtime R) against els-sch/isolated; every feedback md5 + sha2, read from the end as assert
set -u
ROOT_NS="$GITHUB_WORKSPACE"; cd "$ROOT_NS"
surface() { cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"; }
dive() { cd "$ROOT_NS/$1"; echo "CHNK|switch|dive|$1"; }
surface
export SSL_CERT_FILE=${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}
g=0; bash x-channel/channel.x > /tmp/gate.out 2>&1 || g=$?; grep '^CHNK' /tmp/gate.out; echo "CHNK|gate|channel.x|exit=$g"
mkdir -p .els/ymlc/pyaml .els/ymlc/sch-k3
cp pyaml-zip/blob.b64.txt pyaml-zip/run.py .els/ymlc/pyaml/
dive .els/ymlc/pyaml; p=0; python3 -I run.py || p=$?; echo "CHNK|mount|pyaml|run.py|exit=$p|files=$(ls out | wc -l)"
q=0; bash out/gates.sh solve > gates.namespace.txt || q=$?; echo "CHNK|mount|pyaml|gates.sh solve|exit=$q"; grep 'solve|all' gates.namespace.txt
surface
r=0; Rscript ymlc/sch_k3.R .els/ymlc/sch-k3 > /tmp/r.out 2>&1 || r=$?; grep '^CHNK' /tmp/r.out | head -20; echo "CHNK|mount|sch-k3|ymlc/sch_k3.R|exit=$r"
R=/tmp/mount.feedback.chnk; : > $R
fb() { for h in md5 sha256; do n=${h/sha256/sha2}; i=$(${h}sum < "$2" | cut -d' ' -f1); o=$(${h}sum < "$3" | cut -d' ' -f1); echo "CHNK|feedback|$1|$n|$i==$o" >> $R; done; }
fb pyaml/solution.txt .els/ymlc/pyaml/out/solution.txt .els/ymlc/pyaml/gates.namespace.txt
for f in H4.u8 NOT-STATE.u8 SCH-K3.circuit.u8 SCH-RUN.u8; do fb sch-k3/$f els-sch/isolated/$f .els/ymlc/sch-k3/$f; done
cat $R; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ _ f n pr; do [ -n "${pr%%==*}" ] && [ "${pr%%==*}" = "${pr##*==}" ]; e=$?; [ $e = 0 ] || rc=1; echo "CHNK|assert|$f|$n|exit=$e"; done < <(tac $R)
echo "CHNK|pyaml-mount|exit=$rc"; exit $rc

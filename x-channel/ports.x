#!/bin/bash
# ports.x: owner 2026-12-28 23:18 "חבר לport443 וport403", next to channel.x (port 444), on .els
# his CNOT (els/ports-cnot, ring-of-ma DELTA/MA-CTX-REG-004.reg): "CNOT(control,target): (a,b)→(a,b XOR a)"; control = 404 XOR 444
# root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els
export GIT_TERMINAL_PROMPT=0
out=${1:-x-channel/out}; mkdir -p "$out"
a=$(( 404 ^ 444 ))
{ echo "CHNK|cnot|control|404^444=$a"; for b in 444 404; do echo "CHNK|cnot|($a,$b)->($a,$(( b ^ a )))"; done
  for b in 443 403; do echo "CHNK|cnot|($a,$b)->($a,$(( b ^ a )))"; done; } > "$out/ports.wrap"
cat "$out/ports.wrap"
for port in 443 403; do
  for target in ring-map ring_of_alefbet; do  # foldo1 left out: owner rule "אסור לפתוח את foldo1 הוא פרטי"
    timeout 24s git -c credential.helper= -c http.sslVerify=true -c http.sslCAInfo="$SSL_CERT_FILE" \
      -c http.followRedirects=false ls-remote --symref "https://github.com:$port/elihu3tz/$target.git" \
      HEAD refs/heads/@elihu3tz > "$out/$port.$target.ls" 2>&1
    rc=$?; echo "CHNK|gate|$target|$port|git_exit=$rc|lines=$(grep -c . "$out/$port.$target.ls")"
  done
done

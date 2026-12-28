#!/bin/bash
# channel.x — gate of user-handshake, entry point (.x). Owner's command, quoting fixed only.
# root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els
if [ ! -r "$SSL_CERT_FILE" ]; then echo "CHNK|gate|SSL_CERT_FILE|unreadable|exit=3"; exit 3; fi
export GIT_TERMINAL_PROMPT=0
for target in ring-map ring_of_alefbet; do  # foldo1 left out: owner rule "אסור לפתוח את foldo1 הוא פרטי"
  printf '%s\n' "$target"
  timeout 24s git -c credential.helper= -c http.sslVerify=true -c http.sslCAInfo="$SSL_CERT_FILE" \
    -c http.followRedirects=false ls-remote --symref "https://github.com:444/elihu3tz/$target.git" \
    HEAD refs/heads/talk/main refs/heads/chunkic refs/heads/@elihu3tz
  rc=$?
  printf 'git_exit=%s\n' "$rc"
  echo "CHNK|gate|$target|444|git_exit=$rc"
done

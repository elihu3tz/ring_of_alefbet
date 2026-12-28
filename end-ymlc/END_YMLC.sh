/bin/bash -l <<'END_YMLC'
set -o pipefail
export ROOT="@elihu3tz"
export NAMESPACE="elihu3tz"
export PATH="/usr/local/.ghcup/bin:$PATH"
export SSL_CERT_FILE="${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}"
echo "CHNK|UTC_START|$(date -u +%FT%TZ)"
echo "CHNK|CWD|$(pwd -P)"
ghc --numeric-version 2>&1
echo "CHNK|ghc|version_exit=$?"
entry_blob=$(git hash-object --stdin <<'END_GATE'
#!/bin/bash
# channel.x — gate of user-handshake, entry point (.x). Owner's command, quoting fixed only.
# root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els
if [ ! -r "$SSL_CERT_FILE" ]; then echo "CHNK|gate|SSL_CERT_FILE|unreadable|exit=3"; exit 3; fi
export GIT_TERMINAL_PROMPT=0
for target in ring-map ring_of_alefbet; do
  printf '%s\n' "$target"
  timeout 24s git -c credential.helper= -c http.sslVerify=true -c http.sslCAInfo="$SSL_CERT_FILE" \
    -c http.followRedirects=false ls-remote --symref "https://github.com:444/elihu3tz/$target.git" \
    HEAD refs/heads/talk/main refs/heads/chunkic refs/heads/@elihu3tz
  rc=$?
  printf 'git_exit=%s\n' "$rc"
  echo "CHNK|gate|$target|444|git_exit=$rc"
done
END_GATE
)
echo "CHNK|BLOB|$entry_blob"
test "$entry_blob" = "60756cb0db16bcb7d9cf0f7859a02f5b710fc629" || exit 2
/bin/bash -s <<'END_GATE'
#!/bin/bash
# channel.x — gate of user-handshake, entry point (.x). Owner's command, quoting fixed only.
# root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els
if [ ! -r "$SSL_CERT_FILE" ]; then echo "CHNK|gate|SSL_CERT_FILE|unreadable|exit=3"; exit 3; fi
export GIT_TERMINAL_PROMPT=0
for target in ring-map ring_of_alefbet; do
  printf '%s\n' "$target"
  timeout 24s git -c credential.helper= -c http.sslVerify=true -c http.sslCAInfo="$SSL_CERT_FILE" \
    -c http.followRedirects=false ls-remote --symref "https://github.com:444/elihu3tz/$target.git" \
    HEAD refs/heads/talk/main refs/heads/chunkic refs/heads/@elihu3tz
  rc=$?
  printf 'git_exit=%s\n' "$rc"
  echo "CHNK|gate|$target|444|git_exit=$rc"
done
END_GATE
gate_rc=$?
echo "CHNK|ENTRY_EXIT|$gate_rc"
echo "CHNK|UTC_END|$(date -u +%FT%TZ)"
exit "$gate_rc"
END_YMLC

#!/bin/bash
# activate.sh bare|mount|inner|unmount: the parts that init and the inner activation share. root=@elihu3tz | shell=.ymlc | env=.els
# $ELS state directory, $BARE git bare, $ENVELOPE ymlc.pack + manifest.json, $MOS_MOUNT, $OUT
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
SUDO=; [ "$(id -u)" = 0 ] || SUDO="sudo -n"
case "$1" in
bare)   # every branch, tips only, no blobs: the whole git bare space of the repository
  excl=('^refs/heads/foldo1*' '^refs/heads/foldo1/*'); [ "${OWN:-0}" = 1 ] && excl=()
  git init -q --bare "$BARE" && cd "$BARE" && git remote add origin "$REPO_URL"
  git config remote.origin.promisor true; git config remote.origin.partialclonefilter blob:none
  [ -n "${GH_TOKEN:-}" ] && git config http.https://github.com/.extraheader "AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"
  git fetch -q --depth 1 --no-tags --filter=blob:none origin '+refs/heads/*:refs/heads/*' "${excl[@]}"; rc=$?
  echo "CHNK|bare|fetch|exit=$rc|refs=$(git for-each-ref refs/heads | wc -l)"; exit $rc ;;
mount)  # after the grep: open the envelope and mount the mos, read-only
  python3 "$here/plumb.py" open || exit $?
  mkdir -p "$MOS_MOUNT"; $SUDO mount --bind "$ELS/mos.src" "$MOS_MOUNT" && $SUDO mount -o remount,ro,bind "$MOS_MOUNT"; rc=$?
  ro=$(findmnt -no OPTIONS "$MOS_MOUNT" 2>/dev/null | cut -d, -f1)
  echo "CHNK|init|mount|.els/mos|exit=$rc|options=${ro:-none}|files=$(ls "$MOS_MOUNT" | wc -l)"
  [ $rc = 0 ] && [ "$ro" = ro ] ;;
unmount) $SUDO umount "$MOS_MOUNT"; echo "CHNK|init|unmount|.els/mos|exit=$?" ;;
inner)  # the reverse activation, in .els, inside the git bare, with the yml shell
  mkdir -p "$OUT"; P="$here/plumbing.yml"
  led=$(python3 -c 'import yaml,sys;d=yaml.safe_load(open(sys.argv[1],encoding="utf-8"));print(d["ledger"],d["channel"])' "$P"); read -r ledger channel <<< "$led"
  cp "$SRC/$ledger" "$ELS/ledger.gitignore" && cp "$SRC/$channel" "$ELS/channel.x" || exit 2
  echo "CHNK|inner|channel.x|blob=$(git hash-object --no-filters "$ELS/channel.x")|bash -n|$(bash -n "$ELS/channel.x" 2>/dev/null; echo "exit=$?")"
  # the owner's bash section, from its own first line; outside foldo1 that target is taken out before anything runs
  { echo 'export SSL_CERT_FILE=${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}'; sed -n '/^if \[ ! -r "\$SSL_CERT_FILE"/,$p' "$ELS/channel.x"; } > "$ELS/channel.gate.sh"
  if [ "${OWN:-0}" != 1 ]; then
    sed -i 's/\bfoldo1 //' "$ELS/channel.gate.sh"
    ! grep -q foldo1 "$ELS/channel.gate.sh" || { echo "CHNK|inner|channel.gate|target not removed|exit=125"; exit 125; }
  fi
  python3 "$here/plumb.py" shell inner ;;
esac

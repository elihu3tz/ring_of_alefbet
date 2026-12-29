#!/bin/bash
# Owner, 2026-12-29T17:35:21Z: "Mount on ymlc with bash and $elihu3tz root and co author @ANT"
# Runs in the ymlc.pack envelope (bash ymlc.sh). Every idle gets a folder with its fuses, mounted read-only on .els/ymlc/idles
# (the folder form of pyaml-zip/mount.sh, the bind of plumbing/activate.sh). Each mounted fuse: sha1 of githistory.gitblob, md5 and sha2 of the fires.
# in: $IDLES (els/idles-fuses), $GITHUB_WORKSPACE (els/idles-monitor). exit: 0 every pair equal, 125 a pair differs, else the exit of the mount.
set -uo pipefail
export LC_ALL=C.UTF-8 ROOT='$elihu3tz' ENV='$els'
G="$IDLES/hub/githistory.gitblob"; F="$GITHUB_WORKSPACE/telemetry/idles-fire/fire.mos.cells"
M=.els/ymlc/idles; S=.els/idles.src; SUDO=; [ "$(id -u)" = 0 ] || SUDO="sudo -n"
echo "CHNK|switch|surface|root=$ROOT|env=$ENV|co-author=ANT|cwd=$(basename "$PWD")"
declare -A n want5 want2; rows=()
while IFS='|' read -r i path blob m s; do want5[$blob]=$m; want2[$blob]=$s; done < <(grep -v '^#' "$F")
while IFS='|' read -r _ idle rest; do
  idle=${idle#idle }; blob=${rest#blob }; blob=${blob%% *}; k=${n[$idle]:-0}; n[$idle]=$((k+1))
  mkdir -p "$S/$idle" && cp "blobs/$blob" "$S/$idle/$k"; rows+=("$idle|$k|$blob")
done < <(grep '^# commute gitignore=' "$G")
mkdir -p "$M"; $SUDO mount --bind "$S" "$M" && $SUDO mount -o remount,ro,bind "$M"; rc=$?
trap '$SUDO umount "$M"; echo "CHNK|unmount|$M|exit=$?"' EXIT
ro=$(findmnt -no OPTIONS "$M" | cut -d, -f1); echo "CHNK|mount|ymlc|$M|options=$ro|idles=$(ls "$M" | wc -l)|fuses=$(find "$M" -type f | wc -l)|exit=$rc"
[ $rc = 0 ] && [ "$ro" = ro ] || exit $((rc ? rc : 125))
eq() { local o='=='; [ "$1" = "$2" ] || o='!='; echo "$1$o$2"; }
declare -A ok; good=0
for ((x=${#rows[@]}-1; x>=0; x--)); do   # end to start
  IFS='|' read -r idle k blob <<< "${rows[x]}"; f="$M/$idle/$k"
  a=$(eq "$(git hash-object --no-filters "$f")" "$blob"); m=$(eq "$(md5sum < "$f" | cut -d' ' -f1)" "${want5[$blob]:-none}"); s=$(eq "$(sha256sum < "$f" | cut -d' ' -f1)" "${want2[$blob]:-none}")
  if [[ "$a$m$s" != *'!='* ]]; then ok[$idle]=$((${ok[$idle]:-0}+1)); good=$((good+1)); else echo "CHNK|assert|$idle/$k|sha1|$a|md5|$m|sha2|$s|exit=125"; fi
done
bad=$((${#rows[@]}-good)); for i in $(printf '%s\n' "${!n[@]}" | sort); do echo "CHNK|mount|idle|$i|$(eq "${ok[$i]:-0}" "${n[$i]}")"; done
rc=$((bad ? 125 : 0)); echo "CHNK|assert|end to start|${#rows[@]}..1|==$good|!=$bad|exit=$rc|root=$ROOT|env=$ENV"
exit $rc

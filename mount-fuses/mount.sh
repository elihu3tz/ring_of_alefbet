# mount.sh: mount on the fuses. Runs inside the ymlc.pack shell (idles-fuses/ymlc.sh), cwd elihu3tz.ymlc.
# Owner, 2026-12-27 01:26: "בצע mount על הפיוזים". links.py, idles.rs, user.std.in, mnt.tar and fuses.chnk are his files, unchanged.
# SRC = checkout of this branch. Reads only ring_of_alefbet.
els=.els; mkdir -p $els
python3 "$SRC/mount-fuses/mount_fuses.py" $els "$SRC/fuse-schema/fuses.chnk" fuses.list
mapfile -t mos < fuses.list
rc=0; python3 "$SRC/mount-links/links.py" $els "$SRC/mount-links/idles.rs" "$SRC/mount-1223/user.std.in" "$SRC/mount-1223/mnt.tar" -- "${mos[@]}" > links.log || rc=$?
grep -E '\|(IDLES|MOS|CYCLE)\|' links.log
echo "CHNK|mount|links|LINK=$(grep -c '|LINK|' links.log)|PAIR=$(grep -c '|PAIR|' links.log)|CYCLE=$(grep -c '|CYCLE|.*sha256_with_mount=' links.log)|exit_125=$(grep -cE 'exit=([0-9]+,)*125|closed=F' links.log || true)|exit=$rc"
cp links.log "$OUT/links.log"; (cd $els/mount && find fuses -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) > "$OUT/mount.sha256"
echo "CHNK|mount|sha256|files=$(wc -l < "$OUT/mount.sha256")|list=$(sha256sum < "$OUT/mount.sha256" | cut -c1-64)"
exit $rc

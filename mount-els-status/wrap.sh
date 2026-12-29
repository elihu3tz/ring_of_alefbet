# mount els_status in the namespace from mount.pyc, then assert from the end to the start.
# Shape taken from mos-wrap/wrap.sh and mos-wrap/switch.sh on els/mos-wrap (a020933).
set -u
ROOT_NS="$GITHUB_WORKSPACE"
cd "$ROOT_NS" || exit 1
d=mount-els-status; o=$d/out; mkdir -p "$o"
echo "CHNK|envelope|ymlc.pack|blob=$(git hash-object ymlc.pack)"
python3.13 -I $d/mount.pyc $d/els-status.pyamlc "$o"; rc=$?
echo "CHNK|mount.pyc|exit=$rc"
md5() { md5sum <"$1" | cut -c1-32; }; sha2() { sha256sum <"$1" | cut -c1-64; }
{
echo "CHNK|input|isolated|blob=$(git hash-object $d/els_status.json)"
echo "CHNK|output|namespace|blob=$(git hash-object "$o/els_status")"
echo "CHNK|feedback|md5|$(md5 $d/els_status.json)==$(md5 "$o/els_status")"
echo "CHNK|feedback|sha2|$(sha2 $d/els_status.json)==$(sha2 "$o/els_status")"
} > "$o/results.chnk"
cat "$o/results.chnk"
while IFS='|' read -r _ kind what rest; do
  case "$kind" in
    feedback) l=${rest%%==*}; r=${rest##*==}; [ "$l" = "$r" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$what|exit=$e";;
    *) echo "CHNK|assert|$kind|$what|read";;
  esac
done < <(tac "$o/results.chnk")
echo "CHNK|wrap|exit=$rc"; exit $rc

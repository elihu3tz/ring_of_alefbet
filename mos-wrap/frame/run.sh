# activate the C frame and the crc8 src inside the namespace, after the wrap
set -u
. mos-wrap/switch.sh
dive mos-wrap/frame
c=0; gcc -std=c11 -Wall -Wextra -o marshal marshal.c && ./marshal || c=$?
echo "CHNK|frame|marshal.c|exit=$c"
z=0; zig build-obj -fno-emit-bin crc8.zig 2>zig.err || z=$?; sed 's/^/CHNK|frame|crc8.zig|/' zig.err
echo "CHNK|frame|crc8.zig|exit=$z"
for f in marshal.c crc8.zig; do echo "CHNK|src|$f|blob=$(git hash-object $f)|md5=$(md5sum <$f|cut -c1-32)|sha2=$(sha256sum <$f|cut -c1-64)"; done
surface
exit 0

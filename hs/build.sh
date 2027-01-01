#!/bin/bash
# build.sh: gitkeep on the gitnote, then the gitblob: hs.sh and, compiled by shc 4.0.3, hs.shc. shc takes a new key each time, so hs.shc is built once and kept.
# Order: order/order.sh, the owner, 2026-12-29T01:27Z: "אם אתה פותח gitnote עם sha1 ועליו gitkeep עם sha3 ומשלים עם gitblob עם md5"
set -euo pipefail; cd "$(dirname "$0")"; s3(){ openssl dgst -sha3-256 -r "$1" | cut -d' ' -f1; }; m(){ md5sum < "$1" | cut -c1-32; }
printf 'gitnote_sha1=%s\ngitnote_sha3=%s\n' "$(git hash-object --no-filters gitnote)" "$(s3 gitnote)" > gitkeep
cat > hs.sh <<S
#!/bin/bash
# hs.sh, source of hs.shc (shc -r -f hs.sh -o hs.shc): the gitblob that closes hs. Usage: hs.shc GITNOTE GITKEEP. exit 0 ==, 125 !=
rc=0; eq(){ [ "\$2" = "\$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|hs|\$1|\${2:0:8}\$e\${3:0:8}"; }
f(){ sed -n "s/^\$1=//p" "\$K"; }; N=\$1 K=\$2
eq 'gitnote|sha1' "\$(f gitnote_sha1)" "\$(git hash-object --no-filters "\$N")"
eq 'gitnote|sha3' "\$(f gitnote_sha3)" "\$(openssl dgst -sha3-256 -r "\$N" | cut -d' ' -f1)"
eq 'gitkeep|sha3' $(s3 gitkeep) "\$(openssl dgst -sha3-256 -r "\$K" | cut -d' ' -f1)"
eq 'gitnote|md5' $(m gitnote) "\$(md5sum < "\$N" | cut -c1-32)"
eq 'gitkeep|md5' $(m gitkeep) "\$(md5sum < "\$K" | cut -c1-32)"
echo "CHNK|hs|gitblob|hs.shc|exit=\$rc"; exit \$rc
S
shc -r -f hs.sh -o hs.shc; rm -f hs.sh.x.c; chmod 755 hs.shc
printf 'gitblob_sha1=%s\ngitblob_md5=%s\nsha256=%s\n' "$(git hash-object --no-filters hs.shc)" "$(m hs.shc)" "$(cat gitnote gitkeep hs.shc | sha256sum | cut -c1-64)" > gitblob

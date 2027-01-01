#!/bin/bash
# hs.sh, source of hs.shc (shc -r -f hs.sh -o hs.shc): the gitblob that closes hs. Usage: hs.shc GITNOTE GITKEEP. exit 0 ==, 125 !=
rc=0; eq(){ [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|hs|$1|${2:0:8}$e${3:0:8}"; }
f(){ sed -n "s/^$1=//p" "$K"; }; N=$1 K=$2
eq 'gitnote|sha1' "$(f gitnote_sha1)" "$(git hash-object --no-filters "$N")"
eq 'gitnote|sha3' "$(f gitnote_sha3)" "$(openssl dgst -sha3-256 -r "$N" | cut -d' ' -f1)"
eq 'gitkeep|sha3' 9be25ec5304ceeafa6c421f0fa1424a08c19e291b62e9b150e18192effc156ed "$(openssl dgst -sha3-256 -r "$K" | cut -d' ' -f1)"
eq 'gitnote|md5' 1f7705a9c8399382894d523de061f4f9 "$(md5sum < "$N" | cut -c1-32)"
eq 'gitkeep|md5' c869c4db46ffc589184a2a1de4d4f8af "$(md5sum < "$K" | cut -c1-32)"
echo "CHNK|hs|gitblob|hs.shc|exit=$rc"; exit $rc
